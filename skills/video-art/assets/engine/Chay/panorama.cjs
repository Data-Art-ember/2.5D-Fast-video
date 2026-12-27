// Draw each continuous panorama once, at the depth of the subject.
// Small moving ripples occupy a different plane from the banks and bridge.
const {createCanvas}=require('@napi-rs/canvas')
const {tool,W}=require('./clock.cjs')
const river=require('../src/river.cjs')
const sky=require('../src/sky.cjs')
const earth=require('../src/earth.cjs')
const {sin,cos}=Math
const lead='#514132',soil='#876945'
function band(width,y,h,seed,draw,scale=2){
 const canvas=createCanvas(width*scale,h*scale),ctx=canvas.getContext('2d')
 ctx.scale(scale,scale);ctx.translate(0,-y)
 draw(tool(ctx,seed),width)
 return (dest,x,dy=0)=>{
   dest.drawImage(canvas,x*scale,0,W*scale,h*scale,0,y+dy,W,h)
 }
}
function skyline(p,width){
 const {r,ink,line,patch,hatch,wash}=p
 p.tint(.77,()=>{
    river(p)
    // Continue around a quiet bend with a low wooded point, some small gables and a water tower.
    ink('M1281 438 Q1428 443 1535 434 Q1627 429 1691 434 L1753 433 Q1903 442 1985 435 L2380 430 M1258 466 Q1442 476 1572 461 L1760 451 Q1830 446 1881 456 L2100 461 L2300 456',1,.74)
    wash('M1292 445 Q1422 443 1585 436 L1709 433 L1912 438 L2200 432 L2350 452 L2120 461 L2024 462 L1811 451 L1632 459 L1432 471 L1290 465Z','#967959',.19,3)
    for(let x=1283;x<width;){
      const w=r(17,51),y=435+3*sin(x*.035),h=r(18,48)*(1-.55*Math.exp(-(((x-1500)/180)**2)))
      river.house(p,x,y-h,w,h,+(r()<.5));x+=w*r(.68,1.17)
    }
    for(let x=1278;x<width;){
      const w=r(22,90),h=r(16,38)+(x>1370&&x<1495?16:0)
      river.thicket(p,x,440+3*cos(.047*x),w,h)
      x+=w*r(.56,.97)
    }
    for(let j=0;j<6;j++)line(1271+r(0,48),443+j*4,1767+r(-105,65),439+j*3,1.06,.54,lead,6)
    for(let x=1320;x<width;x+=r(25,83)){
      const y=451+6*cos((x-1390)/109)
      hatch(x,y,51,7,-.54,3,.49,1.03)
      patch(x,y+9,67,3,.16,lead)
      for(let i=0;i<13;i++)line(x+r(-38,13),y+r(3,18),x+r(23,95),y+r(6,15),.95,.39,lead,r(-2,2))
    }
 })
}
function water(p,width){
 const {r,patch,line,hatch}=p
 for(let i=0;i<1350;i++){
   const x=r(-10,width),y=r(466,589)
   line(x,y,x+r(5,103),y+r(-1.9,2.1),r(.67,1.74),r(.086,.245),lead,r(-1,1))
 }
 for(let x=31;x<width;x+=r(65,158)){
   const y=r(480,562)
   patch(x,y,r(32,101),3,.077,lead)
   for(let i=0;i<19;i++){
     const a=x+r(-67,35),v=y+r(-6,5)
     line(a,v,a+r(8,85),v+r(-.77,1.25),r(.73,1.55),r(.09,.32),lead,.88)
   }
 }
}
function weather(p){
 p.tint(.78,()=>sky(p))
 p.ink('M1308 317 Q1322 309 1330 316 Q1328 304 1347 300 Q1357 263 1382 275 Q1378 246 1413 238 Q1420 213 1453 218 M1323 349 Q1372 342 1397 348 M1427 237 Q1414 226 1441 224',.91,.55)
 p.hatch(1401,289,40,30,-.65,4.3,.28,1.2)
 p.patch(1403,296,54,31,.18,lead)
}
function path(p,width){
 const {r,line,patch,hatch,ink,wash}=p
 earth(p)
 for(let x=1276;x<width;x+=r(23,79)){
   const y=r(608,735),a=r(36,187),b=r(3,20)
   patch(x,y,a,b,r(.07,.18),soil,r(-.11,.028))
   if(r()<.48)wash(`M${x} ${y}l${.5*a} ${-b*.57}l${r(3,40)} 3l${a*.4} -5l${a*.3} 6l${-a*.59} 2 l${-.32*a} 4Z`,soil,r(.055,.15),2.81)
 }
 for(let x=6;x<width;x+=r(83,293)){
   const y=r(618,729),l=r(41,134)
   hatch(x,y,l,.87+r(1,6),-.22,r(2.1,3.8),r(.21,.42),1.08)
   for(let i=0;i<r(6,17);i++){
     const a=x+r(-l*.74,l*.41),v=y+r(-6,7)
     line(a,v,a+r(24,l),v+r(-4,2),r(.61,1.3),r(.19,.49),lead,r(-3,2))
   }
 }
 for(let j=0;j<1230;j++){
   const x=r(0,width),y=r(604,753),size=r(2.3,10.7)*(r()<.1?2:1)
   if(j%6)line(x,y,x+size,y+r(-2,1),r(.9,2.1),r(.3,.62),lead,r(-1,1))
   else p.pose(x,y,r(-.14,.06),()=>{
     const h=size*r(.15,.37)
     ink(`M0 0l${size*.32} ${-h}l${size*.41} ${.23*h}L${size} 0L1 .3`,.94,.63)
     patch(2,.7,size,2,.21,soil)
     hatch(size*.36,-h*.27,size*.38,h*.6,-.86,1.67,.52,.86,lead)
   })
 }
}
function panorama(){
 const clouds=band(1680,0,411,13,weather)
 const town=band(2320,316,243,43534,skyline)
 const shine=band(3640,415,205,225,water)
 const lane=band(10260,502,254,94591,path,1.5)
 return (ctx,q)=>{
   ctx.fillStyle='#f6ebd6';ctx.fillRect(0,0,1344,756)
   clouds(ctx,q.track*.014-q.cloud*3.34,-.69*sin(q.t*1.08))
   town(ctx,q.track*.086)
   shine(ctx,q.track*.226+q.t*4,.78*sin(q.t*1.6))
   lane(ctx,q.track)
 }
}
module.exports={panorama,band}
