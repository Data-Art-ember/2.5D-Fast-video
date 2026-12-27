// Continuous centreline, damped head, momentum along a flexible tail.
const {sin,cos,PI,hypot,atan2}=Math
const {brush,glow,cue}=require('./atelier.cjs')
function rig(c,t,x,y,z,a,f,k,palette,body,phase,force=1,bend=0){
 const [red,amber,rust,edge,ivory]=palette
 const p=brush(c,762)
 const beat=phase+.32*sin(phase*.49)
 const kick=force*(.77+.23*sin(.39*phase))
 const mid=s=>kick*15.4*Math.pow(Math.max(0,s)/129,2)*sin(beat-s*.049)+bend*(s/117)**2
 const aft=s=>mid(s)+kick*.042*Math.max(0,s-66)**1.41*sin(beat-4.71)
 const squeeze=s=>1-.085*kick*(1+cos(beat-3.74))*cue(s,36,132)
 const point=(s,h)=>[-s*squeeze(s)+h*(aft(s+.5)-aft(s-.5))*.55,h+aft(s)]
 const xy=(s,h)=>point(s,h).join(' ')
 const speed=phase*.47
 const skin=brush(c,854,(x,y)=>point(-x,y))
 function veil(side){
   const fin=(s,u)=>{
     const span=side*(22+4.2*cos(beat-4.2+side))*(1+.1*sin(speed+side))
     const w=Math.pow(s,.88)
     const v=side*1.9+span*(w*.71+w*w*.29)
     return point(75+(64-26*u+4*sin(PI*u)+side*4)*s,v+side*(5-22*u)*(.17+.83*s)+side*5*sin(s*PI)*cos(PI*u))
   }
   function ray(u){
     let path=''
     for(let i=0;i<=9;i++)path+=(i?'L':'M')+fin(i/9,u).join(' ')
     return path
   }
   let path=ray(0)
   for(let i=1;i<=7;i++)path+='L'+fin(1,i/7).join(' ')
   for(let i=8;i>=0;i--)path+='L'+fin(i/9,1).join(' ')
   p.fill(path+'Z',red,.72)
   p.ink(path,.78,.83,edge)
   for(let i=1;i<11;i++)p.ink(ray(i/11),i%2?.65:.92,.72,i%3?amber:rust)
   p.ink(ray(.07),.92,.9,ivory)
 }
 p.pose(x,y,a,()=>{
   veil(1);veil(-1)
   const wing='M-24 -13 Q-39 -36 -51 -32 Q-54 -22 -71 -10 L-65 -5Z'
   skin.fill(wing,red,.91);skin.ink(wing,1,.86,edge)
   for(let i=0;i<10;i++)skin.line(-34-i*3,-12,-44-i*1.61,-28+i*.91,.82,.67,i%2?amber:ivory)
   skin.fill('M-48 10Q-53 26 -71 30L-63 7Z',amber,.86)
   skin.ink('M-48 10Q-53 26 -71 30L-63 7',.7,.69,rust)
   body(c,skin,k)
   p.pose(-26,3+mid(26),-.09+.47*sin(beat-.9),()=>{
     p.fill('M0 0Q-15 -3 -29 13Q-16 20 0 4Z',amber,.84)
     p.ink('M0 0Q-15 -3 -29 13Q-16 20 0 4Z',.77,.94,edge)
     for(let i=0;i<7;i++)p.line(-3,2,-26+i*1.52,12+i*.46,.68,.85,i%2?ivory:red,3-i*.7)
   },1,.77+.22*cos(beat))
 },z*f,z)
}
function follow(c,t,path,k,id,fish,shine,alpha=1){
 const [x,y,z]=path(t)
 if(x< -260||x>1624||y< -275||y>945||alpha<.002)return
 const pos=u=>path(u),dir=u=>{
   const b=pos(u-.043),d=pos(u+.043)
   return atan2(d[1]-b[1],d[0]-b[0])
 }
 const b=pos(t-.072),d=pos(t+.072)
 const speed=hypot(d[0]-b[0],d[1]-b[1])/.144
 const a=dir(t),da=dir(t)-dir(t-.24),bend=24*sin(da)
 const phase=(7.1+1.62*sin(id*23.9))*t+1.1*sin(1.93*t+id)+id*1.89
 c.save();c.globalAlpha*=alpha
 fish(c,t,x,y,z,a,1,k,shine,phase,Math.min(1.21,.36+speed/440),bend)
 c.restore()
}
module.exports={rig,follow}
