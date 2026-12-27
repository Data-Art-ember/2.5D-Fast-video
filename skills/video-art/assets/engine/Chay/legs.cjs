const {sin,cos,atan2,min,max}=Math
const {sneaker}=require('../src/stride.cjs')
const {along,brush}=require('./brush.cjs')
const {ground}=require('./clock.cjs')
const thread='#29252a',ink='#422d23'
const point=(a,b,f,d=0)=>{
 const x=b[0]-a[0],y=b[1]-a[1],n=Math.hypot(x,y)
 return [a[0]+x*f+y/n*d,a[1]+y*f-x/n*d]
}
function bare(ctx,{hip:h,knee:k,ankle:a,side,angle,p:phase}){
 const p=brush(ctx,1631+side*874)
 const {shape,clip,hatch,wash,patch,ink:s,line}=p
 const u=(f,d)=>point(h,k,f,d).join(' '),v=(f,d)=>point(k,a,f,d).join(' ')
 const turn=Math.acos(max(-1,min(1,((k[0]-h[0])*(a[0]-k[0])+(k[1]-h[1])*(a[1]-k[1]))/(99*109))))
 const fold=13.25*Math.tan(turn/2),cap=19.3*Math.tan(turn/4)
 const contour=`M${u(.1,-22)} Q${u(.19,4)} ${u(.1,23)}
 C${u(.31,28)} ${u(.84,15)} ${u(1,14.5)}
 C${u(1+cap/99,14.5)} ${v(-cap/109,14.5)} ${v(0,14.5)}
 C${v(.27,14.5)} ${v(.81,7.3)} ${v(1.043,9.6)}
 Q${v(1.12,.3)} ${v(1.046,-9)}
 C${v(.73,-7.6)} ${v(.55,-16)} ${v(.417,-16.4)}
 Q${v(.28+fold/288,-14.9)} ${v((fold+8)/109,-13.25)}
 Q${v(fold/109,-13.25)} ${u(1-(fold+8)/99,-13.25)}
 Q${u(.40,-25.6)} ${u(.1,-22)}Z`
 shape(contour,side?'#f1cda8':'#f9daba',1.62,.97,ink)
 clip(contour,()=>{
   along(p,h,k,()=>{
     wash('M-31 22 L35 27 L31 49 Q11 48 4 51 Q-14 56 -33 54Z','#a15530',.59,1.26)
     hatch(-6,48,22,8,-.69,2.16,.47,.99,'#8b5130')
     wash('M-24 39 C-11 64 -10 73 -9 82 Q-8 93 -12 98 Q-10 85 -16 77Z','#d98f63',.45,1.3)
     wash('M3 53 Q15 46 20 50 Q22 78 9 93 L5 87 L1 89Z','#fff0cf',.75,1.6)
     patch(6,95,10,11,.39,'#e5a075')
   })
   along(p,k,a,()=>{
     wash('M-11 9 Q-9 15 -9 25 C-14 46 -6 73 -6 89 L-7 110 L-24 108 L-23 29 Q-14 29 -11 9Z','#c97853',.44,1.5)
     wash('M4 11 Q12 8 12 12 L10 58 L6 77 C-2 62 -3 43 0 36Z','#ffeeca',.61,1.8)
     patch(3,43,6,25,.31,'#fff5dc')
     s('M-9 106 Q-1 102 1 106',.87,.54,ink)
     line(3,22,7,71,2.4,.39,'#fff7d7',3)
   })
   patch(k[0]-2,k[1]+2,13,12,.23,'#f7d3ac')
   if(side)p.fill(contour,'#995339',.093)
 })
 // Rotation and ankle position come from the same rolling sole used by the contact test.
 p.pose(...a,angle+.432,()=>p.pose(-754,-641,0,()=>{
   const shoe=brush(ctx,2911+side*21,(x,y)=>{
     const w=max(0,min(1,(631-y)/10))
     return [x+w*(2.5*sin(phase*5)+.7),y+w*2.9*cos(phase*6.28)]
   })
   sneaker(shoe)
   if(side)p.wash('M744 650 Q763 663 785 641 L806 643 L759 665 L752 673Z','#795943',.17,.55)
 }))
}
function seat(ctx,y){
 const p=brush(ctx,317)
 p.pose(0,y,0,()=>{
   p.shape('M-37 -18 L33 -23 Q46 3 33 21 L15 37 L-14 35 Q-45 29 -37 -18Z','#434856',1.59,.94,thread)
   p.hatch(-4,14,27,15,-.87,2.17,.33,.94,thread)
 })
}
function shorts(ctx,{hip:h,knee:k,side}){
 const p=brush(ctx,87+side*229)
 const {shape,clip,patch,hatch,ink:s,wash,line}=p
 const angle=atan2(k[0]-h[0],k[1]-h[1])
 p.pose(...h,-angle*.85,()=>{
   const denim='M-31 1 Q-28 -19 9 -17 Q31 -15 30 11 L32 35 Q20 38 -28 39 Q-32 25 -31 1Z'
   p.fill(denim,side?'#454958':'#606d76')
   clip(denim,()=>{
     wash('M-32 2 L28 -21 L23 8 Q-4 6 -1 30 Q-8 24 -4 15 Q-13 18 -17 6 L-31 22Z','#20232e',.74,1.22)
     patch(12,26,18,10,.55,'#c0beb4')
     wash('M-4 21 Q19 11 31 14 L34 33 L5 31 L7 28Z','#c0c1b2',.28,.84)
     hatch(-18,20,24,24,-.74,2.21,.61,1.2,thread)
     hatch(-19,18,20,18,.78,1.98,.45,.9,thread)
     hatch(13,22,10,7,-.87,2.25,.68,.87,'#b9b9b0')
     if(side)p.fill(denim,'#302c33',.32)
   })
   s('M-30 9 Q-34 18 -28 35 M30 7 Q29 20 32 37 M-.6 3 L-2 14 L2 16 L1 33 M1 16 Q17 5 30 13',1.2,.86,thread)
   shape('M-30 30 Q0 32 32 29 L33.5 40 Q26 43 -30.8 42Z',side?'#85837f':'#aba89f',1.55,.94,thread)
   wash('M-29 31 Q-17 33 -4 30 L3 41 L-29 42Z','#434754',.66,.68)
   hatch(-17,36,13,4.6,-.95,1.64,.46,1)
   line(2,31,3,41,1.03,.91,thread);line(4,31,5,41,1.48,.65,'#f7edd6')
 })
}
function shadow(ctx,q,legs){
 const p=brush(ctx,339)
 const amp=.91+.12*sin(q.rhythm)
 p.pose(0,ground,0,()=>{
   p.pose(0,0,0,()=>{
     p.wash('M-232 -8 L-176 -9 Q-158 -17 -125 -13 L-64 -16 Q-25 -13 4 -8 L87 -6 L119 2 Q66 13 9 9 L-104 12 Q-184 5 -202 2Z','#6b5440',.21,1.9)
     p.patch(-12,0,118,9,.24,'#68513d')
     p.hatch(-34,0,138,9,-.23,2.7,.54,1.43,'#534032')
   },amp,amp)
   for(const l of legs){
     const [x,y]=l.ankle,light=Math.exp(-Math.max(0,643-y)*.038)
     p.pose(x+25*cos(l.angle)-22*sin(l.angle),0,0,()=>{
       p.patch(0,0,55,6,.24+.27*light,'#443326')
       p.hatch(1,0,42,5,-.33,1.94,.29+.45*light,1.31,'#39281f')
       p.line(-30,0,32,.4,3,light*.92,'#302218')
     })
   }
 })
}
module.exports={bare,shorts,seat,shadow}
