// Geometry is local to the lips. The tail wave travels from the peduncle to two free tips.
const {brush,cache,glow,cream}=require('./atelier.cjs')
const {sin,cos,PI}=Math
const pigments=[
 ['#d94025','#ff9b47','#9c2e20','#672d24','#fff2ca'],
 ['#f8cd77','#fff8d7','#ce7849','#ffc583','#ffffe0'],
 ['#f5ead3','#e7e6d3','#779caa','#ebdeba','#fffae3']]
function body(c,p,k,small=false,turning=false){
 const [base,sun,dark,edge,white]=pigments[k]
 const d='M0 0 Q-1 -4 -8 -10 C-19 -21 -42 -25 -61 -14 Q-73 -7 -83 -6 L-84 4 Q-71 6 -63 11 C-43 25 -14 22 -4 6 Q0 5 -2 2 Z'
 p.shape(d,base,1.09,.97,edge)
 p.clip(d,()=>{
   p.wash('M-80 5 Q-35 13 -14 -2 L0 -1 Q-14 30 -50 24 L-72 13Z',sun,.92,1)
   p.wash('M-75 10 Q-31 25 -6 2 Q-11 16 -39 22 L-59 15Z',white,.89,.7)
   p.wash('M-77 -6 Q-35 -10 -27 -18 L-46 -23 L-71 -17Z',dark,.85,.8)
   p.patch(-28,-11,16,9,.48,sun)
   p.hatch(-58,-12,23,8,-.69,1.3,.63,.81,dark)
   p.hatch(-16,9,12,7,-.71,1.45,.35,.67,dark)
   for(let i=0;i<9;i+=small?2:1)for(let j=-3;j<4;j+=small?2:1){
      const x=-31-i*5.6,y=5*j+(i%2)*2.5
      p.pose(x,y,-.12,()=>{
        p.ink('M0 -3 Q-5.6 -2 -2 2.5',.58,.42,dark)
        p.ink('M-3 -.8 Q-4 2 0 2.6',.6,p.r(.11,.82),white)
      })
   }
   for(let i=0;i<(small?8:48);i++)p.spot(p.r(-76,-14),p.r(-18,16),p.r(.18,.97),p.r(.27,.75),white,p.r(.14,.77))
 })
 p.ink('M-23 -15 Q-36 -4 -24 10 Q-19 13 -16 11 M-27 -12 Q-32 -6 -28 1 M-8 3 Q-6 1 -1 2',.92,.84,edge)
 p.ink('M-23 -15 Q-31 -6 -26 3 M-11 -11 L-8 -9',.84,.87,white)
 if(!turning){
 p.spot(-13,-4.4,5.7,5.6,white,1)
 p.spot(-12.3,-4.5,4.12,4.3,'#372323',1)
 p.spot(-11.2,-6.2,1.47,1.32,'#fffff4',1)
 p.spot(-14.5,-3,.57,.49,white,.82)
 }
 p.patch(-18,3,3.7,2.1,.57,dark)
 p.line(-4,-1,-1,-.3,.87,.96,white)
}
const {rig}=require('./swim.cjs')
function fish(c,t,x,y,z,angle=0,face=1,k=0,shine=0,phase=t*8.9,force=1,bend=0,turning=false){
 if(z<.004)return
 if(shine)glow(c,x-40*z*face*cos(angle),y-40*z*face*sin(angle),123*z,'255,176,77',shine*.52)
 rig(c,t,x,y,z,angle,face,k,pigments[k],(a,b,n)=>body(a,b,n,k>0,turning),phase,force,bend)
}
module.exports={fish}
// During yaw the body foreshortens behind a single round head. Lips stay on the swim path.
function turn(c,t,x,y,z,yaw,a){
 const p=brush(c,7819)
 const v=Math.cos(yaw*PI),s=Math.sin(yaw*PI)
 if(yaw<=0||yaw>=1){fish(c,t,x,y,z,a,yaw<=0?-1:1);return}
 p.pose(x,y,a,()=>{
    const width=Math.abs(v),side=v>0?-1:1
    if(width>.006)p.pose(0,0,0,()=>fish(c,t,0,0,1,0,side,0,0,t*8.9,1,0,true),width,1)
    const opacity=1-Math.min(1,Math.max(0,(width-.42)/.49))
    p.tint(opacity,()=>{
    p.pose(17*v,0,0,()=>{
        p.spot(0,0,18,16.7,'#db4025',1)
        p.patch(0,7,16,10,.87,'#fcac61')
        for(const d of [-1,1]){
          const w=cueEye(d*v)
          p.tint(w,()=>{
           p.pose(d*14*s,3,d*.44*sin(t*11),()=>{
            p.shape('M0 0 Q11 -4 18 12 Q7 14 0 4Z','#e87538',.88,.91,'#9c2e20')
            p.line(2,1,15,11,.88,.89,'#ffd789',-1.48)
           },d*s,1)
           const X=d*(5+6*s)

          })
        }
        p.oval(-15*v,2,2.8,1.3+sin(t*12)*.83,'#792717','#f7ab55',.78)
    })
    })
    for(const d of [-1,1]){
      const scale=cueEye(d*v)
      if(scale<=.001)continue
      const X=17*v+d*(4+7*s)
      p.pose(X,-4.4,0,()=>{
        p.spot(0,0,5.7,5.6,'#fff5cf',1)
        p.spot(-.7*v,0,4.12,4.3,'#372323',1)
        p.spot(-1.8*v,-1.8,1.47,1.32,'#ffffed',1)
      },scale,1)
    }
 },z)
}
function cueEye(x){return Math.min(1,Math.max(0,1.09-2.96*x))}
module.exports.turn=turn
