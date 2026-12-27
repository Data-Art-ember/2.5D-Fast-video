// Blade width, tip direction and shading are independent of the root position.
const {hypot,cos,sin,PI}=Math
const lead='#3f3226'
function blade(p,x,y,tx,ty,width,ink,controlX,controlY){
 const {r,fill,ink:s,line}=p
 const dx=tx-x,dy=ty-y,l=hypot(dx,dy),side=p.slope??(dx>0?1:-1)
 const cx=controlX??x+dx*r(.1,.39),cy=controlY??ty+r(-.45,.25)*Math.abs(dx)
 const point=(t,w)=>[(1-t)**2*x+2*t*(1-t)*cx+t*t*tx+w*side,(1-t)**2*y+2*t*(1-t)*cy+t*t*ty+w*.36]
 const d=`M${x} ${y} Q${cx} ${cy} ${tx} ${ty}`
 const f=d+` Q${cx+width*2.5*side} ${cy+width} ${x+width*.29*side} ${y}Z`
 const v=r()
 if(width>1.4){
   fill(f,v>.78?'#ac9984':v>.14?'#f6e8cf':'#897358',r(.75,1.11))
   s(`M${tx} ${ty} Q${cx+width*2.5*side} ${cy+width} ${x+width*.29*side} ${y}`,r(.63,1.24),ink*r(.55,.92),lead)
   if(width>2.6){
    const [a,b]=point(.02,.3)
    s(`M${a} ${b} Q${cx+width*.56*side} ${cy+width*.3} ${tx} ${ty}`,.92,r(.47,.96),v>.56?'#efe1cd':'#7d6c55')
   }
 }
 s(d,Math.min(1.71,.83+width*.14),ink,lead)
 if(l>38){
   const t=r(.19,.55)
   const [e,g]=point(t,0)
   const [a,b]=point(t*.4,r(-1.6,1.6))
   line(x+r(-2,2),y,e,g,r(.77,1.43),r(.31,.61))
   if(width>2.2)s(`M${a} ${b} Q${cx+r(-3,3)} ${cy} ${tx+r(-3,3)} ${ty+r(-3,3)}`,.63,r(.33,.66))
 }
}
function sprig(p,x,y,tx,ty,n){
 const {ink:s,r,shape}=p
 const cx=x+(tx-x)*.21,cy=ty+13
 s(`M${x} ${y} Q${cx} ${cy} ${tx} ${ty}`,1.34,.96)
 for(let i=0;i<n;i++){
   const t=1-i/n*.71,u=1-t,sg=i%2?1:-1
   const xx=x*u*u+2*u*t*cx+t*t*tx,yy=y*u*u+2*u*t*cy+t*t*ty
   const X=xx+r(2,5)+sg*r(2,7),Y=yy-r(2,8)
   shape(`M${xx} ${yy} Q${xx+sg*4} ${Y} ${X} ${Y} Q${X+sg*1.3} ${yy} ${xx} ${yy}Z`,i%3?'#bcae98':'#eddec4',.8,.82)
 }
}
function plume(p,x,y,tx,ty,size){
 const {ink:s,r,line}=p
 const sign=p.slope??(tx>x?1:-1)
  const cx=x+(tx-x)*.19,cy=ty+26
 const at=t=>[x*(1-t)**2+2*(1-t)*t*cx+tx*t*t,y*(1-t)**2+2*(1-t)*t*cy+ty*t*t]
 s(`M${x} ${y} Q${cx} ${cy} ${tx} ${ty}`,1.52,.92,lead)
 s(`M${x-r(1,3)} ${y} Q${cx-1} ${cy} ${tx-1} ${ty+1}`,.84,.79,lead)
 const start=1-.38*size
 for(let i=0;i<=14;i++){
   const t=start+(1-start)*i/14
   let [a,b]=at(t),[h,v]=at(t+.13*size)
   for(let j=0;j<2;j++){
     const dir=(j===0?1:-1)*sign
     const u=h+dir*r(1,9)+2.2*sign,z=v+r(1,7)*dir*sign
     const m=a+(u-a)*.48+dir*r(-2,1),n=b+(z-b)*.56-r(1,5)
     s(`M${a} ${b} Q${m} ${n} ${u} ${z}`,r(.52,1.04),r(.24,.69),lead)
     line(m,n,u+dir*r(-3,4),z+r(-1,3),.81,.39)
   }
 }
}
function tuft(p,x,y,width,h,n,k=.8){
 const {r,patch,hatch,line}=p
 patch(x,y-h*.089,width*.92,h*.28,.15*k,'#493a2f')
 hatch(x,y-h*.11,width*.8,h*.22,r(-1.29,-.48),r(1.89,2.88),.37*k,.98)
 for(let i=0;i<n;i++){
   const a=r(-1,1),u=x+a*width*.54
   const X=u+width*a*r(.39,1.27),Y=y-h*r(.43,1.23)*(1-.57*a*a)
   const sx=r(.24,.78)
   if(i%4)blade(p,u,y+r(-3,4),X,Y,r(.71,2.16),r(.44,.91)*k,u+(X-u)*sx,Y-Math.abs(X-u)*r(.06,.48))
   else line(u,y,X,Y,r(.66,1.35),r(.34,.79)*k)
 }
}
module.exports={blade,tuft,plume,sprig}
