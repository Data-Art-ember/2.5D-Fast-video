// Feet are positioned in walking space first. Apply the camera only after solving the contact.
const {step,ground,curve,clamp,joint,cue}=require('./clock.cjs')
const {sin,cos,PI,hypot}=Math
const toeOff=.64,sole=29.5,touchdown=90
function stance(p){
 const beta=-.304*(1-cue(p,-.04,.126))+.435*cue(p,.359,.713)
 const pivot=beta<0?-15:45
 return [touchdown-step*p+pivot*(1-cos(beta))+sole*sin(beta),ground-pivot*sin(beta)-sole*cos(beta),beta]
}
const keys=[
 [.60,...stance(.60)],[toeOff,...stance(toeOff)],
 [.704,-109,614,.63],[.812,-138,586,.92],
 [1,-144,535,1.30],[1.155,-123,504,1.39],[1.29,-89,505,1.30],
 [1.46,-37,540,1.08],[1.61,18,563,.76],[1.755,76,585,.29],
 [1.855,103,608,-.102],[1.927,101,623,-.252],[1.98,88.4,636.3,-.30],
 [2,...stance(0)],[2.05,...stance(.05)]]
function leg(q,side){
 const p=(q.beat+side)%2
 const [x,y,angle]=p<=toeOff?stance(p):curve(p,keys)
 const hip=[(side?-1:1)*(3.3+2.4*cos(PI*q.beat-.25)),q.y+(side?1:-1)*1.3*sin(PI*q.beat)]
 const ankle=[x,y],knee=joint(...hip,x,y,99,109,1)
 return {hip,knee,ankle,p,angle,side,on:p<=toeOff,reach:hypot(x-hip[0],y-hip[1])}
}
function arm(q,side){
 const {beat,t,wind,lean,rhythm}=q
 const u=PI*beat+(side?PI:0)-.22,swing=-cos(u)
 const shoulder=[15+(side?9:-10)+swing*6+lean*122,334+2.7*swing+sin(u)*1.7]
 const upper=-.236+swing*.98+sin(rhythm)*.035
 const lower=1.21+swing*1.277-.21*sin(u)+.039*sin(t*2.3)
 const elbow=[shoulder[0]+72*sin(upper),shoulder[1]+72*cos(upper)]
 const wrist=[elbow[0]+55*sin(lower),elbow[1]+55*cos(lower)]
 return {shoulder,elbow,wrist,upper,lower,swing,side}
}
module.exports={leg,arm,toeOff,stance}
