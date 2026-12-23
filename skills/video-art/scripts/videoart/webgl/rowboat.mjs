import {blade} from './blade.mjs'
export function rowboatRig(T){
const {sin,cos,PI}=Math,V=T.Vector3
const sphere=new T.SphereGeometry(1,12,8),box=new T.BoxGeometry(),hat=new T.ConeGeometry(1,1,16)
function part(g,color,x,y,z,w,d,h,geo=box){
 let a=new T.Mesh(geo,new T.MeshStandardMaterial({color,side:T.DoubleSide,roughness:.84}))
 a.position.set(x,y,z);a.scale.set(w,d,h);g.add(a);return a
}
function limb(g,color,r){
 let m=part(g,color,0,0,0,r,r,1,sphere)
 return (a,b)=>{
  let v=b.clone().sub(a)
  m.position.lerpVectors(a,b,.5);m.scale.z=v.length()*.58
  m.quaternion.setFromUnitVectors(new V(0,0,1),v.normalize())
 }
}
function boat(i,{passengers=i%5===1?1:2,colors}={}){
 if(![0,1,2].includes(passengers)||!Number.isInteger(i)||i<0||colors&&colors.length<6)throw RangeError('Check boat style, seats or palette')
 const g=new T.Group(),oars=[],crew=[],arms=[]
 let path=new T.Shape()
 path.moveTo(-.54,0);path.bezierCurveTo(-.39,.21,.37,.18,.56,0);path.bezierCurveTo(.36,-.18,-.39,-.21,-.54,0)
 let hull=new T.ExtrudeGeometry(path,{depth:.063,bevelThickness:.014,bevelSize:.011,bevelSegments:2})
 part(g,[0x294449,0x593c2d,0x32534a,0x303d52][i%4],0,0,.005,1,1,1,hull)
 part(g,0x49342b,0,0,.074,.448,.123,.016,sphere)
 const lip=path.getPoints(26).map(p=>new V(p.x,p.y,.088+.049*(p.x*2)**4))
 part(g,0xb78851,0,0,0,1,1,1,new T.TubeGeometry(new T.CatmullRomCurve3(lip),48,.009,5))
 for(let x of [-.29,-.12,.045,.23,.37])part(g,0xbc9568,x,0,.093,.047,.249-.64*x*x,.013)
 let clothes=colors??[0xdf9344,0xece6dc,0xb13628,0x448fa6,0xc8cd90,0x334b70]
 for(let j=0;j<=passengers;j++){
  let a=new T.Group();g.add(a);a.position.set(-.232+(i%5===1?.41:.24)*j,0,.096)
  let shirt=clothes[(i*5+j*2)%6]
  part(a,shirt,0,0,.072,.061,.073,.093,sphere)
  part(a,0xb77c4b,0,0,.178,.043,.044,.055,sphere)
  if(!j||(i+j)%3)part(a,j?0xffedca:0xedc283,0,0,.235,.091,.068,.091,hat).rotation.x=PI/2
  else part(a,0x211918,0,0,.21,.049,.05,.034,sphere)
  for(let side of [-1,1]){
   part(a,0x282934,j?.064:-.067,.032*side,.024,.078,.031,.024,sphere)
   if(j){
    part(a,0xdf6634,0,.055*side,.091,.065,.019,.073,sphere)
    part(a,shirt,.039,.079*side,.07,.026,.02,.069,sphere).rotation.y=-.43
   }
  }
  crew.push(a)
 }
 for(let side of [-1,1]){
  let o=new T.Group();g.add(o);o.position.set(-.318,side*.128,.144)
  part(o,0xd6aa69,0,.119*side,0,.019,.526,.019)
  let paddle=part(o,0x966039,0,.4*side,0,.032,.091,.011,sphere)
  part(g,0xe7c59a,-.318,side*.128,.126,.022,.019,.041)
  oars.push({o,paddle})
  arms.push({upper:limb(g,clothes[i*5%6],.025),lower:limb(g,0xce8e58,.018),hand:part(g,0xd89e68,0,0,0,.021,.019,.019,sphere)})
 }
 g.userData={crew,oars,arms}
 return g
}
function pose(g,ph,idx){
 const {crew,oars,arms}=g.userData
 crew.forEach((a,j)=>a.rotation.y=j?.058*sin(ph*.43+j+idx):-.32*cos(ph+.26))
 oars.forEach(({o,paddle},k)=>{
  let side=k?1:-1,d=blade(ph,side,idx)
  o.rotation.set(side*d.pitch,0,d.turn,'ZXY')
  paddle.rotation.y=side*1.24*(1-d.wet)
  let grip=new V(0,-side*.114,0).applyQuaternion(o.quaternion).add(o.position)
  let shoulder=new V(0,side*.062,.122).applyQuaternion(crew[0].quaternion).add(crew[0].position)
  let reach=grip.clone().sub(shoulder),axis=reach.clone().normalize()
  let flex=new V(.3,side,-.62)
  flex.addScaledVector(axis,-axis.dot(flex)).normalize()
  let elbow=shoulder.clone().lerp(grip,.49).addScaledVector(flex,Math.sqrt(Math.max(.0001,.103**2-.25*reach.lengthSq())))
  let arm=arms[k];arm.upper(shoulder,elbow);arm.lower(elbow,grip);arm.hand.position.copy(grip)
 })
}

 function place(g,q,{height,phase,reflection=false}){
  const {x,y,s,angle:a,ph}=q,z=reflection?-s:s
  const pitch=Math.sqrt(1-q.tilt*q.tilt)
  g.visible=q.inside
  g.matrixAutoUpdate=false
  g.matrix.set(s*cos(a),-s*sin(a),0,x,-q.tilt*s*sin(a),-q.tilt*s*cos(a),pitch*z,height-y,pitch*s*sin(a),pitch*s*cos(a),q.tilt*z,y,0,0,0,1)
  g.matrixWorldNeedsUpdate=true
  pose(g,ph,phase??q.phase)
 }
 return {boat,pose,place}
}
