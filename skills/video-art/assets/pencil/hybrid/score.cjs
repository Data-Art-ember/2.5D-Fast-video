// The original cut and sound clocks are in seconds. Positions refer to the painted ground.
const {cue,clamp}=require(__dirname+'/../../engine/Chay/clock.cjs')
const {sin,cos,PI,min,max}=Math
const between=(x,a,b)=>clamp((x-a)/(b-a))
const smoothIntegral=u=>u*u*u*(1-u*.5)
function ramp(t,a,b){
  // integral of smoothstep
  return (b-a)*smoothIntegral(between(t,a,b))+max(0,t-b)
}
const travel=(t)=>{
  const tc=t-19.55,s=clamp((tc-11)/2.85)
  return 837.8*(min(11,tc)+1.425*(s+sin(PI*s)/PI))
}
function world(s,t){
 if(s===1)return 185+209.10*t
 if(s===2){
   let q=t-7.4
   const late=ramp(t,18.12,18.84)*825
   return 150+530/2.01*(q-ramp(q,1.52,2.50))+late
      -6*cue(t,17.84,18.11)+6*cue(t,18.11,18.47)
 }
 return travel(t)+844.8+12*sin(min(11,t-19.55)*.65)
}
const scale=[0,.976,1,.962]
const offset=(s,t)=>s===1?25*t:s===2?0:travel(t)
const screen=(s,t)=>world(s,t)-offset(s,t)
const at=(n,f)=>Array.from({length:n},(_,k)=>f(k))
const taps=[
 [],
 at(23,j=>.28+(j-4)/2.04),
 [6.25,6.78,7.31,7.85,8.40,9.00,9.55,9.88,18.50,18.88,19.24,19.58,19.93,20.28,20.63,20.98,21.33,21.68],
 [...at(34,j=>20.05+(j-3)/2.84),30.98,31.42,31.92,32.50,33.12,34.9,36.9,38.9]
]
const phase=(s,t)=>{
 const times=taps[s];let i=0
 while(i+2<times.length && t>=times[i+1])i++
 if(s===2&&i===7){
   if(t<17.94)return 7+.18*cue(t,9.88,10.23)
   return 7.18+.82*cue(t,17.94,18.5)
 }
 return i+between(t,times[i],times[i+1])
}
const act=(s,t)=>s===1?1:s===2?1-cue(t,9.03,10.07)+cue(t,17.92,18.70):1-cue(t,32,33.32)
const energy=(s,t)=>s===1?0:s===2?cue(t,18.04,18.78):1-cue(t,30.92,32.16)
const heels=(s,t)=>{
 if(s===2&&t>=9.54&&t<15)return 0
 if(s===3&&t>32.49)return 0
 return s===2?1-cue(t,9,9.8)+cue(t,18.27,18.96):s===3?1-cue(t,31.98,33.1):1
}
function event(s,t,i){
 const times=taps[s],end=times[i+1]
 const v=t=>world(s,t)/scale[s],duration=end-t
 const stride=v(end)-v(t)
 const r=energy(s,t),last=s===2&&t>=9.54&&t<15||s===3&&t>32.49
 const finalX=s===2?v(10.1):v(33.44)
 let x=last?finalX+(i%2===0?5:-13):v(t)+(stride*(.54-.261*r)-13*(1-r))
 if(s===3&&!last)x=min(v(t)+83,x)
 let leave=t+duration*(1.07-.43*r)
 if(s===2&&i===6)leave=18.14
 if(s===2&&i===7)leave=18.457
 if(s===2&&i===8){x=v(t)+57;leave=18.715}
 if(s===3&&i===34)leave=31.201
 if(s===3&&i===35)leave=31.708
 if(s===3&&i===36)leave=32.413
 if(s===3&&last)leave=50
 return {x,t,leave,r,h:heels(s,t),last,i}
}
const score=[null,...[1,2,3].map(s=>taps[s].slice(0,-1).map((t,i)=>event(s,t,i)))]
module.exports={phase,score,screen,world,offset,scale,energy,act,travel}
