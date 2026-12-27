const {cue,curve,glow,star,sparkle}=require('./atelier.cjs')
const {follow}=require('./swim.cjs')
const {fish,turn}=require('./carp.cjs')
const {sin,cos,exp,PI}=Math
const swim=(c,t,f,k,id,a=1)=>follow(c,t,f,k,id,fish,k?.43:.72,a)
function submerged(c,p,t){
 const release=1.91
 const leader=q=>curve(q,[[-.2,627,103,1.76],[0,662,232,1.82],[.61,719,457,1.94],[1,778,442,1.83],[1.46,820,356,1.68],[1.91,888,282,1.53],[2.36,966,265,1.32],[2.8,1040,322,1.13],[3.23,1139,313,1.21],[3.94,1198,142,1.41],[4.8,1372,-66,1.24],[5.3,1554,-111,1.53]])
 const hit=cue(t,1.81,2.12)
 glow(c,888,282,118+110*hit,'255,202,104',.67*(1-hit))
 star(p,888,282,(18+3*sin(t*5))*(1-hit))
 sparkle(p,(t-1.91)/.69,888,281,2.41)
 // Rows inherit a common bend with staggered arrival times.
 for(let i=0;i<17;i++){
    const col=i%6,row=Math.floor(i/6),lag=(5-col)*.108+.14*row
    const born=release+lag
    const x0=42+136*col+26*sin(i*9.1)-row*50
    const y0=296+124*row+23*cos(i*3.61)
    const size=.46+row*.18+.125*cos(1.54*i)
    const path=q=>{
       const u=q-born
       const x=x0+248*u+29*sin(u*3.2+i*.83)+16*u*u
       const y=y0-39*u-39*u*u-95*sin(1.96*u+.17*col-.41*row)+17*sin(3.34*u+i)
       return [x,y,size*(.77+.28*cue(u,0,1.1)+.08*sin(3*u+i))]
    }
    const u=t-born,alpha=cue(u,-.12,.35),[x,y]=path(Math.max(born,t))
    const v=cue(u,-.6,.06)*(1-alpha)
    if(v>0){glow(c,x,y,46,'255,220,131',v*.57);star(p,x,y,12*v)}
    swim(c,t,path,i%4===1?2:1,i+5,alpha)
 }
 swim(c,t,leader,0,0)
}
function sky(c,p,t,dx){
 for(let i=0;i<17;i++){
   const row=Math.floor(i/6),col=i%6
   const delay=.19+1.01*row+0.095*(5-col)+.12*sin(5*i)
   const anchor=118+col*150+22*cos(i*5.3)+(26)*row
   const h=554+21*row+7*sin(i*4.8)
   const u=t-delay,launch=anchor-dx
   if(u>0&&u<1.04){
     p.tint(1-u/1.04,()=>p.oval(launch,h,46*u,6*u,null,'#fee7b7',1.4))
     glow(c,launch,h,44,'255,191,96',.51*(1-u))
   }
   if(u<-.02)continue
   const path=q=>{
     const s=q-delay,w=cue(s,.22,1.85)
     return [anchor-72*cue(q,0,9)+61*s+155*w*(s-.91)+35*sin(s*2.62+i*.8)*cue(s,0,1.9),
       h-421*(1-exp(-s*.92))-52*s+51*w*sin(2.61*s+.52*col-row)+26*sin(4*s+i)*w,
       (.37+.126*row+.097*sin(7.12*i))*(.68+.47*cue(s,0,1.76))]
   }
   c.save()
   c.beginPath();c.rect(0,-100,1344,100+h+2);c.clip()
   swim(c,t,path,i%3?1:2,i+40,cue(u,-.035,.18))
   c.restore()
 }
 const arc=q=>curve(q,[[-.1,775,586,.82],[0,795,554,.89],[.73,877,337,1.11],[1.61,1013,213,1.18],[2.24,1154,242,1.29],[2.83,1212,167,1.05],[3.49,1037,88,.79],[4.18,684,113,1.14],[4.86,404,173,1.38],[5.19,368,214,1.52],[5.67,506,201,1.85],[6.25,773,135,1.52],[6.71,1055,142,1.21],[7.61,1178,274,.99],[8.31,1260,260,.71],[9.55,1470,109,.66],[10.1,1610,80,.66]])
 const [x,y,z]=arc(t),yaw=1-cue(t,2.48,3.13)+cue(t,4.94,5.59)
 const [lx,ly]=arc(t-.065),[rx,ry]=arc(t+.065)
 const a=Math.atan2((ry-ly)*(yaw*2-1),Math.hypot(rx-lx,10))
 c.save();c.beginPath();c.rect(0,0,1344,558);c.clip()
 glow(c,x,y,76*z,'255,169,57',.34)
 turn(c,t,x,y,z,yaw,a)
 c.restore()
}
module.exports={submerged,sky}
