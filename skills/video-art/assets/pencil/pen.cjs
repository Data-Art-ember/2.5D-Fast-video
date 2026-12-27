// Reproducible pencil linework. Coordinates are in scene units.
const {Path2D,createCanvas} = require('@napi-rs/canvas')
function pen(ctx,seed=13){
 let s=seed>>>0
 const r=(min=0,max=1)=>min+(max-min)*((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296)
 ctx.lineJoin='round';ctx.lineCap='round'
 function paint(p,f,c,w=1){
    if(f){ctx.fillStyle=f;ctx.fill(p)}
    if(!c||w<=0)return
    ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke(p)
    if(w<.62)return
    ctx.save();ctx.globalAlpha*=.25;ctx.translate(r(-.85,.85),r(-.68,.68));ctx.lineWidth=w*.54;ctx.stroke(p);ctx.restore()
 }
 const path=(d,f,c,w)=>paint(typeof d==='string'?new Path2D(d):d,f,c,w)
 function line(a,b,x,y,c,w=1){
   if(w<=0)return
   ctx.strokeStyle=c;ctx.lineWidth=w
   ctx.beginPath();ctx.moveTo(a,b)
   const amp=Math.min(1,Math.hypot(x-a,y-b)/120)
   ctx.quadraticCurveTo((a+x)*.5+amp*r(-.8,.8),(b+y)*.5+amp*r(-.7,.7),x,y);ctx.stroke()
 }
 function oval(x,y,a,b,f,c,w){let d=new Path2D();d.ellipse(x,y,Math.abs(a),Math.abs(b),0,0,2*Math.PI);paint(d,f,c,w)}
 function poly(points,f,c,w){let d=new Path2D();points.forEach(([x,y],i)=>i?d.lineTo(x,y):d.moveTo(x,y));d.closePath();paint(d,f,c,w)}
 function clip(d,fn){ctx.save();ctx.clip(typeof d==='string'?new Path2D(d):d);fn();ctx.restore()}
 function pose(x,y,angle,fn,sx=1,sy=sx){ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.scale(sx,sy);fn();ctx.restore()}
 return {ctx,r,line,oval,path,poly,pose,clip}
}
function layer(w,h,scale,draw){
 const canvas=createCanvas(Math.round(w*scale),Math.round(h*scale)),ctx=canvas.getContext('2d')
 ctx.scale(scale,scale);draw(pen(ctx)); return canvas
}
module.exports={pen,layer}
