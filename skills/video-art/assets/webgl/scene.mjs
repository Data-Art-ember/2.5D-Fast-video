// Supply Three.js r170 and a canvas. Does not need any photos or remote assets.
import {river,voyage,rowboatRig,wakes,surface,reflectionPass,egretRig,glide} from '../../scripts/videoart/webgl/index.mjs'
export function demo(T,canvas,w=640,h=360){
 const r=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true})
 r.setSize(w,h,false)
 const camera=new T.OrthographicCamera(0,w,h,0,.1,3000)
 camera.position.z=1500
 const scene=new T.Scene(),background=new T.Scene()
 scene.add(new T.HemisphereLight(0xfff8ed,0xc7dfea,2.8))
 const rt=new T.WebGLRenderTarget(w,h)
 function sheet(){
  const el=document.createElement('canvas')
  el.width=w;el.height=h
  return [el.getContext('2d'),new T.CanvasTexture(el)]
 }
 const [ctx,wake]=sheet(),[bg,photo]=sheet(),[m,mask]=sheet()
 photo.colorSpace=T.SRGBColorSpace
 bg.fillStyle='#638699';bg.fillRect(0,0,w,h)
 bg.fillStyle='#e1edf4';bg.fillRect(w*.1,h*.14,w*.17,6)
 bg.fillStyle='#174252';bg.fillRect(0,h*.35,w,h)
 m.fillStyle='#ff00ff';m.fillRect(0,0,w,h*.35)
 m.fillStyle='#00ff00';m.fillRect(0,h*.35,w,h)
 const mat=surface(T,{width:w,height:h,photo,mask,mirror:rt.texture,wake,wind:[3,0]})
 const plane=new T.Mesh(new T.PlaneGeometry(2,2),mat)
 plane.frustumCulled=false;background.add(plane)
 const path=river([[0,h*.5,w*.1],[w*.43,h*.67,w*.16],[w,h*.53,w*.21]])
 const track=voyage(path,{seconds:8,start:1.5,pace:.4,rest:4})
 const rig=rowboatRig(T),g=rig.boat(2)
 scene.add(g)
 const bird=egretRig(T,{beats:[[0,.6,.8],[.6,.47,.9],[2,.5,.6],[4.6,.66,.8]],landing:5.4,scale:w/260,
 flight:u=>({x:w*(.14+.12*u),y:h*.66,height:h*.19*(1-u/5.4),z:500})})
 scene.add(bird.root)
 const lens=glide(T,r,{width:w,height:h,seconds:8,depth:(x,y)=>10-6*y,travel:v=>[0,0,-.25*v]})
 r.autoClear=false
 return t=>{
  const q=track.at(t)
  ctx.clearRect(0,0,w,h);wakes(ctx,track,t);wake.needsUpdate=true
  mat.uniforms.time.value=t
  bird.root.visible=false;rig.place(g,q,{height:h,reflection:true})
  reflectionPass(r,rt,scene,camera)
  bird.pose(t);rig.place(g,q,{height:h})
  r.setRenderTarget(lens.target);r.clear();r.render(background,camera);r.clearDepth()
  r.render(scene,camera);lens.show(t)
 }
}
