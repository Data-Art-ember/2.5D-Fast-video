
export function glide(T,renderer,{width,height,depth,travel,seconds,fov=48,grid=[240,176],samples=4}){
 if(!(seconds>0&&width>0&&height>0))throw RangeError("Check duration and resolution")
 const target=new T.WebGLRenderTarget(width,height,{samples})
 target.texture.colorSpace=T.SRGBColorSpace
 const stage=new T.Scene(),camera=new T.PerspectiveCamera(fov,width/height,.01,1000)
 const geo=new T.PlaneGeometry(1,1,...grid),p=geo.attributes.position
 const f=2*Math.tan(fov*.5*Math.PI/180)
 for(let j=0;j<p.count;j++){
  let x=p.getX(j),y=p.getY(j),h=.5-y
  const d=depth(x+.5,h)
  if(!(d>.01&&d<1000))throw RangeError("Depth outside camera range")
  p.setXYZ(j,x*f*camera.aspect*d,y*f*d,-d)
 }
 stage.add(new T.Mesh(geo,new T.MeshBasicMaterial({map:target.texture})))
 return {target,dispose(){target.dispose();geo.dispose();stage.children[0].material.dispose()},show(t){
  let u=T.MathUtils.clamp(t/seconds,0,1),v=u*.55+.45*u*u*(3-2*u)
  camera.position.set(...travel(v))
  renderer.setRenderTarget(null);renderer.clear();renderer.render(stage,camera)
 }}
}
