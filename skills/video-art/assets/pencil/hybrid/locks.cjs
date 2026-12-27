// Individual locks rooted underneath the original bob. Tips lag behind the neck.
const {sin,cos}=Math
module.exports=function locks(ctx,q){
 const t=q.time,h=q.air,k=q.k,angle=q.lean+q.nod+.056
 const rootX=33*cos(q.lean)+164*sin(q.lean),rootY=q.y+33*sin(q.lean)-164*cos(q.lean)
 const inks=['#39332f','#423c37','#393330','#423a35','#322d2a','#352f2c']
 ctx.save()
 ctx.translate(rootX,rootY)
 ctx.rotate(angle)
 const s=sin(t*4.29)+.45*sin(t*6.73)
 const drag=4*s+q.lag[2]*.19
 // In walking poses these overlap inside the shaded hair.
 const keys=[[-12,-66,-20,-29,-77,-62,4],[-12,-60,-32,-15,-86,-40,12],
   [-18,-53,-31,-8,-98,-37,12],[-17,-45,-31,-9,-76,-12,10],[-14,-38,-20,-7,-86,-27,11],[-11,-31,-14,-5,-63,-9,5]]
 for(const [i,[x,y,ix,iy,ex,ey,w]] of keys.entries()){
   const tipX=ix+(ex-ix)*h-3*sin(t*6+i)*h-s
   const tipY=iy+(ey-iy)*h+drag*.29+h*(4*sin(9.3*t-1.35*i)+3.6*sin(5*t-1.15*i)+q.lag[3]*.18)
   const cx=x+(tipX-x)*.37,cy=y+(tipY-y)*.46+3*sin(6*t+i)+h*8
   const ux=x+(tipX-x)*.79,uy=y+(tipY-y)*.73+h*([20,-11,20,-12,22,-3][i]+5*sin(9*t+i))+3.8*s
   ctx.beginPath()
   ctx.moveTo(x+3,y-w)
   ctx.bezierCurveTo(cx,cy-w*1.31,ux+4*h,uy-w*.41,tipX,tipY)
   ctx.bezierCurveTo(ux+1,uy+w*.76,cx,cy+w*1.38,x+2,y+w)
   ctx.fillStyle=inks[i];ctx.fill()
   ctx.lineWidth=1.06;ctx.strokeStyle='#2d2725';ctx.stroke()
   for(let j=0;j<4;j++){
     ctx.beginPath()
     ctx.moveTo(x,y-w*.33+j)
     ctx.bezierCurveTo(cx,cy-w*.92+j*2,ux,uy-w*.47+j*2,tipX+2+j*3,tipY-2+j)
     ctx.lineWidth=.63+j*.06;ctx.strokeStyle=j%2?'#231e1c9f':'#a7988b6e';ctx.stroke()
   }
   if(i%2===0){
     ctx.beginPath();ctx.moveTo(x,y-w)
     ctx.bezierCurveTo(cx-7,cy-w*1.8-5*h,ux-2,uy-w*1.3,tipX-4-h*5,tipY+sin(t*5+i)*6)
     ctx.strokeStyle='#2c2726c9';ctx.lineWidth=.89;ctx.stroke()
   }
 }
 ctx.restore()
}
