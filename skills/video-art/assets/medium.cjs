// Baseline marks for each reference. Use the reference plate for composition and value design.
const {brush}=require('./engine/Chay/brush.cjs')
function medium(c,record,seed=627){
 const id=Number(record.style[0]),{paper,ink,light,accent,radius:r}=record.recipe
 const p=brush(c,seed)
 function stock(w,h){
   c.fillStyle=paper;c.fillRect(0,0,w,h)
   if(id===5)for(let y=41;y<h;y+=37)p.line(0,y,w,y,1.08,.29,'#6393ae')
   if(id===6||id===7||id===3)for(let j=0;j<w*h/3300;j++){
     p.hatch(p.r(0,w),p.r(0,h),p.r(15,51),p.r(9,33),-.69,p.r(2.3,5.8),.086,1.31,id===6?light:ink)
   }
 }
 function edge(d,weight=1,focus=false){
   const col=focus?accent:ink,n=r*weight
   if(id===3||id===6||id===7){
     p.ink(d,n*2.48,.14,col)
     p.pose(.7,-.53,0,()=>p.ink(d,n*1.13,.44,col))
   }
   if(id===4)p.pose(1,.76,0,()=>p.ink(d,n*1.65,.29,'#bb7060'))
   p.ink(d,n*1.47,.93,col)
 }
 function value(d,col,k=.45){
   if(id===5||id===8)return
   const medium=id===3||id===7?ink:col
   p.wash(d,medium,k,id===2?4.37:id===4?2.22:1.05)
   if(id===4)p.wash(d,accent,.09,2.63)
 }
 function shade(x,y,w,h,theta=-.75){
   const spacing=[0,2.6,3.8,1.9,2.1,1.7,3,2.32,2.8][id]
   p.hatch(x,y,w,h,theta,spacing,.58,r,ink)
   if([3,5,7].includes(id))p.hatch(x,y,w*.91,h*.82,theta+1.13,spacing,.31,r*.87,ink)
   if(id===4)p.hatch(x,y,w,h,theta+.26,2,.47,r,accent)
   if(id===6||id===7)p.hatch(x+w*.21,y-h*.48,w*.65,h*.4,theta,2.45,.57,r*.83,light)
 }
 function guide(x,y,X,Y){
   if(id!==8)return
   const a=(X-x)*.21,b=(Y-y)*.21
   p.line(x-a,y-b,X+a,Y+b,.81,.82,light)
   p.line(x-4,y-4,x+4,y+4,.74,.93,light)
 }
 return {p,stock,edge,value,shade,guide,paper,ink,accent,light}
}
module.exports={medium}
