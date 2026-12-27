// Planar subset of Anime Pilot's spring model. See LICENSE-anime-pilot.txt.
// Public coordinates in px, velocities in px/s. Integrate in metres at up to 8 ms.
const {sin,cos,hypot,atan2,ceil,min,max}=Math
function trail(lengths,settings={}){
 const {stiff=38,loose=18,damping=.72,weight=.09,air=.014,inertia=.12,limit=.32}=settings
 const links=lengths.map((length,i)=>{
   if(!(length>0)) throw Error('Expected positive strand lengths')
   const tip=lengths.length===1?1:i/(lengths.length-1)
   return {length:length/1000,w:stiff+(loose-stiff)*tip,free:.35+.65*tip,vx:0,vy:0}
 })
 let previousX=0,previousY=0
 return (x,y,angle,vx,vy,t,dt)=>{
   if(!(dt>0 && dt<=.1))throw Error('Supply a positive substep up to 0.1 s')
   const count=ceil(dt/.0085),h=dt/count,points=[[x,y]]
   let a=angle,bx=x/1000,by=y/1000
   vx/=1000;vy/=1000
   for(const link of links){
     const {length:r,w,free}=link
     const gx=bx-r*cos(a),gy=by-r*sin(a)
     link.x??=gx;link.y??=gy
     link.vx-=(vx-previousX)*inertia*free
     link.vy-=(vy-previousY)*inertia*free*.35
     const p=t*1.15+gx*3.1-gy*1.7
     const ax=free*(air*(sin(p)*.46+sin(p*2.3+1)*.2+.16-vx)-sin(angle)*weight)
     const ay=free*(air*(sin(p*1.4)*.08-vy*.3)+(cos(angle)-1)*weight)
     for(let j=0;j<count;j++){
       link.vx+=h*((gx-link.x)*w*w-2*damping*w*link.vx+ax)
       link.vy+=h*((gy-link.y)*w*w-2*damping*w*link.vy+ay)
       const dx=bx-link.x-h*link.vx,dy=by-link.y-h*link.vy
       const error=atan2(dy,dx)-a
       const turn=a+max(-limit,min(limit,atan2(sin(error),cos(error))))
       const nx=bx-r*cos(turn),ny=by-r*sin(turn)
       link.vx=(nx-link.x)/h;link.vy=(ny-link.y)/h
       link.x=nx;link.y=ny
     }
     a=atan2(by-link.y,bx-link.x)
     bx=link.x;by=link.y
     points.push([1000*bx,1000*by])
   }
   previousX=vx;previousY=vy
   return points
 }
}
module.exports={trail}
