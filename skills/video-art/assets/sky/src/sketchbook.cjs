const {cache,brush,flat,cue,ink,red,paper,cream,curve}=require('./atelier.cjs')
const {fish}=require('./carp.cjs')
const {Path2D}=require('@napi-rs/canvas')
const {cos,sin}=Math
function pencil(c,p){
 p.pose(15,31,0,()=>{
   p.shape('M0 1 L71 -24 L961 -23 L961 23 L71 24Z','#d19e6a',2,.92)
   p.fill('M0 1 L23 -8 L22 7Z','#be351d')
   p.shape('M69 -23 H958V23H69Q92 13 70 6 Q95 -2 69 -10 Q88 -18 69 -23Z','#c7412a',1.82,.89,'#872c1b')
   p.wash('M69 23 Q92 13 70 6 H930V24Z','#7c2e1b',.89)
   p.wash('M73 -20H940V-12H73Z','#ff9750',.81)
   p.line(62,-18,938,-17,2.95,.9,cream)
   p.hatch(61,11,13,6,-.72,1.78,.71,1.33,'#995337')
   for(let i=0;i<34;i++)p.line(p.r(81,370),p.r(9,22),p.r(393,713),p.r(8,22),1,.53,'#6f271b')
 })
}
function desk(){
 const lead=cache(993,64,pencil,2)
 const drawing=cache(1344,756,(c,p)=>{
   flat(c,'#988369')
   for(let j=0;j<280;j++){
    const y=p.r(-80,850)
    p.line(-50,y,1445,y-144,p.r(.6,3),.6,ink,16)
   }
   p.pose(0,0,-.082,()=>{
     p.shape('M53 -13H1260V832H53Z','#6d3f2d',2.21)
     for(let j=3;j>=0;j--)p.shape('M'+(76-j*3)+' -10 H'+(1221+3*j)+' V'+(786+7*j)+' H70Z',paper,1.54,.91)
     p.hatch(135,422,22,384,-.91,2.61,.42,1.21)
     for(let y=3;y<850;y+=47){
       p.spot(134,y,10,9,'#594937',1)
       p.ink('M137 '+y+'c-4 -24 -84 -26 -89 -7 q-7 18 21 16',6.83,.93,ink)
       p.line(56,y-15,120,y-13,1.76,.85,cream,-5)
     }
     for(let n=0;n<5;n++){
       let x=p.r(280,1050),y=p.r(92,233)
       p.ink('M'+x+' '+y+' q28 -26 53 6 q38 -31 65 -11 q-36 -9 -64 19 q-27 -32 -54 -14',1.4,.54)
     }
     for(let i=0;i<24;i++){
       const x=p.r(210,893),y=p.r(606,754)
       p.line(x,y,x+p.r(83,360),y+p.r(-7,7),1.59,.68,'#8d7e67',p.r(-9,9))
       p.hatch(x+55,y,54,5,-.58,3.42,.39)
     }
     for(let a=0;a<4;a++)p.ink('M920 '+(526+a*6)+' Q1050 499 1160 '+(513+a*5),1.47,.61)
     for(let i=0;i<69;i++)p.line(230+i,335+p.r(-17,6),265+i,252+p.r(-9,9),p.r(.74,2.3),p.r(.31,.77),i%3?'#b23625':'#e87f4b',-4)
     p.hatch(269,337,66,18,-.43,3.2,.83,1.68,'#a14234')
     for(let i=0;i<85;i++)p.spot(p.r(210,361),p.r(339,377),p.r(.4,2.2),p.r(.3,1.2),'#7c4132',.7)
     p.wash('M1200 289L744 793H1231V330Z','#b69e7e',.18,11)
   })
   p.pose(1272,564,-1.25,()=>lead(c,-53,-35),.91)
 },1.8)
 return (c,t)=>{
   const p=brush(c,431)
   const [x,y,z,a]=curve(t,[[0,856,359,3.05,-.13],[1.42,855,359,3.05,-.13],[2.04,882,303,3.13,-.33],[2.67,778,280,3.79,-.26],[3.24,970,404,5.3,.14],[3.76,1564,375,12.6,-.01],[4,2380,385,23,.01]])
   p.pose(672,378,-.014*t,()=>p.pose(-672,-378,0,()=>{
     drawing(c)
     const u=cue(t,1.31,2.38),v=cue(t,0,1.39)
     p.tint(.44-.23*u,()=>p.hatch(x-241-123*u,395+50*u,191,22+13*u,-.25,3.33,.33,1.3))
     // A graphite underdrawing stays behind. The colored hatch catches up to the nib.
     p.tint(.58-.43*u,()=>p.pose(856,359,-.13,()=>{
       p.ink('M0 0 Q-14 -27 -52 -18 L-65 -14 L-84 -6 Q-107 -6 -147 -27 Q-121 -12 -84 1 Q-123 14 -140 34 Q-106 10 -78 4 Q-31 36 0 0 M-26 -14 Q-33 -28 -63 -29 L-59 -16 M-29 7 L-50 20 Q-33 20 -26 10 M-25 -15 Q-39 -2 -24 12',.63,.89)
       p.oval(-14,-4,5,5,null,ink,.72)
       p.hatch(-44,-4,32,12,-.92,2.3,.51,.66)
       p.line(-154,0,8,0,.65,.21)
       p.line(-49,-35,-49,28,.6,.41)
       for(let j=0;j<5;j++)p.line(-82,0,-144+p.r(-8,8),-26+j*3,.38,.61,ink,-1.7)
     },3.05))
     c.save()
     if(t<1.4){
       const mask=new Path2D()
       mask.moveTo(1381,118)
       for(let j=0;j<=158;j++){
          const yy=125+j*3.47
          mask.lineTo(818-487*v+sin(j*31)*6+(yy-366)*.21+(j%2)*12,yy)
       }
       mask.lineTo(1381,710);mask.closePath();c.clip(mask)
     }
     fish(c,t,x,y,z,a,1,0,0,1+Math.max(t-1.26,0)*6.7)
     c.restore()
     if(t<2.46){
       const X=822-487*v+1427*cue(t,1.46,2.44),Y=356+44*v+sin(t*31)*(17+46*sin(v*3.14))-513*cue(t,1.44,2.31)
       p.line(X+3,Y+19,X+915,Y-196,26,.23,ink)
       p.pose(X,Y,-.42+.024*sin(13*t)-.31*cue(t,1.4,2.25),()=>lead(c,-15,-31))
     }
   }),1.08-.02*t)
 }
}
module.exports={desk}
