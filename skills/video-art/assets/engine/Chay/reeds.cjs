const {band}=require('./panorama.cjs')
const {tool,breeze,W,clamp}=require('./clock.cjs')
const {brush}=require('./brush.cjs')
const {blade,plume,tuft,sprig}=require('../src/sedge.cjs')
const {createCanvas}=require('@napi-rs/canvas')
const {sin,cos,abs,pow}=Math
const lead='#544231'
const drifts=[
 [93,102,161,5],[235,101,135,4],[361,87,86,2],[434,50,67,0],[888,75,71,0],[1055,94,106,3],[1199,120,87,1],
 [1392,84,135,4],[1586,106,103,4],[1752,60,96,0],[1943,115,53,0],[2127,146,141,5],[2291,75,114,3],
 [2544,96,85,1],[2653,84,106,3],[2899,148,70,1],[3154,110,153,4],[3286,80,108,2],[3385,94,95,3],
 [3656,125,78,2],[3933,113,118,4],[4102,123,65,1],[4390,128,116,3],[4575,73,163,4],[4751,87,78,2],
 [4975,134,134,4],[5124,74,118,3],[5292,108,93,0],[5471,129,62,1],[5625,98,141,3],[5790,108,114,2]
]
function planting(near){
 const r=tool(createCanvas(1,1).getContext('2d'),near?6117:19).r
 const groups=[],stems=[]
 if(!near)groups.push(...drifts)
 else{
   groups.push([119,99,93,0],[249,64,63,0],[377,78,34,0])
   for(let x=1001;x<11740;x+=r(426,990)){
     groups.push([x,r(60,136),r(38,61),0],[x+r(87,176),r(41,96),r(23,56),0])
   }
 }
 const place=(kind,x,y,dx,h,width,weight=1)=>{
   stems.push({kind,x,y,dx,h,width,weight,seed:Math.floor(r(100,1e9)),lag:r(.015,.155),bias:r(0,6.28),flex:r(.68,1.3)})
 }
 if(!near)for(let [x,y,X,Y] of [[87,566,53,344],[52,562,23,379],[108,552,165,330],[154,565,202,366],[207,556,275,340],[262,570,335,360],[335,586,389,467]])place('plume',x,y,X-x,y-Y,1)
 for(const [cx,w,h,count] of groups){
   const y=near?735:585+sin(cx*.011)*8
   if(cx>460)for(let i=0;i<count;i++){
     const x=cx+r(-.72,.72)*w
     place('plume',x,y+r(-1,9),r(-.51,.74)*h,h*r(1.24,1.76),r(.87,1.18))
   }
   if(r()<.58)place('sprig',cx+r(-30,29),y-11,r(-31,54),h*r(.66,1.06),8)
   for(let i=0;i<(near?13:Math.ceil(.18*w));i++){
     const a=r(-1,1),length=h*r(.56,1.06)*(1-.3*a*a)
     place('blade',cx+w*a*.86,y+r(-7,10),(a*.52+r(-.46,.46))*h,length,r(1.58,4.82)*(near?1.12:1),r(.73,1))
   }
 }
 return {groups,stems}
}
function ground(p,width,near,groups){
 const {r,hatch,line,patch,wash}=p
 if(!near){
    for(let x=0;x<width;x+=r(41,74)){
      const y=595+sin(x*.024)*8,h=r(12,23)
      patch(x,y,79,h,.28,lead)
      hatch(x,y,69,h,r(-1.02,-.62),r(2.4,4.3),.33,1.24)
      hatch(x,y+6,65,9,r(.62,1.22),3.07,.28,1.1)
    }
 }
 for(const [cx,w,h] of groups){
   const y=near?732:588+sin(cx*.011)*8
   patch(cx,y-.18*h,w*1.14,h*.32,.24,lead)
   hatch(cx,y-.22*h,w,h*.36,-.86,r(2.2,3.96),.37,1.22)
   hatch(cx,y-.07*h,w*.93,h*.22,1.1,2.8,.42,1.26)
   for(let x=cx-w;x<cx+w;x+=r(4,9)){
     const u=x+r(-6,6)
     line(u,y+5,u+r(-21,26),y-r(.15,.61)*h,r(.61,1.7),r(.39,.72),lead,r(-12,13))
   }
   for(let x=cx-w*.72;x<cx+w;x+=r(22,44)){
     tuft(p,x,y+r(-7,6),r(12,31),h*r(.29,.54),7,.59)
   }
 }
}
function fringe(p,width,near,groups){
 const {r,hatch,line,patch,wash}=p
 const scatter=(x,y,size)=>{
   patch(x,y-size*.19,size*1.33,size*.48,.48,'#e6d8be')
   hatch(x,y,size*1.23,size*.23,-.75,2.12,.43,1.28)
   tuft(p,x,y,r(.61,1.18)*size,size,r(8,16),.78)
   for(let j=0;j<12;j++){
     const X=x+r(-size,size),v=y+r(-7,3),d=r(-21,22)
     line(X-1,v,X+d,v-r(7,22),r(.92,2.36),r(.31,.8),lead,-d*.23)
   }
   for(let i=0;i<10;i++){
     const u=x+r(-size,size),v=y+r(0,9)
     line(u,v,u+r(6,42),v+r(-3,3),r(.62,1.82),r(.22,.66),lead,r(-2,2))
   }
 }
 if(near)for(let [cx,w,h] of groups)scatter(cx+r(-w*.54,w*.46),740,21)
 else for(let x=10;x<width;x+=r(37,78))scatter(x,604+8*sin(x*.041)+6*cos(x*.014)+r(-5,4),r(17,45))
}
function field(near=false){
 const {groups,stems}=planting(near),length=near?11900:5880
 const under=band(length,near?618:408,near?138:246,near?1153:2017,(p,w)=>ground(p,w,near,groups),1.5)
 const base=band(length,near?678:519,near?78:147,near?564:1721,(p,w)=>fringe(p,w,near,groups),1.5)
 const speed=near?1.192:.501
 return (ctx,q)=>{
   const x0=speed*q.track
   under(ctx,x0)
   for(const s of stems){
     const x=s.x-x0
     if(x< -173||x>W+163)continue
     const {t}=q
     const h=s.h,delay=s.lag+.00034*h
     const gust=breeze(t,x/W,delay),u=t*3.21+s.x*.0159
     const push=.052*sin(u)+.034*sin(t*6.7+s.bias)+.018*sin(9.2*t+s.x*.045)+.191*gust
     const drift=-h*s.flex*push*pow(h/164,.41)
     const high=h+(s.dx*s.dx-(s.dx+drift)**2)/h*.37
     const X=x+s.dx+drift,Y=s.y-high
     const p=brush(ctx,s.seed);p.slope=s.dx>0?1:-1
     if(s.kind==='plume')plume(p,x,s.y,X,Y,s.width)
     else if(s.kind==='sprig')sprig(p,x,s.y,X,Y,8)
     else blade(p,x,s.y,X,Y,s.width,s.weight,x+s.dx*.18+drift*.14,Y+drift*.04+h*(.08+.27*sin(s.bias)))
   }
   base(ctx,x0)
 }
}
module.exports={field}
