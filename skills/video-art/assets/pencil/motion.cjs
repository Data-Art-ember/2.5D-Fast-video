// Frame-clock choreography in physical units. A foot in stance is pinned to the pavement.
const {sin,cos,PI,atan2,hypot,sqrt}=Math
const lerp=(a,b,u)=>a+(b-a)*u
const clamp=t=>Math.min(1,Math.max(0,t))
const ease=t=>clamp(t)**2*(3-2*clamp(t))
const cue=(t,a,b)=>ease((t-a)/(b-a))
function curve(u,keys){
  let i=0
  while(i<keys.length-2&&keys[i+1][0]<u)i++
  let a=keys[i],b=keys[i+1],c=keys[i-1]||a,d=keys[i+2]||b
  const f=clamp((u-a[0])/(b[0]-a[0]))
  return a.slice(1).map((_,k)=>{
    let n=k+1, v0=(b[n]-c[n])/(b[0]-c[0]),v1=(d[n]-a[n])/(d[0]-a[0])
    return lerp(a[n],b[n],ease(f))+(b[0]-a[0])*f*(1-f)*((1-f)*v0-f*v1)
  })
}
function joint(x,y,u,v,l1,l2,sign=1){
 const r=Math.max(.001,hypot(u-x,v-y)),d=Math.min(r,l1+l2-.03)
 const a=(l1*l1-l2*l2+d*d)/(2*d), b=sign*sqrt(Math.max(0,l1*l1-a*a))
 return [x+(u-x)/r*a+(v-y)/r*b,y+(v-y)/r*a-(u-x)/r*b]
}
function ankle(phase,running){
 let p=(phase+10)%2
 if(running){
   if(p<.63)return [64-210*p,0,0]
   return curve(p,[[.63,-68.3,0,0],[.77,-102,25,.72],[1,-138,94,1.35],[1.24,-103,126,1.06],[1.47,-34,90,.68],[1.72,55,49,.24],[1.91,78,14,-.18],[2,64,0,0]])
 }
 if(p<1.15)return [69-120*p,0,0]
 return curve(p,[[1.15,-69,0,0],[1.3,-81,14,.5],[1.46,-57,31,.6],[1.67,14,23,.17],[1.88,72,10,-.19],[2,69,0,0]])
}
function walkBeats(time){
  if(time<10)return time*1.84
  const elapsed=time-26
  if(elapsed<4.15/1.84)return elapsed*1.84
  const u=clamp((elapsed-4.15/1.84)/.64)
  return 4.15+1.84*.64*u*(1-u/2)
}
function body(time){
 const run=time>=10&&time<22
 const step=run?3*(time-10):walkBeats(time)
 const wind=.56+.2*sin(time*2.5)+.1*sin(time*4.1)+.22*cue(time,31.7,33)
 const halt=cue(time,28.32,29.18), glide=1-halt
 const phase=step*PI, swing=cos(phase-(run?1.06:.24))
 const lean=glide*((run?.245:.04)+.016*sin(2*phase))-.025*halt
 const hips=(run?216-12*cos(2*phase-1.8):237-5*cos(2*phase-.45))*glide+halt*(247+1.2*sin(time*3))
 const legs=[0,1].map(side=>{
    let [x,h,a]=ankle(step+side,run)
    if(time>=26&&step>=4.15&&side){
      const u=clamp((step-4.15)/(1.84*.32))
      x=lerp(-69,18,ease(u))-120*(step-4.15)*(1-u)
      h=18*sin(PI*u);a=.26*sin(2*PI*u)
    }
    h=Math.max(h,Math.max(36*sin(a),-14*sin(a))+19*(cos(a)-1))
    const y=hips-19-h
    let knee=joint(0,0,x,y,117,117)
    return {x,y,a,knee,h}
 })
 const reach=cue(time,29.12,30.85)*(1-cue(time,33.1,34.7))
 const wave=cue(time,34,35.2)
 const head=-.16*cue(time,6,7.5)*(1-cue(time,9.2,10))-.09*run+
  .24*cue(time,29,31.3)*(1-cue(time,32.7,33.6))-.13*cue(time,34,35.5)+.028*sin(phase*2)*glide
 const arms=[0,1].map(side=>{
    const q=(side?1:-1)*swing
    const shoulder=[(side?-6:6)+sin(lean)*136,-136*cos(lean)+1.6*q]
    let theta=glide*q*(run?.96:.48)-(run?.24:.13)
    const elbow=[shoulder[0]+78*sin(theta),shoulder[1]+78*cos(theta)]
    let phi=theta+(run?1.42:.42)+.17*glide*sin(phase+(side?0:PI))
    let end=[elbow[0]+75*sin(phi),elbow[1]+75*cos(phi)]
    if(side===0){
      const pos=[117,-92+2*sin(time*3)]
      end=end.map((v,j)=>lerp(v,pos[j],reach))
    }else{
      const pos=[87+17*sin(7*time),-176+3*cos(time*7)]
      end=end.map((v,j)=>lerp(v,pos[j],wave))
    }
    const hinge=joint(...shoulder,...end,78,75,-1)
    return {shoulder,hinge,end,roll:atan2(end[1]-hinge[1],end[0]-hinge[0]),reach:side===0?reach:0,wave:side===1?wave:0}
 })
 const turn=cue(time,33,34.35)
 return {time,step,run,halt,wind,lean,hips,legs,arms,head,turn,swing,reach,wave}
}
function shot(t){
  // The camera stays on the same side of the quay throughout.
  let shot=t<7?0:t<10?1:t<18?2:t<22?3:t<26?4:t<33?5:6
  let [x,floor,s]=[[439+89*cue(t,0,7),621,1.02],[416,1392,2.61],[483+94*cue(t,10,18),627,1.01],[371+312*cue(t,18,22),605,.778],[0,0,0],[341+250*cue(t,26,29.7),645,1.12],[355,649,1.17]][shot]
  const distance=t>=10&&t<22?(t-10)*630:120*walkBeats(t)
  return {shot,x,floor,s,distance,river:shot>=3,insert:shot===4}
}
function paper(t,state,cam){
 const {shot,x,floor,s}=cam
 const a=state.arms[0].end
 const hand=[x+(a[0]+24)*s,floor+(a[1]-state.hips-8)*s]
 if(t<5.55)return null
 const paths=[
 [[5.55,-135,55],[6.1,242,135],[6.65,632,93],[7,878,133]],
 [[7,651,194],[7.64,851,241],[8.5,983,169],[9.2,943,119],[10,1149,175]],
 [[10,821,192],[11.4,951,149],[12.8,891,320],[14,717,235],[15.4,979,202],[16.9,1041,109],[18,839,161]],
 [[18,742,183],[19.35,868,139],[20.4,925,229],[22,1184,211]],
 [[22,1008,208],[23,1104,112],[24.13,716,185],[25,745,314],[26,1084,130]],
 [[26,1104,155],[27,899,227],[28.35,798,111],[29.4,881,172],[30.4,831,227],[31.34,...hand]],
 [[33,...hand],[33.75,627,189],[34.4,968,126],[35.22,1401,34]]
 ]
 if(t>35.22)return null
 const pos=curve(t,paths[shot])
 const dock=cue(t,30.6,31.34)*(1-cue(t,33,33.6))
 return {x:lerp(pos[0],hand[0],dock), y:lerp(pos[1],hand[1],dock),s:[.82,1.64,.95,.66,1.72,1.12,1.17][shot],a:(.18*sin(3*t)-.08+.13*sin(t*1.7))*(1-dock),dock}
}
module.exports={body,shot,paper,lerp,clamp,curve,cue,joint}
