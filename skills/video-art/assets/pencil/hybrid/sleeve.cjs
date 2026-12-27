// Local adaptation of the video-art Pencil sleeve.
const {along,brush}=require(__dirname+'/../../engine/Chay/brush.cjs')
const {sin,cos}=Math
const ink='#39251b',shade='#94501d',light='#ffdf99'
function sleeve(ctx,a,q){
 const p=brush(ctx,3801+417*a.side)
 const {shape,clip,ink:s,patch,hatch,wash,pose,line}=p
 const {shoulder,elbow,wrist,upper,lower,side}=a
 const ripple=2.5*sin(q.rhythm-.7+side)+1.7*q.wind
 // A slow open palm curls into a fist on the same wrist as the arm accelerates.
 const b=q.run*q.run*(3-2*q.run)
 pose(...wrist,-a.hand,()=>{
   const d=(v,u)=>v+(u-v)*b
   const tip=d(31,18),radius=d(9,13),thumb=d(7,4)
   const handPath=`M-10 -3 Q-${radius+1} 7 -${radius} ${tip-6}
    Q-8 ${tip+1} -4 ${tip} Q0 ${tip+3} 3 ${tip-1}
    Q7 ${tip} 8 ${tip-4} Q${radius+1} ${tip-5} ${radius+1} ${tip-9}
    L${radius+1} ${thumb} Q17 15 17 10 L11 -3Z`
   shape(handPath,'#f5d1aa',1.43,.98,ink)
   clip(handPath,()=>{
     wash(`M-13 0 L-4 ${tip-5} L8 ${tip-10} L16 ${tip-3} L-5 37 L-14 18Z`,'#c2774e',.48)
     patch(6,7,7,6,.36,'#ffedc8')
     for(let j=0;j<3;j++){
       const x=-4+6*j,y=tip-.66*j*j
       s(`M${x} ${y} q${d(-1,-4)} ${d(-5,-2)} ${d(-2,0)} ${d(-13,-6)}`,1.01,.86,'#844b32')
     }
     s(`M10 5 Q6 ${thumb} 12 11`,1.05,.89,'#904d32')
     line(6,10,8,15,1.25,.72,'#ffefcd')
   })
 })
 pose(...shoulder,-upper,()=>{
   const b=lower-upper
   const f=(x,y)=>[x*cos(b)+y*sin(b),72+y*cos(b)-x*sin(b)].join(' ')
   const d=`M-20 -2 C-13 -24 14 -27 19 -10 Q25 0 22 14
   Q19 23 21 28 L23 35 Q21 42 20 48
   Q${f(20,17)} ${f(18,25)} Q${f(17,34)} ${f(17,39)}
   Q${f(17,44)} ${f(13,46)} L${f(12,55)}
   Q${f(-2,60)} ${f(-13,55)} L${f(-13,46)}
   Q${f(-20-ripple*.25,43)} ${f(-19,34)}
   Q${f(-21-ripple,19)} ${f(-19,9)}
   C${f(-19.6,-11)} -19 91 -21 76
   Q-25 69 -22 58 L-24 51 Q-22 48 -22 42
   C-23 28 -26 12 -20 -2Z`
   shape(d,side?'#d5974c':'#dfa961',1.71,.97,ink)
   clip(d,()=>{
     wash('M-20 -9 Q-9 -13 3 -13 Q18 -10 21 15 L20 38 Q9 36 10 27 L5 34 L0 19 Q2 3 -9 2Z',light,.59,1.84)
     wash('M-22 -1 Q-9 -6 -5 7 Q-14 11 -10 25 L-1 44 L-12 38 Q-3 52 -17 58 Q5 73 -6 85 L34 97 L-31 95Z',shade,.46,1.39)
     wash('M17 47 Q13 35 4 23 Q7 35 14 51 L9 46 L20 69 L36 42 L15 59Z','#9b5424',.49,1.05)
     patch(-14,62,10,19,.44,'#81431c')
     patch(4,8,13,19,.43,light)
     hatch(-13,55,10,23,-.85,2.4,.37,.9,'#754324')
     hatch(15,45,7,11,-1.12,2.4,.33,.89,ink)
     pose(0,72,-b,()=>{
       wash('M-18 -12 Q-13 19 -7 28 L-9 13 Q-8 25 -4 39 Q3 48 13 44 L12 57 L-22 57Z',shade,.48,1.5)
       wash('M13 7 Q12 15 6 23 L15 20 Q7 24 5 39 Q12 42 17 36 L18 12Z',light,.78,1.6)
       patch(-11,24,9,15,.36,shade)
       hatch(-8,20,11,18,-.9,2.4,.4,.98,'#86431f')
       wash('M-13 46 Q-4 40 14 46 L14 56 L-14 57Z','#f1bf73',.68,.9)
       s('M-15 46 Q-8 40 12.6 46 M-14 44 Q-9 39 1 41 M-17 34 Q-13 38 -8 38 M12 18 Q10 24 13 31',1.07,.85,ink)
       for(let i=-11;i<=12;i+=3)line(i,45,i+1,55,1.03,.43,shade,.2)
       line(12,28,10,37,1.34,.96,'#fff0cc')
     })
     if(side)p.fill(d,'#8b481e',.13)
   })
   s('M18 23 Q25 32 15 43 L10 33 Q14 42 17 52 M19 47 Q21 54 30 53 M-22 58 Q-18 65 -17 75 M-20 5 Q-16 -5 -4 -5',1.09,.76,ink)
   line(-13,1,-18,22,1.6,.64,'#fff0bc',2)
 })
}
module.exports=sleeve
