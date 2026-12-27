const {brush,cache,cream,cue,sparkle,curve}=require('./atelier.cjs')
const {foreleg,poses}=require('./foreleg.cjs')
const {fish}=require('./carp.cjs')
const {door,blooms}=require('./oldtown.cjs')
const {sin,cos}=Math
const fur='#403b3a',line='#221e21',ash='#797067'
function cathead(c,p){
 const d='M-83 -23 Q-95 -72 -88 -110 Q-76 -114 -41 -75 L-31 -65 Q0 -73 33 -63 Q60 -99 83 -105 Q90 -103 84 -52 L79 -22 Q109 17 77 48 L85 45 Q68 64 53 65 Q-9 101 -62 65 L-60 67 Q-87 58 -94 36 L-88 38 Q-104 18 -83 -23Z'
 p.shape(d,fur,2.1,.95,line)
 p.clip(d,()=>{
   p.wash('M-82 -100 L-52 -59 -76 -34Z M54 -60 L78 -97 75 -36Z','#ba7e65',.94)
   p.wash('M-75 -97 L-49 -58 -74 -51Z M52 -57 L76 -92 70 -64Z','#f8c995',.55)
   p.hatch(-50,2,41,64,-1.1,2.58,.8,1.55,line)
   p.hatch(61,3,33,56,.93,2.73,.67,1.45,line)
   p.patch(-8,-36,53,27,.21,ash)
   p.shape('M-78 63 Q-44 54 -35 32 C-15 21 -12 2 -3 -16 Q2 -24 4 -8 Q5 19 30 22 Q54 28 65 56 L43 99 -49 89Z','#fff1d3',1.4,.64,ash)
   for(let i=0;i<150;i++){
     const x=p.r(-85,85),y=p.r(-89,68)
     p.line(x,y,x+x*.077,y+10,p.r(.41,1.4),p.r(.12,.48),cream,1)
   }
   p.hatch(7,55,42,17,.2,2.04,.48,1.38,ash)
 })
 p.shape('M-8 21 Q-5 18 7 21 Q10 24 0 29 Q-7 26 -8 21Z','#a65946',1.05,.86,line)
 p.ink('M0 29 Q2 43 15 35 M0 29 Q-6 43 -16 34',1.72,.96,line)
 for(let d of [-1,1])p.pose(0,0,0,()=>{
    p.ink('M31 -25 Q47 -37 59 -26',1.92,.86,cream)
    for(let a=0;a<5;a++){
      p.line(17+6*(a%2),29+a*2.47,105+a*3,20+a*10,1.27,.96,cream,-8)
      p.line(18+6*(a%2),30+a*2.47,104+a*3,21+a*10,.94,.92,line,-8)
    }
 },d,1)
}
function paw(p,x,y,a){
 p.pose(x,y,a,()=>{
   p.shape('M-22 -5 Q-22 -22 -8 -20 Q8 -27 17 -14 Q28 -6 20 10 Q16 20 -1 19 Q-23 18 -22 -5Z',cream,1.68,.85,line)
   p.ink('M-10 14 Q-15 9 -10 3 M4 17 Q0 11 5 4 M-8 -16 L-14 -11',1.17,.87,ash)
   p.hatch(7,-10,12,7,-.63,2.3,.41,1.33,ash)
 })
}
function catWindow(){
 const head=cache(276,218,(c,p)=>p.pose(138,121,0,()=>cathead(c,p)),2.75)
 const room=cache(1344,756,(c,p)=>{
   c.fillStyle='#d6b77d';c.fillRect(0,0,1344,756)
   p.shape('M120 0H997V684H120Z','#655346',4,.86)
   for(let i=128;i<957;i+=72){
     p.line(i,-10,i,681,4,.82,'#413632')
     p.hatch(i+26,292,37,334,-.92,4.8,.72,1.92,'#493a31')
   }
   door(p,-71,-72,235,806);door(p,896,-29,224,730)
   p.hatch(1165,276,64,336,-.73,3.8,.51,1.92,'#795337')
   blooms(p,824,-75,563,259)
   p.line(0,662,1344,661,16,.97,'#563a2a')
   for(let i=0;i<20;i++)p.line(0,669+i*5,1344,669+i*5,2,.72,'#836344',p.r(-14,12))
 },1.5)
 return (c,t)=>{
  const zoom=1.045+.071*cue(t,0,1.53)-.043*cue(t,1.59,2.77)
  c.translate(450*(1-zoom),333*(1-zoom));c.scale(zoom,zoom)
  room(c)
  const p=brush(c,2838),u=cue(t,.51,1.45),grab=poses[Math.round(t*48)][7]
  const [x,y]=curve(t,[[0,-21,174],[.52,354,135],[1.21,698,250],[1.43,808,155],[1.75,919,88],[2.17,1080,94],[2.71,1620,286],[3,1800,300]])
  p.pose(473,420,0,()=>{
   p.shape('M-75 112 Q-101 86 -81 18 L83 9 Q117 38 103 113Z',fur,2.6)
   p.hatch(-61,67,28,47,-1,2,.9,1.52,line)
   p.wash('M-49 24 Q-17 62 -17 104 Q57 102 58 36Z',cream,.93)
   foreleg(p,t,paw,true)
   p.pose(19*grab+6*u,6-25*grab,.13-.26*u+.058*sin(5*t),()=>{
     head(c,-138,-121)
     for(let d of [-1,1]){
       const blink=1-.94*cue(t,2.35,2.44)*(1-cue(t,2.44,2.57))
       p.pose(37*d,-4,0,()=>{
        p.shape('M-19 -8 Q-7 -20 12 -14 Q23 -11 18 5 Q14 21 -6 18 Q-19 14 -19 -8Z','#e7b658',1.9,.99,line)
        p.spot(10*Math.tanh((x-463)/315),-5+5*Math.tanh((y-315)/183),8.3,13.8,line,1)
        p.spot(9*Math.tanh((x-463)/315)-3,-9+5*Math.tanh((y-315)/183),3.72,3.93,'#fffcdf',1)
       },1,blink)
     }
   })
   paw(p,-64,106,-.06)
   foreleg(p,t,paw)
  },2.09)
  fish(c,t,x,y,1.45,-.47*cos(3.4*t)-.39*cue(t,1.1,1.54)+.49*cue(t,1.54,2.1))
  sparkle(p,(t-1.45)/.29,784,234,.34)
 }
}
module.exports={catWindow}
