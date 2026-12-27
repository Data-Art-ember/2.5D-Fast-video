// Hand pressure along a contour. Canvas paths supply geometry; the lead deposits
// a ribbon of varying width, a softer edge and an occasional second pass.
const {Path2D}=require('@napi-rs/canvas')
const {sin,cos,PI,hypot,min,max,ceil,sqrt}=Math
const lead='#3d3029'
function flatten(path){
 const data=path.toSVGString().match(/[A-Z]|-?(?:\d*\.?\d+)(?:e[+-]?\d+)?/g)
 const runs=[]
 let u,v,list
 for(let k=0;k<data.length;){
  const command=data[k++]
  if(command==='Z')continue
  if(command==='M'){u=+data[k++];v=+data[k++];list=[[u,v]];runs.push(list);continue}
  let a=+data[k++],b=+data[k++],c=a,d=b,x=a,y=b
  if(command==='C'||command==='Q'){
    x=+data[k++];y=+data[k++];c=x;d=y
    if(command==='C'){x=+data[k++];y=+data[k++]}
    else {c=(x+2*a)/3;d=(y+2*b)/3;a=(u+2*a)/3;b=(v+2*b)/3}
  }else if(command==='L'){
    c=(u+2*x)/3;d=(v+2*y)/3;a=(2*u+x)/3;b=(2*v+y)/3
  }else throw Error('Unsupported path command '+command)
  const n=max(2,ceil((hypot(u-a,v-b)+hypot(c-a,d-b)+hypot(x-c,y-d))/1.65))
  for(let j=1;j<=n;j++){
    const t=j/n,s=1-t
    list.push([u*s**3+3*a*s*s*t+3*c*s*t*t+x*t**3,v*s**3+3*b*s*s*t+3*d*s*t*t+y*t**3])
  }
  u=x;v=y
 }
 return runs
}
function materials(p){
 const {r,ctx:c,clip,pose}=p
 const asPath=d=>typeof d==='string'?new Path2D(d):d
 function tint(k,action){
   const original=c.globalAlpha
   c.globalAlpha=min(1,original*k);action();c.globalAlpha=original
 }
 function fill(d,col,k=1){
   tint(k,()=>p.path(d,col))
 }
 function ink(d,w=1,k=.8,col=lead){
  if(k<=0)return
  const q=asPath(d)
  tint(k*.29,()=>{c.lineWidth=w*1.5;c.strokeStyle=col;c.stroke(q)})
  const loops=flatten(q)
  for(const points of loops){
    let phase=r(0,6),phase2=r(0,6),dx=0,dy=0
    const out=new Path2D(),back=[],n=points.length
    if(n<2)continue
    for(let i=0;i<n;i++){
      const prev=points[max(0,i-1)],next=points[min(n-1,i+1)]
      let u=next[0]-prev[0],v=next[1]-prev[1]
      const length=hypot(u,v)||1
      u/=length;v/=length
      const taper=min(1,.27+i*.32,.22+(n-1-i)*.34)
      const pressure=(1+.23*sin(i*.25+phase)+.11*sin(i*.081+phase2)+r(-.22,.22))*taper
      dx=dx*.58+r(-.29,.29);dy=dy*.58+r(-.29,.29)
      const x=points[i][0]+dx,y=points[i][1]+dy,a=w*pressure*.44
      if(!i)out.moveTo(x-v*a,y+u*a)
      else out.lineTo(x-v*a,y+u*a)
      back.push([x+v*a,y-u*a])
    }
    for(let i=n-1;i>=0;i--)out.lineTo(...back[i])
    out.closePath()
    fill(out,col,k)
  }
  if(w>.65){
    pose(r(-.9,.9),r(-.66,.66),0,()=>tint(k*.36,()=>{
      c.lineWidth=w*.46;c.strokeStyle=col;c.stroke(q)
    }))
  }
 }
 // Light bowed strokes for hatching, with a broken tail.
 function line(x,y,X,Y,w=.8,k=.55,col=lead,arc=0){
  const length=hypot(X-x,Y-y)||1,dx=(X-x)/length,dy=(Y-y)/length
  const a=(x+X)/2+r(-.45,.45)-dy*arc,b=(y+Y)/2+r(-.45,.45)+dx*arc
  const q=new Path2D()
  q.moveTo(x,y);q.quadraticCurveTo(a-dy*w,b+dx*w,X,Y)
  q.quadraticCurveTo(a+dy*w*.77,b-dx*w*.77,x,y)
  fill(q,col,k)
  if(w>.52)tint(k*.33,()=>p.line(x,y,X,Y,col,w*.57))
 }
 function wash(d,col,k=.3,bleed=1){
   const q=asPath(d)
   fill(q,col,k*.53)
   for(let i=0;i<5;i++){
    pose(r(-bleed,bleed),r(-bleed,bleed),0,()=>fill(q,col,k*.115))
   }
 }
 function spot(x,y,a,b,color,k){
   tint(k,()=>p.oval(x,y,a,b,color))
 }
 // An irregular oval patch of parallel strokes.
 function hatch(x,y,rx,ry,angle=-.7,spacing=3,k=.4,w=.93,col=lead){
  const u=cos(angle),v=sin(angle)
  const half=hypot(rx*v,ry*u),along=rx*ry/half
  for(let j=-half+.5;j<half;j+=spacing*r(.79,1.18)){
    const h=along*sqrt(max(0,1-(j/half)**2)),center=j*u*v*(ry*ry-rx*rx)/(half*half)
    const a=center-h*r(.64,1.21),b=center+h*r(.69,1.13)
    line(x+u*a-v*j+r(-1.19,1.19),y+v*a+u*j,x+u*b-v*j,y+v*b+u*j,w*r(.78,1.65),k*r(.39,1.21),col,r(-2.77,2.77))
  }
 }
 function patch(x,y,rx,ry,k,col=lead,angle=0){
  pose(x,y,angle,()=>{
    for(let j=0;j<9;j++)spot(r(-.43,.43)*rx,r(-.39,.39)*ry,rx*r(.45,.91),ry*r(.48,.92),col,k*.18)
  })
 }
 function shape(d,color,w=1.3,k=.92,col=lead){
   const path=asPath(d)
   if(color)fill(path,color)
   ink(path,w,k,col)
 }
 return {...p,fill,ink,line,wash,spot,hatch,patch,shape,tint,pose,clip,lead}
}
module.exports={materials}
