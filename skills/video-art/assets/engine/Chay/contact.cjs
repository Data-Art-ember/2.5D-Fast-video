// Independent world-space test for heel, sole and toe anchors.
const assert=require('node:assert/strict')
const {clock,step,fps,ground}=require('./clock.cjs')
const {leg,arm}=require('./stride.cjs')
const {hypot,cos,sin,abs}=Math
const frames=[]
for(let i=0;i<fps*10;i++){
 const q=clock(i/fps),sample={x:q.x,y:q.y,step:q.beat,camera:q.track,foot:null}
 for(const side of [0,1]){
   const l=leg(q,side),a=arm(q,side)
   for(const [v,w,len] of [[l.hip,l.knee,99],[l.knee,l.ankle,109],[a.shoulder,a.elbow,72],[a.elbow,a.wrist,55]]){
     assert(abs(hypot(v[0]-w[0],v[1]-w[1])-len)<.0001,'bone length at '+i)
   }
   if(!l.on)continue
   const b=l.angle,pivot=b<0?-15:45
   const anchor=l.ankle[0]+q.x+q.track+pivot*cos(b)-29.5*sin(b)
   const planted=660+step*Math.floor(q.beat)+90+pivot
   assert(abs(anchor-planted)<.001,'slip at '+i)
   assert(abs(l.ankle[1]+pivot*sin(b)+29.5*cos(b)-ground)<.001,'ground at '+i)
   sample.foot=[q.x+l.ankle[0],l.ankle[1],b,side]
 }
 frames.push(sample)
}
console.log(JSON.stringify(frames))
