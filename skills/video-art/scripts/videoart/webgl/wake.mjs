import {blade} from './blade.mjs'
const {cos,sin,exp,PI,atan2}=Math
export function voyage(path,{seconds,start=0,phase=0,pace=.32,rate=2.2,rest=-20,hz=90,scale=1}){
 if(![seconds,start,phase,pace,rate,rest,hz,scale].every(Number.isFinite)||seconds<=0||pace<0||rate<=0||!Number.isInteger(hz)||hz<30||scale<=0) throw RangeError('Check voyage parameters')
 const H=hz, o={phase,pace,rate,rest,hits:[],samples:[],tilt:path.tilt}
 let ph=o.phase,speed=1,dist=0
 o.samples=[];o.hits=[]
 for(let i=-7*H;i<=Math.ceil(seconds*H)+1;i++){
  let t=i/H
  let pause=exp(-(((t-o.rest)/(1.42+.79*sin(o.phase)))**2))
  let load=1+.19*sin(t*1.28+o.phase)+.11*cos(t*2.08+o.rate)
  ph+=o.rate*(1+.105*sin(t*1.24+o.phase)+.08*sin(ph))*(1-.9*pause)/H
  let immersion=blade(ph,1,o.phase).wet
  let drive=Math.max(0,sin(ph-.21))**1.43*immersion*load*(1-.88*pause)
  speed+=(.08+(2.05+.5*sin(o.phase))*drive-.74*speed*speed)/H
  dist+=speed*o.pace/H
  o.samples.push({ph,speed,dist})
 }
 const zero=o.samples[7*H].dist
 for(const q of o.samples){
   const p=path.at(start+q.dist-zero)
   Object.assign(q,p,{s:p.s*scale})
 }
 function at(o,t){
   const u=Math.max(0,Math.min(o.samples.length-1,(t+7)*H)),i=Math.floor(u),a=o.samples[i],b=o.samples[i+1]||a
   const mix=k=>a[k]+(b[k]-a[k])*(u-i)
   const da=b.angle-a.angle
   return {x:mix('x'),y:mix('y'),angle:a.angle+(u-i)*atan2(sin(da),cos(da)),ph:mix('ph'),speed:mix('speed'),s:mix('s'),tilt:o.tilt,phase,inside:a.inside}
 }
 for(let side of [-1,1]){
  let was=false
  for(let i=0;i<o.samples.length;i++){
   let t=i/H-7,q=at(o,t),d=blade(q.ph,side,o.phase),wet=.144+.491*sin(d.pitch)<0
   if(wet!==was&&i>0&&q.inside){
    let len=-.144/sin(d.pitch)
    let h=Math.min(.491,len)*cos(d.pitch)
    let x=-.318-side*h*sin(d.turn),y=side*(.128+h*cos(d.turn))
    o.hits.push({time:t,x:q.x+q.s*(x*cos(q.angle)-y*sin(q.angle)),y:q.y+o.tilt*q.s*(x*sin(q.angle)+y*cos(q.angle)),s:q.s,power:(wet?.63:1)*q.speed})
   }
   was=wet
  }
 }
 return {at:t=>at(o,t),hits:o.hits,phase,tilt:o.tilt}
}
export function wakes(c,o,t,{drift=0}={}){
 let now=o.at(t)
 if(!now.inside)return
 let hist=Array.from({length:32},(_,j)=>o.at(t-j*.115))
 c.save()
 c.translate(now.x,now.y+.44)
 c.rotate(Math.atan2(o.tilt*sin(now.angle),cos(now.angle)))
 c.fillStyle='rgba(0,0,255,.65)'
 c.beginPath();c.ellipse(0,0,now.s*.54*Math.hypot(cos(now.angle),o.tilt*sin(now.angle)),now.s*.138,0,0,2*PI);c.fill();c.restore()
 c.save();c.lineCap='round'
 for(let side of [-1,1]){
  for(let band=0;band<2;band++){
   let last
   hist.forEach((q,j)=>{
    let age=j*.115,a=q.angle
    let w=side*q.s*(.124+age*(.126+.028*sin(o.phase+side))+.033*band*(1+age)+.012*sin(5*age+side+t))
    let dx=(-.28-.14*band)*q.s
    let X=q.x+dx*cos(a)-w*sin(a),Y=q.y+o.tilt*(dx*sin(a)+w*cos(a))
    let amp=(.29+.67*Math.max(0,sin(q.ph-.61)))*q.speed*(1-j/32)**1.65
    if(last){
     c.beginPath();c.moveTo(...last);c.lineTo(X,Y)
     c.strokeStyle='rgba(255,255,255,'+(amp*(band?.29:.74))+')'
     c.lineWidth=.23+q.s*(.019+.016*age);c.stroke()
    }
    last=[X,Y]
   })
  }
 }
 for(let h of o.hits){
  let age=t-h.time
  if(age<0||age>3.2)continue
  let r=h.s*(.022+.14*age**.76)
  c.beginPath();c.ellipse(h.x+age*drift,h.y,r,.60*r,0,0,2*PI)
  c.strokeStyle='rgba(255,255,255,'+(.62*h.power*exp(-age*1.5)*Math.min(1,age*16))+')';c.lineWidth=.42+.22*age;c.stroke()
 }
 c.restore()
}
