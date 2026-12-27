// Lanterns pivot around their hooks. The folds of the plane meet at its keel.
const {cos,sin,PI}=Math
const ink='#594535',wire='#685540'
function lantern(p,x,y,s,hue,t,wind){
 const size=[.76,1,.85][hue]
 p.pose(x,y,wind*.12+.058*sin(t*3+x*.002),()=>{
   p.line(0,0,0,14,wire,2)
   p.oval(0,13,9,3,'#754837',ink,1.3)
   const colors=['#ce5b3e','#dd9848','#58847f']
   p.path('M -8 15 C -44 24 -30 62 -9 71 Q 0 75 9 71 C 30 62 44 24 8 15Z',colors[hue],ink,1.7)
   p.oval(-6,41,15,24,'#ffe69b41')
   for(let i=-3;i<4;i++)p.path(`M ${2.5*i} 15 Q ${12*i} 41 ${i*2.6} 71`,null,i>0?'#71391d99':'#ffdf9788',.95)
   p.oval(0,73,10,3,'#714838',ink,1.2)
   p.oval(0,77,4,3,'#f8cc78',ink,1.3)
   for(let i=-3;i<=3;i++)p.line(0,79,i+sin(t*4)*3-6*wind,105+cos(i*4)*2,colors[hue],1.3)
 },s*size,s*(1.16-.12*hue))
}
function string(p,scroll,t,wind){
 const n=Math.floor(scroll/650)
 for(let k=n;k<=n+2;k++){
  const x=k*650-scroll
  p.path(`M ${x} -21 q 325 101 650 0`,null,wire,2.2)
  for(let i=1;i<=3;i++){
    const hue=(k+i)%3
    if((k+i)%5!==0)lantern(p,x+162.5*i,-21+202*(i/4)*(1-i/4),.59+.13*hue,hue,t+k,wind)
  }
 }
}
function glints(p,t){
 for(let i=0;i<116;i++){
   const x=(i*143.39+11*t+14*sin(.6*t+i))%1280,y=377+i*13.12%149
   const k=.5+.5*sin(t*2.73+i*6.57)
   p.line(x-k*18,y,x+11*k,y+.38*sin(i),'#fff7dbb4',1.85*k)
 }
}
function sampan(p,x,y,s,t,wind){
 p.pose(x,y+1.66*sin(t*2.4),.011*sin(t*1.8),()=>{
  for(let i=0;i<15;i++){
    const f=1-.055*i
    p.line(-134*f+7*sin(i+t),7+i*2,130*f+13*cos(i+t),7+i*2,'#82644254',i%2?2:1)
  }
  p.path('M -184 -45 Q -131 -12 -42 -23 Q 123 -18 180 -52 Q 161 -13 107 1 L -120 1 Q -154 -8 -184 -45Z','#946141',ink,2.7)
  p.path('M -175 -36 Q -132 -19 -52 -21 Q 118 -19 174 -47 L 165 -35 Q 96 -14 -14 -15 Q -124 -12 -165 -27Z','#e6aa56',ink,1.5)
  p.path('M -154 -20 Q -94 -1 120 -10 Q 95 2 -125 1Z','#57473b')
  for(let i=0;i<27;i++)p.line(-136+10*i,-11,-142+10*i,-17,'#48393299',1)
  for(let v of [-110,75]){
    p.line(v,-26,v+6,-132,wire,4)
    p.line(v-1,-24,v+5,-133,'#f4c985',1)
  }
  p.path('M -105 -130 Q -6 -88 81 -130',null,ink,1.3)
  for(let i=0;i<5;i++)lantern(p,-90+39*i,-124+14*sin(i*.78),.65+.08*(i%2),i%3,t+i,wind)
  p.line(-66,-35,106,-41,ink,4);p.line(25,-24,132,-84,ink,3)
  p.poly([[124,-82],[152,-102],[156,-95],[127,-78]],'#956338',ink,1.6)
 },s)
}
function swifts(p,t){
 for(let k=0;k<5;k++){
  const x=(201+t*43+k*71)%1470-69,y=101+27*sin(k*8+t*.91)+28*(k%3)
  const d=sin(t*6.3+k*3.77)*9
  p.path(`M ${x-15} ${y-d} q 8 -6 15 ${d} q 10 ${-d-7} 17 ${-d} q -9 -2 -17 ${d+3}Z`,'#57483b',ink,1)
 }
}
function flight(p,plane,t){
 if(!plane)return
 const {x,y,a,s,dock}=plane,z=(1-dock)*sin(t*4)*6
 p.pose(x,y,a,()=>{
   p.poly([[-52,-42+z],[64,-26],[1,0],[-15,-19]],'#eca338',ink,1.8)
   p.poly([[-58,-13-z],[64,-26],[-5,-2],[-18,-4]],'#ffcf61',ink,1.8)
   p.poly([[-51,-42+z],[64,-26],[-19,-18]],'#ffe5a2',ink,1.5)
   p.poly([[-18,-11],[1,0],[64,-26]],'#cc722c',ink,1)
   p.path('M -18 -18 L 1 0 M -48 -10 L 47 -24',null,'#885739',1)
   for(let i=1;i<11;i++)p.line(-16+i*4,-17-i*.6,-19+i*4,-14-i*.6,'#9b542a',.69)
 },s)
}
function petals(p,t,wind){
 for(let i=0;i<33;i++){
  let z=.38+(i*73%133)*.012
  const x=1440-((130*t+27*sin(t*2+i))*z+i*219.99)%1620,y=835-((885-((73*t*z+31*cos(t+i)+i*176.3)%885)))
  if(x>265&&x<810&&y<490&&y>40)continue
  p.pose(x,y,t*2+i,()=>p.path('M -7 0 Q -3 -5 3 -3 L 6 -1 Q 7 4 -7 0Z',i%2?'#c6574caa':'#e5aa47d9','#8a493d77',.81),z,.7+wind*sin(t*4+i))
 }
}
module.exports={string,glints,sampan,swifts,flight,petals}
