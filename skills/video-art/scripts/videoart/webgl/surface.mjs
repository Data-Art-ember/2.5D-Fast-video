// Masks are aligned with the source. R = sky, G = water, B = protected ridge margin.
// Wake texture: alpha times red marks foam. Blue marks contact shadows.
export function surface(T,{photo,mask,wake,mirror,width,height,wind=[1,0],waves=1}){
 if(!photo||!mask||!wake||!mirror||!(width>0&&height>0))throw Error('Missing aligned textures or resolution')
 return new T.ShaderMaterial({
  uniforms:{photo:{value:photo},mask:{value:mask},wake:{value:wake},mirror:{value:mirror},
   size:{value:new T.Vector2(width,height)},wind:{value:new T.Vector2(...wind)},time:{value:0},waves:{value:waves}},
  vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader:`varying vec2 v;
  uniform sampler2D photo,mask,wake,mirror;
  uniform vec2 size,wind;uniform float time,waves;
  float hash(vec2 q){vec3 p=fract(vec3(q.xyx)*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
  float n(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
  void main(){
   vec3 m=texture2D(mask,v).rgb;
   vec2 q=v-wind*time*m.b/size;
   float safe=step(0.,min(q.x,q.y))*step(max(q.x,q.y),1.);
   vec3 base=mix(texture2D(photo,v).rgb,texture2D(photo,q).rgb,safe*m.r*texture2D(mask,q).r);
   vec2 p=v*size;
   float a=n(p*vec2(.076,.64)+vec2(-time*.68,time*.49));
   float b=n(p*vec2(.201,1.36)-vec2(time*.68,time*.85));
   float r=((a-.5)*.77+(b-.5)*.58)*waves;
   vec4 foam=texture2D(wake,v+vec2(r,.45*r)/size);
   vec4 reflection=texture2D(mirror,v+vec2(2.12*r+foam.a*.9,.5*b-.48)*waves/size);
   vec3 water=base*(1.-.68*foam.a*foam.b)+foam.r*foam.a*(.21+.64*b)+.16*r;
   water=mix(water,reflection.rgb*.69+water*.08,.94*reflection.a);
   gl_FragColor=vec4(mix(base,water,m.g),1.);
   #include <colorspace_fragment>
  }`
 })
}
// Only mirrored objects belong in scene. Reuse target per frame.
export function reflectionPass(renderer,target,scene,camera){
 const saved=renderer.getRenderTarget(),alpha=renderer.getClearAlpha()
 try{renderer.setRenderTarget(target);renderer.setClearAlpha(0);renderer.clear();renderer.render(scene,camera)}
 finally{renderer.setClearAlpha(alpha);renderer.setRenderTarget(saved)}
}
