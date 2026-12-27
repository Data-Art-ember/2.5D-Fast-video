const {cache,brush,glow,star,cream,night}=require('./atelier.cjs')
const {roof,lantern}=require('./oldtown.cjs')
const {sin,cos}=Math
const edge='#d3b895',slate='#1c2230',lit='#ffbe53'
function house(p,x,y,w,i){
 const h=525-y
 p.pose(x,y,0,()=>{
   p.shape('M0 0h'+w+'v'+h+'h-'+w+'Z',i%2?'#534235':'#413e40',1.38,.74,edge)
   p.hatch(w*.38,12,w*.39,13,-.78,2.5,.78,1.6,'#141928')
   p.hatch(w*.21,h-30,w*.17,27,-.77,1.9,.63,1.34,slate)
   const high=h>113
   for(let j=0;j<2;j++){
     for(let k=8;k<w-28;k+=33){
       const a=h-55-57*j
       if(a<0||j===1&&!high)continue
       p.shape('M'+k+' '+a+'h23v43h-23Z',slate,1.14,.86,edge)
       const on=p.r()>.28
       for(let d=3;d<23;d+=5){
         p.line(k+d,a+3,k+d,a+41,p.r(1.6,4.2),.84,on?lit:'#5d5051')
         p.line(k+d+1,a+5,k+d+1,a+25,1.17,.77,on?cream:'#827271')
       }
       p.line(k,a+13,k+24,a+13,2.65,.87,slate)
       p.line(k,a+27,k+24,a+27,1.3,.78,slate)
       if(on)glow(p.ctx,k+11,a+24,44,'255,143,35',.33)
     }
   }
   if(high)roof(p,4,h-64,w-10,15,true)
   for(let a=1;a<w;a+=37){
     p.line(a,h-64,a,h,3,.89,slate)
     p.line(a+1,h-57,a+1,h,1.33,.87,edge)
   }
   roof(p,0,0,w,30+w*.14,true)
   p.line(-5,h-1,w+3,h-1,3.2,.91,edge)
   for(let k=17;k<w;k+=44)lantern(p.ctx,k,h-63,.169+p.r(-.045,.036),-.06,k%3?0:1,true)
 })
}
function clouds(p,x,y,z){
 p.pose(x,y,0,()=>{
    const path='M-94 12 Q-68 -7 -33 -4 Q-18 -27 3 -25 Q16 -57 46 -54 Q51 -104 108 -99 Q144 -92 159 -64 Q188 -64 201 -21 Q228 -31 258 -3 Q298 -1 339 17'
    p.wash(path,'#7c7370',.26,5)
    p.ink(path,1.27,.78,'#f1d7ae')
    p.hatch(109,-42,63,52,-.66,2.49,.41,1.18,edge)
    p.hatch(52,-26,33,21,-.68,2.18,.4,1.41,edge)
    for(let i=0;i<39;i++)p.line(p.r(-132,123),p.r(-9,27),p.r(157,311),p.r(8,37),1.44,.29,edge,6.47)
    p.ink('M55 -56 Q64 -105 139 -83 Q171 -63 150 -31 M169 -42 Q203 -29 197 -5 M39 -31 Q25 -13 4 -6 M-66 10 L378 25',1.1,.43,edge)
 },z)
}
function vista(){
 return cache(1464,756,(c,p)=>{
  const g=c.createLinearGradient(0,0,0,742)
  ;[[0,night.paper],[.29,'#273548'],[.55,'#7f6f68'],[.68,'#2f3442'],[1,'#131d2a']].forEach(([a,b])=>g.addColorStop(a,b))
  c.fillStyle=g;c.fillRect(0,0,1464,756)
  for(let i=0;i<310;i++){
    const x=p.r(0,1464),y=p.r(19,519)
    p.hatch(x,y,p.r(12,65),p.r(4,21),-.62,p.r(2,5),p.r(.04,.27),1.16,'#cabfa5')
    p.spot(x,y,p.r(.38,1.31),p.r(.56,1.29),cream,p.r(.13,.91))
  }
  clouds(p,43,329,1.15);clouds(p,930,366,.8);clouds(p,1297,284,1.1)
  glow(c,1163,140,201,'255,222,149',.54)
  p.spot(1163,140,48,49,'#ffebba',1)
  p.hatch(1164,141,46,47,-.72,3.17,.28,1.12,'#ac7651')
  for(let j=0;j<19;j++)p.line(p.r(972,1112),p.r(151,180),p.r(1210,1306),p.r(147,171),p.r(.83,2.5),.47,cream,2.41)
  for(let i=0;i<2;i++){
    let x=-27
    while(x<1522){
     const w=p.r(73,164),y=p.r(351,421)+i*55
     if(i===1)house(p,x,y,w,Math.round(x))
     else{
       p.shape('M'+x+' '+y+'h'+w+'v155h-'+w+'Z','#3a3841',1,.77,edge)
       if(w>129){
         p.shape('M'+x+' '+y+'l'+w*.5+' -73l'+w*.5+' 73Z','#34303a',2,.8,edge)
         p.line(x,y,x+w*.5,y-73,4,.77,edge)
         p.oval(x+w*.5,y-22,12,12,'#ffbe72',edge,2)
         p.hatch(x+w*.5,y-22,11,12,1.51,3,.91,2)
       }else roof(p,x,y,w,29,true)
     }
     x+=w
    }
    if(!i){
      const veil=c.createLinearGradient(0,186,0,453)
      veil.addColorStop(0,'rgba(128,119,118,0)')
      veil.addColorStop(1,'rgba(128,119,118,.38)')
      c.fillStyle=veil;c.fillRect(0,170,1464,357)
    }
  }
  const {arbor}=require('./architecture.cjs')
  for(const [x,k] of [[-4,.57],[245,.38],[703,.48],[1052,.34],[1381,.54]])arbor(p,x,527,k,true)
  for(let l=0;l<4;l++){
    const x=817-l*47,w=92+36*l,h=405+l*28
    p.pose(x,h,0,()=>{
      p.shape('M-13 -8 Q6 -6 22 -39 L'+(w-25)+' -38 Q'+(w-6)+' 0 '+(w+13)+' -12 Q'+(w+9)+' 0 '+w+' 2H0Z','#161c28',1.62,.86,edge)
      for(let a=3;a<w;a+=7)p.line(a,-3,a*.67+w*.15,-35,1.1,.77,'#9c8974')
      if(l===3)for(let a=11;a<w;a+=24)lantern(c,a,0,.14,.05,0,true)
    })
  }
  p.shape('M0 527H1464V542H0Z','#141c27',1,.8,edge)
  for(let i=0;i<607;i++){
    const x=p.r(-41,1464),y=p.r(543,756)
    p.line(x,y,x+p.r(9,108),y+p.r(-2.9,2.4),p.r(.67,2.48),p.r(.11,.85),p.r()>.67?'#a68167':'#0d1625',2.6)
  }
  for(let i=0;i<66;i++){
    const x=p.r(9,1464)
    p.hatch(x,p.r(562,724),p.r(9,46),p.r(26,87),-.26,p.r(3,6),.36,1.16,i%3?'#bba383':'#d6924e')
  }
 },1.65)
}
function glints(p,t){
 for(let j=0;j<46;j++){
   const x=p.r(3,1340),y=p.r(13,357)
   star(p,x,y,.3+2.9*(1+sin(3*t+j)),j%3?cream:lit)
 }
 for(let j=0;j<34;j++){
   const x=17+j*42+11*cos(j*8),h=129+68*sin(j)
   const col=j%3?'#ffb353':'#fff0cd'
   for(let i=0;i<19;i++){
     const v=i/19
     const X=x+7*sin(3*t+v*15+j)+p.r(-13,10),Y=541+v*h+2.31*sin(i+t*4.7)
     p.line(X,Y,X+p.r(4,31),Y+p.r(-2.13,2.13),p.r(.75,3.64),.09+.39*(1-v),col,1.6*cos(i+t*2))
   }
   glow(p.ctx,x,547,46,'255,172,55',.41+.04*cos(j+4*t))
 }
 const x=1007-27*t,y=629+2.3*sin(t*3)
 p.pose(x,y,.038*sin(t*2),()=>{
   p.shape('M-97 -21 Q-22 -4 99 -18 L69 -1 Q5 6 -73 0Z','#0e1623',1.76,.94,edge)
   p.line(-69,-9,83,-12,1.83,.91,lit,4)
   p.line(-6,-54,-5,-11,2.46,.88,edge)
   p.ink('M-76 -15 Q-7 -101 59 -17Z',1.9,.87,edge)
   for(let a=-2;a<=2;a++)lantern(p.ctx,a*18,-56+Math.abs(a)*7,.156,.12*cos(a+t),1,true)
   for(let i=0;i<6;i++)p.line(-103-i*11,6+i*3,-7*i,8+i*3,1.69,.79,edge,4)
   for(let i=0;i<47;i++)p.line(p.r(-65,55),p.r(5,29),p.r(-35,84),p.r(3,32),.98,.3,lit)
 })
}
module.exports={vista,glints}
