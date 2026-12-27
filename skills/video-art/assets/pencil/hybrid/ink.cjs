// V2 pencil contours and denim, articulated independently of shot timing and camera.
const {createCanvas}=require('@napi-rs/canvas')
const E=__dirname+'/../../engine/Chay/',legs=require(E+'legs.cjs'),denim=require(E+'quick/denim.cjs')()
const {brush,at}=require(E+'brush.cjs'),{jacket}=require('./tailor.cjs')
const sleeve=require('./sleeve.cjs')
const {bakeAll}=require('./motion.cjs')
const {sin,cos,exp,round}=Math
const W=444,H=552,R=2,board=createCanvas(W*R,H*R),ctx=board.getContext('2d')
const c=require(E+'quick/groups.cjs')(ctx),cache={}
const {crossing}=require('./crossing.cjs')
const rear=require('./back.cjs'),bob=require('./bob.cjs'),legsBack=require('./rear-legs.cjs')
function ink(q,a,rearArm=false){
 ctx.resetTransform()
 ctx.clearRect(0,0,W*R,H*R)
 const k=a?a.k:q.k,x=a?a.px:q.px,dy=a?a.py-round(a.py)-(a.look>=1?16:0):0
 ctx.scale(R*k,R*k)
 ctx.translate((W*.5+x-round(x))/k,(H-25+dy)/k-674)
 const p=brush(c,422)
 function shadow(){
 // Diluted cast shadow, with heel, midsole and toe darkening only at contact.
 p.spot(-12,674,89+10*q.pace,9,'#584532',.21)
 p.spot(-13,675,65,5,'#564339',.17)
 for(const l of q.legs){
   const [ax,ay]=l.ankle
   const opacity=exp(-l.gap/15)
   p.spot(ax+14*cos(l.angle),674,47,4.1,'#5e4638',.23*opacity)
   for(const [x,y,w] of [[-12,30,13],[9,30,16],[32,30,18],[49,28,15],[58,23.5,9]]){
     const dx=ax+x*cos(l.angle)-y*sin(l.angle)
     const h=674-ay-x*sin(l.angle)-y*cos(l.angle)
     p.spot(dx,674,w,2.12,'#352f2b',.32*exp(-Math.max(0,h-.79)/4))
   }
 }
 }
 // Ink in depth order so an arm can pass the shirt without a transparent overlap.
 function drawArm(id){
   const a=q.arms[id]
   sleeve(c,a,q)
 }
 function shirt(){
 p.pose(0,q.y-454,0,()=>{
    p.pose(-660,0,0,()=>at(p,[660,454],q.lean,()=>{
      p.shape('M670 262 L712 266 Q705 286 708 310 L668 296Z','#eab18a',1.28,.99,'#573826')
      jacket(c,q)
    }))
 })
 }
 if(!a || a.upper<.0001){
   shadow()
 p.pose(0,q.y-454,0,()=>drawArm(1))
 if(process.argv[2]==='portrait')require('./locks.cjs')(c,q)
 for(const l of [q.legs[1],q.legs[0]]){
    legs.bare(c,l)
    if(l.side===1)denim.seat(c,q.y)
    denim.shorts(c,l)
 }
   shirt()
   if(process.argv[2]!=='portrait')p.pose(-660,q.y-454,0,()=>at(p,[660,454],q.lean,()=>require(E+'jacket.cjs').head(c,q)))
   p.pose(0,q.y-454,0,()=>drawArm(0))
 }else{
   if(a.look>.54){
      p.pose(...a.head,0,()=>{
        p.shape('M-18 30 Q-16 51 -24 66 Q0 76 21 63 Q12 51 16 30Z','#d89563',1.25,.96,'#6d4130')
        p.wash('M-17 30 Q-14 44 -19 55 L17 52 L15 24Z','#8f4930',.54,1.1)
      })
   }
   rear.arm(c,q,a,1,a.t>18.225)
   legsBack(c,q,a)
   if(a.upper<.055)shirt()
   else if(a.upper<.86){
      const div=a.arms[0].shoulder[0]+13*a.upper-5-49*Math.max(0,1-(a.upper-.055)/.22)
      const edge='q3 49 11 67q-19 18 -16 37l6 160'
      p.clip('M'+div+' 202'+edge+'h180v-264Z',shirt)
      p.clip('M'+(div+.65)+' 202'+edge+'h-180v-264Z',()=>rear.sweater(c,q,a))
   }else rear.sweater(c,q,a)
   rear.arm(c,q,a,0,rearArm)
 }
 if(a && a.look>.001){
   // Follow the curve of the temple at the reveal. Fine hair should end behind the jaw.
   const xx=-76+153*a.look
   p.clip('M'+(xx+36)+' 140q-14 31 -8 46c3 18 -26 23 -22 45q-1 29 11 51l5 32h-205v-174Z',()=>bob(c,q,a))
 }
 return board.data()
}
const io=require('node:readline').createInterface({input:process.stdin,terminal:false})
const fs=require('node:fs')
function send(buf){
 for(let i=0;i<buf.length;)i+=fs.writeSync(1,buf,i,buf.length-i)
}
io.on('line',line=>{
  const [s,i,points]=JSON.parse(line)
  const q=require('./tracks.cjs').bind((cache[s]??=bakeAll(s))[i],points)
  if(!q)throw new Error('No pose at '+line)
  const a=crossing(q)
  const meta=a?{...q,k:a.k,px:a.px,ground:a.py,look:a.look}:q
  send(Buffer.from(JSON.stringify(meta)+'\n'))
  if(a&&a.t>18.345&&a.t<18.466){
    // The same elbow changes from a straight sleeve to a foreshortened one.
    // Carry the pencil marks across that handover without a one-frame seam.
    const u=(a.t-18.345)/.121,amount=u*u*(3-2*u)
    const old=Buffer.from(ink(q,a,false)),now=ink(q,a,true)
    for(let j=0;j<old.length;j++)old[j]=round(old[j]+amount*(now[j]-old[j]))
    send(old)
  }else send(ink(q,a,a?.t>=18.466))
})
