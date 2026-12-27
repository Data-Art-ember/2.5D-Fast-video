// The two poses share a jaw, brow, eye line and the tie at the back of the head.
const {sin,cos,PI}=Math
const ink='#382f2a',dark='#362f2b',shine='#c29a6a',skin='#ffe4ba',shade='#dea17e'
function tail(p,{time:t,wind:w,run,halt}){
 const f=sin(t*6),g=sin(t*5.6+.35),speed=(run?1:.34)*(1-halt)
 const x=-(56+speed*79+w*41+8*g),y=126-76*speed-56*w+12*f
 p.pose(-38,-19,-.07*g,()=>{
   const shape=`M 8 5 C -24 -33 -35 ${y*.47} ${x*.52} ${y*.68}
    Q ${x*.8} ${y+12} ${x-14} ${y-8}
    Q ${x-3} ${y+10} ${x+33} ${y+8}
    L ${x+10} ${y+16} Q ${x*.52} ${y+32} -28 ${y*.56+15}
    Q -8 15 7 13 Z`
   p.path(shape,dark,ink,1.6)
   for(let i=0;i<22;i++){
     const v=i/21, e=x+v*33, b=y-5+v*25
     p.path(`M 3 ${v*11} C -39 ${v*24-35} ${x*.51} ${b+36*v} ${e-11} ${b+8*sin(i)}`,null,i%3===0?'#251f1eaa':'#f9c69345',p.r(.4,1.25))
   }
   p.path(`M 4 2 Q -33 -16 -55 ${y*.5} T ${x-32} ${y-2} M -1 7 Q -38 ${y+8} ${x*.68} ${y+23}`,null,ink,.8)
   p.path(`M 0 4 Q -26 -21 -31 -5 L -29 7 L -12 4 L -27 15 L -19 23 Q 0 15 5 6 Z`,'#e8a640',ink,1.1)
   for(let k=0;k<2;k++){
    const a=-50-26*w-20*speed-k*16,b=24-30*speed+10*cos(6*t+k)+16*k
    p.path(`M -2 4 C -24 24 -40 ${b-14} ${a} ${b} L ${a-2} ${b+6} C -39 ${b-10} -22 37 0 9Z`,'#ecaf51',ink,.85)
   }
   p.oval(1,6,5,6,'#ffce6b',ink,1)
 })
}
function eye(p,x,y,scale,open,look,flip){
 p.pose(x,y,0,()=>{
   p.path('M -11 -13 Q -2 -18 7 -13 Q -3 -16 -11 -12',ink,ink,.7)
   p.path('M -10 1 L -14 -1 M -9 0 L -12 -3',null,ink,1)
   if(open<.16){
     p.path('M -11 2 Q -2 -4 7 2',null,ink,2.1)
     return
   }
   p.pose(0,1,0,()=>{
     p.path('M -10 -1 Q -2 -9 7 -2 Q 5 9 -6 5 Z','#fff4d8')
     p.oval(1+look,-.15,4.65,6.45,'#4a3729',ink,.85)
     p.oval(1+look,-1.5,3,4.25,'#241e1a')
     p.oval(2.35+look,-3,1.55,1.45,'#fff8df')
     p.line(look-1,4,look+1,4.6,'#d48e51',1.4)
     p.path('M -11 -1 Q -2 -11 7 -2 Q -1 -7 -11 1Z',ink,ink,1.3)
     p.path('M -3 7 Q 2 8 5 6 M -8 -8 Q -2 -11 4 -7',null,'#78513d',.64)
   },1,open)
 },scale*(flip?-1:1),scale)
}
function face(p,state){
 const {time:t,turn:q,run,head}=state
 tail(p,state)
 const smile=.1+.5*state.reach+q*.9
 const blink=Math.max(0,1-[2.75,5.32,8.83,13.2,15.8,19.5,27,29.69,32.52,34.1,38.16].reduce((a,k)=>Math.max(a,1-Math.abs(t-k)/.119),0))
 // The face turns toward the camera in the last shot.
 const nx=45-32*q, chin=20-17*q
 const shape=`M -34 2 Q -43 -43 -2 -46 Q 39 -46 40 -13
    Q 39 -1 ${40-3*q} 2 L ${45-8*q} 12 L ${39-3*q} 15
    Q ${39-q} 27 ${34-6*q} 32 Q ${31-12*q} 42 ${chin} 43
    Q -16 40 -23 24 L -35 15 Z`
 p.path(shape,skin,ink,1.48)
 p.clip(shape,()=>{
  p.path('M -42 -8 Q -11 17 1 44 L -42 44Z','#e49a7188')
  p.path('M -37 -13 Q -7 9 8 -13 L 12 -7 L 23 -16 L 47 -2 L 43 -42 L -30 -46 Z','#cb896760')
  for(let i=0;i<14;i++)p.line(-22+i,18,-11+i,38,'#702f1f60',.55)
 })
 p.path('M -24 6 C -34 -4 -38 17 -23 20 Q -16 20 -19 13',skin,ink,1.35)
 p.path('M -30 10 Q -27 5 -23 14 L -27 14',null,'#a86b55',1)
 p.oval(-24,20,2.3,2.6,'#ffe4a1',ink,.84)
 const lx=20-q*29
 p.oval(lx-6,14,10,5,'#e16e5b45')
 for(let i=0;i<6;i++)p.line(lx-12+2*i,16,lx-9+2*i,11,'#c7614e99',.62)
 eye(p,lx,2,1.01+.09*q,blink,2.05-2.7*q)
 if(q>.22)eye(p,33-7*q,2,Math.min(1,(q-.22)*1.6)*.83,blink,0,true)
 if(q>.16)p.path(`M ${nx-1} 8 L ${nx+2} 14 L ${nx-2} 15`,null,'#a06650',1)
 p.path(`M ${nx-7} 15 L ${nx-5} 16 L ${nx-3} 15`,null,'#a06650',1)
 const lip=32-23*q
 p.path(`M ${lip-7} ${24-smile*1.8} Q ${lip-2} ${25+smile*4} ${lip+6} 23 Q ${lip-2} ${26+smile*1.1} ${lip-7} ${24-smile*1.8}`,'#a75143','#743a30',1.18)
 p.line(lip-2,28,lip+1,28,'#bd7259',.88)
 const bangs=`M -24 7 Q -23 1 -29 5 L -32 8 L -21 32
 Q -46 18 -47 -13 C -49 -56 -7 -65 20 -51 Q 44 -41 45 -9
 L 39 -6 Q ${26+6*q} -11 ${20+5*q} -27 Q 14 -11 4 -9 L 10 -23
 Q 2 -4 -14 1 L -11 -10 Q -19 0 -15 ${23+2*sin(t*7)} Q -23 13 -24 7 Z`
 p.path(bangs,dark,ink,1.76)
 p.clip(bangs,()=>{
   for(let i=0;i<35;i++){
      const a=i*1.85
      p.path(`M ${12+a/4} -50 Q ${-32+a*.14} ${-53+a*.67} -55 ${-17+a*.76}`,null,i%4===0?'#221e1b':'#e1ac7d57',p.r(.48,1.3))
   }
   for(let i=0;i<15;i++)p.path(`M 8 -54 Q ${22+i*1.4} -35 ${4+i*3.3} -4`,null,'#d7aa7866',.66)
   p.path('M -27 -35 Q -12 -43 -1 -42 L -5 -39 L 3 -40 Q -17 -34 -31 -23 L -25 -32 L -37 -25Z','#d5ae7e48')
 })
 p.path(`M -42 -33 Q -17 -66 16 -53 M 16 -42 Q 45 -44 48 -9 M 20 -35 Q 13 -10 -6 0 M -16 -10 Q -23 12 ${-10-5*run} 30 M -25 -44 Q -1 -60 4 -60`,null,ink,.9)
 p.path('M 30 -44 Q 40 -35 43 -19 M -41 -28 Q -30 -47 -12 -49',null,shine,1.36)
}
module.exports=face
