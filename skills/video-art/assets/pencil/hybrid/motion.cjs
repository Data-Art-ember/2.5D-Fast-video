// Solve both legs from their world-space contact locations. The street moves after the solve.
const {sin,cos,PI,hypot,max,min,exp,floor}=Math
const {cue,clamp,joint,breeze}=require(__dirname+'/../../engine/Chay/clock.cjs')
const {leg,arm}=require(__dirname+'/../../engine/Chay/stride.cjs')
const {trail}=require('./trail.cjs')
const sole=require('./sole.cjs')
const {phase,score,screen,world,offset,scale,energy,act}=require('./score.cjs')
const {walk,cycle}=require('./walk.json')
const mix=(a,b,u)=>a+(b-a)*u
const bell=(t,t0,w)=>exp(-(((t-t0)/w)**2))
function pilot(beat,side){
  const phase=((((beat*.5-.055)%1)+1)%1)
  const a=(phase<.28?phase+1:phase)*cycle*192
  const j=floor(a),A=walk[j],B=walk[j+1],f=a-j
  const val=(k)=>mix(k(A),k(B),f)
  return {lean:val(q=>q.lean),y:val(q=>q.y),nod:val(q=>q.nod),
    upper:val(q=>q.arms[side].upper),lower:val(q=>q.arms[side].lower),
    tilt:val(q=>q.legs[side].angle),gap:val(q=>q.legs[side].gap)}
}
function foot(s,t,side){
 const row=score[s]
 let n=side
 while(n+2<row.length&&row[n+2].t<=t)n+=2
 const a=row[n],b=row[n+2],on=t<a.leave
 const f=clamp((t-a.t)/(a.leave-a.t))
 let x=a.x,angle,gap=0
 if(on){
    const k=.64*f,g=leg({beat:k,y:454},0)
    const tilt=pilot(f*1.07,0).tilt*.75
    const leaving=a.last&&s===2?cue(t,a.leave-.17,a.leave)*.31:0
    angle=(1-cue(f,0,.36))*a.h*mix(tilt,g.angle,a.r)+cue(f,.36,.69)*a.h*mix(tilt,g.angle,a.r)+leaving
    if(s===2&&n===8)angle=.12*(1-cue(f,0,.28))+.44*cue(f,.5,1)
 }else{
    if(!b)throw Error('no following step '+s+' '+t)
    const u=clamp((t-a.leave)/(b.t-a.leave))
    const r=mix(a.r,b.r,cue(u,0,1))
    const p=.64+1.36*u,v=leg({beat:p,y:454},0),ap=pilot(1.07+.93*u,0)
    const free=674-v.ankle[1]-sole(v.angle).dy
    const rfoot=(303*p+v.ankle[0]-sole(v.angle).dx-90)/606*cue(u,0,.163)
    const drive=mix(cue(u,.04,.97),rfoot,r)
    const enter=cue(u,0,.16),land=1-cue(u,.80,1)
    let wf=clamp((b.x-a.x)/244)
    if(a.last)wf=1
    const push=s===2&&n===8?.44:a.last?.31:mix(pilot(1.07,0).tilt*.75,leg({beat:.64,y:454},0).angle,a.r)*a.h
    const strike=b.h*mix(pilot(0,0).tilt*.75,leg({beat:0,y:454},0).angle,b.r)
    let tilt=mix(ap.tilt,v.angle,r)*(.5+.5*wf)
    gap=mix(max(0,ap.gap)*.82,max(0,free),r)*(.41+.59*wf)
    if(s===2&&n===6){
      x=mix(a.x,b.x,cue(u,.02,.96))
      tilt=.31+.19*sin(u*PI)-.19*u;gap=26*sin(PI*u)**1.6
    }else if(s===2&&n===7){
      x=mix(a.x,b.x,cue(u,.13,.97))
      tilt=.32+.76*sin(PI*u)-.42*u;gap=63*sin(PI*u)**1.6
    }else x=mix(a.x,b.x,drive)
    angle=mix(strike,mix(push,tilt,enter),land)
    if(s===2&&n===6)angle=mix(tilt,.12,1-land)
    gap*=cue(u,0,.028)*(1-cue(u,.975,1))
 }
 const shoe=sole(angle)
 return {ankle:[x-world(s,t)/scale[s]+shoe.dx,674-shoe.dy-gap],angle,gap,
  side,p:phase(s,t)+side,on,plant:a.i}
}
function configure(s,t){
 const w=act(s,t),r=energy(s,t),beat=phase(s,t),rhythm=2*PI*beat
 const timing=4.7+4.2*sin(.241*t-.91)
 const wind=breeze(timing,.485,.04)*(.5+.5*r)
 const B=pilot(beat,0),breath=sin(2.67*t+.35)
 const prep=s===2?bell(t,18.186,.164):0,bolt=s===2?bell(t,18.485,.30):0
 const settle=s===3?bell(t,33.13,.16):s===2?bell(t,9.84,.15):0
 let lean=mix(-.152+.004*breath,mix(-.117+(B.lean+.062)*.79,.012+.018*sin(rhythm-.74)+.014*wind,r),w)
 lean+=.060*prep+.096*bolt-.06*settle
 const watch=s===2?cue(t,10.21,10.95)*(1-cue(t,12.4,14.33))*.05+.111*cue(t,15.6,16.34)*(1-cue(t,17.35,18.29)):0
 const eyeLift=s===1?.07*bell(t,4.1,1):s===3?.057*bell(t,28.85,1.87):0
 const nod=.01*sin(3.9*t)-lean*.68-.08-watch-eyeLift+.034*prep+.036*settle
 const walkY=438.1+(B.y-445.5)*.60
 const runY=454+10.2*sin(rhythm-.055)+sin(PI*beat)
 let y=mix(433.9+.14*breath,mix(walkY,runY,r),w)+14.8*prep+7*settle
 const legs=[foot(s,t,0),foot(s,t,1)]
 for(const l of legs){
   const dx=(l.side?-1:1)*(3.3+2.3*cos(PI*beat-.25)*w),dy=(l.side?1:-1)*1.22*sin(PI*beat)*w
   l.hip=[dx,dy]
   if(!l.on){
     const dd=l.ankle[0]-dx,dv=l.ankle[1]-y-dy
     const excess=2.1*Math.log1p(exp((hypot(dd,dv)-204)/2.1))*cue(l.gap,0,4)
     l.ankle[1]-=excess;l.gap+=excess
   }
   const [x,h]=l.ankle,limit=h-dy-Math.sqrt(max(0,207.64**2-(x-dx)**2))
   y+=.48*Math.log1p(exp((limit-y)/.48))
 }
 for(const l of legs){
   l.hip[1]+=y
   l.knee=joint(...l.hip,...l.ankle,99,109,1)
 }
 const arms=[0,1].map(side=>{
   const g=pilot(beat,side),v=arm({beat,t,wind,lean,rhythm},side)
   const dr=.023*sin(2.67*t+(side?1:0)),lift=side?1:-1
   const upper=mix(-.123+dr+lift*.045,mix(g.upper*.93,v.upper*.97,r),w)-.14*prep*lift
   const lower=mix(.18+dr+lift*.066,mix(g.lower*.94,v.lower*.96,r),w)+.13*prep
   const swing=sin(upper)
   const shoulder=[15+(side?9:-10)+swing*6+lean*122,334+2.2*swing-w*1.7*sin(rhythm)-1.25*breath]
   const elbow=[shoulder[0]+72*sin(upper),shoulder[1]+72*cos(upper)]
   const wrist=[elbow[0]+55*sin(lower),elbow[1]+55*cos(lower)]
   return {shoulder,elbow,wrist,upper,lower,hand:lower,swing,side}
 })
 return {s,time:t,t:timing,x:660,px:screen(s,t),camera:offset(s,t),k:scale[s],
    y,beat,rhythm,wind,lean,nod,legs,arms,run:r,pace:w,breath,walk:r<.48}
}
function bakeAll(s){
 const lag=trail([29,31,32],{stiff:38,loose:18,damping:.72,weight:.09,air:.014,inertia:.12,limit:.32})
 const q={},first=[0,0,355,938][s],end=[0,387,971,1667][s]
 const path={}
 for(let i=first;i<=end;i++)path[i]=configure(s,i/48)
 // Smooth the airborne arc in 48 fps space. Never average across a planted foot.
 const sample=i=>path[min(end,max(first,i))]
 const corrections=[]
 for(let i=first;i<=end;i++){
   const a=sample(i)
   for(const l of a.legs){
     if(l.on)continue
     const band=[-2,-1,0,1,2].map(j=>sample(i+j).legs[l.side])
     const g=[.085,.245,.34,.245,.085]
     const avg=f=>band.reduce((n,b,j)=>n+f(b)*g[j],0)
     corrections.push([l,avg(z=>z.ankle[0]),avg(z=>z.gap),avg(z=>z.angle)])
   }
 }
 for(const [l,x,gap,b] of corrections){
   l.angle=b; l.gap=gap; l.ankle=[x,674-sole(b).dy-gap]
 }
 const bottom=[]
 for(let i=first;i<=end;i++){
   const a=path[i]
   bottom[i]=max(...a.legs.map(l=>l.ankle[1]+a.y-l.hip[1]-Math.sqrt(max(0,206.93**2-(l.hip[0]-l.ankle[0])**2))))
 }
 // Spread the soft knee constraint on both sides of each footfall.
 const solved=[]
 for(let i=first;i<=end;i++){
   const a=path[i]
   let y=a.y
   for(let j=max(first,i-5);j<=min(i+5,end);j++){
      y=max(y,bottom[j]-.74*(i-j)**2,sample(j).y-.94*(i-j)**2)
   }
   solved[i]=y
 }
 for(let i=first;i<=end;i++){
   const a=path[i]
   const y0=[-2,-1,0,1,2].reduce((v,j)=>v+solved[min(end,max(first,i+j))]*[.07,.24,.38,.24,.07][j+2],0)
   const y=y0+.44*Math.log1p(exp((bottom[i]-y0)/.44))
   for(const l of a.legs){
      l.hip[1]+=y-a.y;l.knee=joint(...l.hip,...l.ankle,99,109,1)
   }
   a.y=y
 }
 let prior,h=0
 for(let i=first-30;i<=end;i++){
   const o=sample(i)
   const pos=[o.px+155*o.lean,o.y,o.lean+o.nod]
   prior??=pos
   let strands
   for(let j=1;j<=4;j++){
     const [x,y,a]=pos.map((v,k)=>mix(prior[k],v,j/4))
     strands=lag(x,y,a,(pos[0]-prior[0])*48,(pos[1]-prior[1])*48,i/48+(j-4)/192,1/192)
     o.lag=strands.map(([u,v],k)=>v-y+sin(a)*[0,29,60,92][k])
     h+=(o.run-h)*.035
   }
   o.air=h
   if(i>=first)q[i]=o
   prior=pos
 }
 return q
}
module.exports={bakeAll,configure,pilot}
