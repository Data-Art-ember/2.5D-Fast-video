import {stroke,wingMotion} from './flight.mjs'
export function egretRig(T,{beats,flight,landing,scale=1,delay=0,lag=.078,brakeTime=1.95,foldTime=1.18,shadowVector=[.57,-.28]}){
 if(!(scale>0&&brakeTime>0&&foldTime>0&&landing>0))throw RangeError('Invalid bird geometry or timing')
 const motion=wingMotion(beats,{lag})
const {cos,sin,PI}=Math
const smooth=(a,b,x)=>T.MathUtils.smoothstep(x,a,b)
const white=0xfffdf0,leg=0x493c2e
function joint(parent,x=0,y=0,z=0){
 let g=new T.Group();g.position.set(x,y,z);parent.add(g);return g
}
const ball=new T.SphereGeometry(1,12,8)
function oval(g,color,x,y,z,a,b,c,geo=ball){
 let m=new T.Mesh(geo,new T.MeshStandardMaterial({color,side:T.DoubleSide}))
 m.scale.set(a,b,c);m.position.set(x,y,z);g.add(m);return m
}
function shade(g,w,d){
 let m=new T.Mesh(ball,new T.MeshBasicMaterial({color:0x352018,transparent:true,opacity:.31,depthWrite:false}))
 m.scale.set(w,d,.05);g.add(m);return m
}
function wing(g,k){
 const pivot=joint(g,0,.25,k*.38),tip=joint(pivot,0,0,k*3.45)
 for(let j=0;j<7;j++){
  oval(pivot,0xfaf8ea,-.45-.22*j,0,k*(.38+j*.49),1.66,.19,.54)
  oval(tip,j<4?white:0xe1ded6,-1.66+.18*j,0,k*(.15+j*.39),1.28-.085*j,.15,.74)
 }
 return (a,b,fold,settle)=>{
  pivot.rotation.x=-k*a
  tip.rotation.x=-k*b
  tip.rotation.y=-k*(.54*fold+.87*settle)
  pivot.rotation.y=-k*.39*settle
  pivot.scale.z=1-.83*settle
  pivot.scale.x=1-.39*settle
 }
}
 let root=new T.Group(),bird=joint(root),body=joint(bird)
  root.scale.setScalar(scale);let shadow=shade(root,4,1.18)
 let wings=[wing(body,-1),wing(body,1)]
 oval(body,white,0,0,0,2.83,1,1)
 oval(body,0xeae5d5,-2,-.02,0,1.69,.42,.59)
 let neck=joint(body,1.48,.28),head=joint(neck,.34,2.32)
 oval(neck,white,.16,1.11,0,.36,1.44,.37).rotation.z=-.15
 oval(head,white,0,0,0,.73,.52,.48)
 oval(head,0xd79925,1.19,-.06,0,.19,1.74,.18,new T.ConeGeometry(1,1,7)).rotation.z=-PI/2
 let legs=[-1,1].map(k=>{let a=joint(bird,k*.38,-.32,k*.31);oval(a,leg,0,-1.29,0,.103,1.46,.11);return a})
 function pose(t){

  const u=t-delay
  const {x,y,height,z=0,bank=0}=flight(Math.max(0,Math.min(u,landing)))
  root.visible=u>=0
  root.position.set(x,y,z)
  const brake=smooth(landing-brakeTime,landing,u)
  const settle=smooth(landing+.1,landing+.1+foldTime,u)
  const beat=stroke(beats,u),bob=motion(u,0,brake,settle).body
  bird.position.y=height/scale+3.06+bob
  shadow.position.set(1.4+height*shadowVector[0]/scale,-.6+height*shadowVector[1]/scale,-12)
  shadow.material.opacity=Math.max(0,.34-height*.009/scale)
  body.rotation.z=.24*brake*(1-settle)+.08*beat
  body.position.y=-.63*Math.exp(-(((u-landing-.12)/.2)**2))
  neck.rotation.z=-.95+.98*brake-.43*settle*(1+sin(2.1*u))
  head.rotation.z=-neck.rotation.z-.18-.29*settle
  for(let j=0;j<2;j++){
   legs[j].rotation.z=(-1.34+.09*j)*(1-brake)
   const {shoulder,wrist,fold}=motion(u,j,brake,settle)
   wings[j](shoulder,wrist,fold,settle)
  }
  bird.rotation.x=.52-.34*settle+bank*(1-brake)
  bird.rotation.y=-.26*(1-settle)
 }
 return {root,pose}
}
