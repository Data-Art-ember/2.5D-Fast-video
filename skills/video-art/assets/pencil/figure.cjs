const face=require('./face.cjs')
const {cos,sin,PI,hypot,atan2}=Math
const {lerp}=require('./motion.cjs')
const ink='#3a302b',red='#ce5442',coral='#f38969',shade='#a03e35',skin='#ffdfb6',blue='#394951'
function segment(p,[x,y],[u,v],paint){
 p.pose(x,y,atan2(v-y,u-x),()=>paint(hypot(v-y,u-x)))
}
function leg(p,{x,y,a,knee},near){
 const f=near?blue:'#323941',l=near?'#809293':'#637276'
 p.pose(x,y,a,()=>{
  p.path('M -10 -18 L 8 -17 10 0 -11 3 Z','#fff2d7',ink,1)
  p.path('M -14 -2 Q -9 3 1 0 L 8 -6 Q 16 -4 19 1 Q 23 6 33 7 Q 41 8 39 17 L 37 19 L -14 19 Q -19 17 -14 -2Z','#fff1d8',ink,1.55)
  p.path('M -15 12 Q 25 15 39 12 L 39 17 Q 27 20 -15 19Z','#dbc5a9',ink,1.1)
  p.path('M -13 1 Q -4 1 7 13 L -14 12Z',red,ink,.8)
  for(let i=0;i<3;i++)p.line(9+i*3,4+i*2,14+i*4,-2+i*2,ink,1.25)
  p.path('M 24 12 Q 26 6 30 7 M 8 0 Q -4 -10 10 -4 Q 18 -11 14 0',null,ink,.9)
 })
 segment(p,[0,-8],knee,d=>{
   const path=`M -13 -21 Q ${d*.55} -29 ${d+2} -19 Q ${d+22} 2 ${d} 20 L 12 28 Q -25 24 -13 -21Z`
   p.path(path,f,ink,1.8)
   p.path(`M 6 -14 Q 58 -24 ${d-14} -14 L 54 -14Z`,l)
   for(let i=0;i<7;i++)p.line(26+i*9,14,45+i*9,19,'#231d1f88',.85)
 })
 segment(p,knee,[x,y],d=>{
   p.path(`M -11 -19 Q ${d*.65} -13 ${d-7} -24 Q ${d+2} -6 ${d-1} 8 L ${d-4} 24 Q ${d*.65} 18 21 21 L -10 20`,f,ink,1.6)
   p.path(`M -10 -15 Q 12 -13 ${d-9} -21 L ${d-12} -16 L 28 -8 L 2 3 L 7 -9Z`,l)
   p.path(`M 2 17 L ${d-21} 10 L 44 10 L 9 3 L 21 11 L 0 8Z`,'#1f283266')
   p.path(`M ${d-15} -19 Q ${d-8} -5 ${d-12} 20 M 4 2 L 24 -7 M 10 19 L 23 8`,null,ink,1)
   for(let i=0;i<9;i++)p.line(d-44+4*i,17,d-35+4*i,5,'#c5b7a75c',.9)
 })
}
function hand(p,arm,run){
 const {end,roll,reach,wave}=arm
 const a=lerp(lerp(roll,-.1,reach),-1.65+.27*sin(arm.clock*7),wave)
 p.pose(...end,a,()=>{
   if(wave>.33){
    p.path('M -6 -6 Q 2 -5 9 -10 L 17 -15 Q 22 -16 15 -6 L 32 -8 Q 38 -8 32 -4 L 23 -3 L 37 -3 Q 42 -2 37 1 L 24 2 L 34 3 Q 40 4 33 7 L 23 6 L 29 9 Q 34 13 26 12 L 14 10 Q 8 10 0 6 L -6 6Z',skin,ink,1.14)
    p.path('M 8 -6 L 15 1 M 13 7 Q 14 2 18 0',null,'#b67150',.9)
   }else if(reach>.25){
    p.path('M -8 -6 Q 9 -2 16 -11 Q 19 -13 20 -10 L 15 -4 L 28 -6 L 37 -12 Q 41 -14 40 -10 Q 46 -14 43 -8 L 33 1 Q 21 8 8 6 L -8 6Z',skin,ink,1.2)
    p.path('M 40 -10 L 31 -3 L 23 -1 M 32 0 L 35 -4',null,'#904d3c',.9)
   }else if(run){
    p.path('M -6 -6 L 7 -7 Q 17 -13 23 -9 L 26 -6 L 26 0 Q 25 5 19 6 L 11 7 L -7 6Z',skin,ink,1.4)
    p.path('M 20 -7 Q 15 -4 17 2 L 21 1 M 23 0 L 24 4 M 18 0 L 19 5',null,ink,.98)
   }else{
    p.path('M -6 -6 L 9 -8 L 19 -6 L 25 -4 Q 29 1 22 0 L 18 -1 L 31 2 Q 36 5 30 6 L 31 8 L 26 10 L 13 8 L 4 6 L -6 6Z',skin,ink,1.2)
    p.path('M 30 6 L 20 4 M 29 8 L 18 6',null,'#9d6244',.85)
   }
 })
}
function arm(p,a,near,state){
 const {shoulder,hinge,end}=a
 const color=near?coral:'#d9654e',fold=near?red:shade
 hand(p,{...a,clock:state.time},state.run)
 segment(p,shoulder,hinge,d=>{
  p.path(`M 2 -18 Q ${d*.54} -16 ${d-2} -12 L ${d+3} -6 L ${d+10} 9 L ${d} 15 L 3 18 Q -18 16 -15 -4 Q -14 -16 2 -18 Z`,color,ink,1.65)
  p.path(`M -9 11 Q -8 -3 42 8 L 18 6 L ${d} 9 L ${d-3} 14 L 2 16Z`,fold)
  p.path(`M -11 -6 Q -7 -22 39 -13 L 7 -12Z`,'#ffdb9c')
  for(let i=0;i<12;i++)p.line(11+i*4,8,19+i*4,15,'#873b35a0',.65)
 })
 segment(p,hinge,end,d=>{
  p.path(`M -5 -10 L 4 -12 L 10 -10 Q ${d*.52} -15 ${d} -10 L ${d} 10 L 15 13 L 6 16 L -8 11`,color,ink,1.5)
  p.path(`M -8 8 L 7 -5 L 4 5 L 25 0 L 14 7 L ${d} 6 L ${d} 10 L 14 12 L 4 14 Z`,fold)
  p.path(`M 2 -12 L 16 -7 M 9 12 L 22 3 M ${d-7} -10 L ${d-7} 9 M ${d-4} -9 L ${d-4} 10`,null,'#94463b',.96)
  p.line(16,-9,d-8,-8,'#ffd49e',1.45)
 })
}
function silk(p,state,back){
 const {time:t,wind:w,halt,run,swing}=state
 const speed=run?1:.25*(1-halt)
 const x=-32-81*w-91*speed+15*sin(t*5),y=130-51*speed+11*cos(5*t)
 if(back){
   p.path(`M -23 -55 Q -38 23 ${x*.57} ${y*.47} Q ${x*.9} ${y*.7} ${x-38} ${y-2} Q ${x-23} ${y-2} ${x} ${y+22} Q ${x+29} ${y+37} ${x+74} ${y+20} Q -33 61 21 -5 L 19 -46 Z`,red,ink,2)
   p.path(`M -25 -9 Q ${x*.5} ${y*.95} ${x-12} ${y+14} Q ${x+28} ${y+38} ${x+65} ${y+20} Q ${x*.46} ${y+26} -25 -9Z`,shade)
   for(let k=0;k<6;k++)p.path(`M -22 -23 Q ${x*.42} ${y*.85} ${x-27+k*8} ${y+2+k*4}`,null,k%2?coral:'#7b3830',.85)
 }else{
   const ahead=Math.max(0,...state.legs.map(l=>l.knee[0]))
   const u=ahead*.68-21*speed-12*w,m=y+21+20*speed+6*swing
   p.path(`M 1 -41 Q ${u+49} 29 ${u+35} 84 Q ${u+33} ${m-25} ${u+22} ${m} Q ${u-12} ${m-8} ${u-55} ${m+4} L ${x*.41} ${m+5} Q ${u+13} 80 0 -28Z`,coral,ink,1.61)
   p.path(`M 6 -12 Q ${u+24} 91 ${u-26} ${m-6} L ${x*.4} ${m+3} Q ${u+16} 92 6 -12Z`,red)
   p.path(`M 17 -10 Q ${u+46} 58 ${u+22} ${m-8} Q ${u+32} 42 17 -10Z`,'#ffd79c')
   p.path(`M ${u+25} ${m-8} Q ${u-10} ${m-16} ${u-52} ${m-4} M 6 -13 Q ${u+22} 79 ${u+6} 99`,null,'#97372c',.9)
   for(let i=0;i<6;i++)flower(p,u+13-i*3+5*sin(i*2),m-25-9*i,i,.61)
 }
}
function flower(p,x,y,a,s=1){
 p.pose(x,y,a,()=>{
  for(let n=0;n<5;n++)p.pose(0,0,n*2*PI/5,()=>p.oval(0,3.7,1.8,3,'#ffdfa5'))
  p.oval(0,0,1.8,1.8,'#b95638')
 },s)
}
module.exports=function figure(p,s){
 silk(p,s,true)
 leg(p,s.legs[0],false)
 leg(p,s.legs[1],true)
 silk(p,s,false)
 arm(p,s.arms[0],false,s)
 p.pose(0,0,s.lean,()=>{
   p.path('M -11 -176 L -15 -143 L 8 -136 L 17 -144 L 9 -176Z',skin,ink,1.5)
   p.path('M -11 -165 L -10 -147 L 11 -156 L 9 -167Z','#c6745c')
   p.path('M -18 -158 L 14 -155 L 17 -143 Q 32 -131 35 -107 Q 36 -97 27 -88 Q 20 -64 27 -37 L 34 -10 L 14 10 L 0 -24 L -27 8 Q -34 0 -32 -21 Q -23 -61 -29 -88 Q -42 -137 -19 -145 Z',coral,ink,1.95)
   p.path('M -30 -118 Q -18 -49 9 -29 L -3 -33 Q -21 -31 -29 -8 Q -23 -60 -30 -118Z',red)
   p.path('M 16 -142 Q 40 -114 28 -93 Q 31 -111 16 -142Z','#ffddb1')
   p.path('M -19 -145 Q -3 -140 17 -145 Q 18 -122 34 -110 M 12 -43 L 21 -60 M -1 -26 L -2 -56',null,'#8d4032',1.1)
   for(let k=0;k<4;k++)p.oval(17+3*k,-142+8*k,2,2,'#ffeaba',ink,.65)
   for(let k=0;k<5;k++)flower(p,8+12*sin(k*1.5),-109+k*10,k,.79)
   p.pose(1,-200,s.head,()=>face(p,s))
 })
 arm(p,s.arms[1],true,s)
}
