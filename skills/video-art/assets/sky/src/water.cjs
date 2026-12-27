const {E,brush,cache,cue,flat,glow,mix,curve,cream,sparkle,star}=require('./atelier.cjs')
const {fish}=require('./carp.cjs')
const {sin,cos,PI}=Math
function ponds(){
 return cache(1752,756,(c,p)=>{
   const g=c.createLinearGradient(0,0,0,720)
   g.addColorStop(0,'#f8e7c6');g.addColorStop(.47,'#e7c699')
   g.addColorStop(.6,'#d6bd95');g.addColorStop(1,'#7e8988')
   c.fillStyle=g;c.fillRect(0,0,1752,756)
   p.pose(0,-70,0,()=>require(E+'../src/river.cjs')(p),1.49,1.07)
   for(let j=0;j<190;j++){
    const y=p.r(463,756),x=p.r(-10,1666)
    p.hatch(x,y,p.r(24,126),p.r(3,13),-.42,p.r(2.1,4.12),.34,1.1,j%3?'#876047':cream)
   }
   p.spot(901,236,73,73,cream,1)
   glow(c,901,236,312,'255,233,165',.95)
   p.hatch(265,303,228,24,-.46,3.6,.3,1.3,'#86634a')
   for(let j=0;j<74;j++)p.line(p.r(745,958),p.r(504,732),p.r(849,1020),p.r(515,742),1.4,.16,cream)
 })
}
function plop(c,t,memo){
 const p=brush(c,699),u=t-1.37,A=cue(t,1.69,3.06)
 const x=845,water=533
 const [X,Y,s,a]=curve(t,[[0,-75,364,2.1,-.58],[.68,468,121,2.16,-.02],[1.16,763,330,1.87,1.06],[1.37,845,533,1.85,1.32],[1.98,944,972,1.58,1.19],[3,1046,1612,1.53,1.31]])
 p.pose(672+173*cue(t,.1,1.4),water-654*A,0,()=>p.pose(-x,-water,0,()=>{
   memo('ponds',ponds)(c,-90*t)
   for(let i=0;i<123;i++){
     const xx=p.r(-50,1366)+11*sin(i+t*2),y=p.r(466,742)
     p.line(xx,y,xx+64+44*cos(i+t),y+1.8*sin(i*31+t*3),p.r(.4,2.8),p.r(.16,.91),i%2?cream:'#705b4e',2.9*cos(t+i))
   }
   if(u<0)p.tint(.24*(1+u*.51),()=>p.pose(X,water*2-Y,0,()=>fish(c,t,0,0,s,a),1,-1))
   c.save();c.beginPath();c.rect(-68,-80,1672,water+80);c.clip()
   fish(c,t,X,Y,s,a)
   c.restore()
   if(u>=0){
    for(let j=0;j<8;j++){
      const r=Math.max(0,u-.08*j)
      if(r)p.tint((1-cue(r,.61,1.34))*.84,()=>p.oval(x,water,8+227*r,2+29*r,null,j%2?cream:'#906d56',1.96))
    }
    for(let i=0;i<72;i++){
     const dx=p.r(-376,376),dy=p.r(-625,-144)
     const xx=x+u*dx,yy=water+u*(dy+633*u),r1=p.r(1.8,6),r2=p.r(2.2,7.2)
     if(yy<water){
      p.line(xx,yy,xx+dx*.062,Math.min(water,yy+(dy+1280*u)*.072),3.2,.93,cream)
      p.spot(xx,yy,r1,r2,cream,.92)
      p.line(xx-1,yy+3,xx+3,yy+3,1.06,.92,'#966447')
     }
    }
   }
 }),1+.58*A)
 if(A>0){
   const h=824-916*A
   const g=c.createLinearGradient(0,h,0,h+593)
   g.addColorStop(0,'#758d9b');g.addColorStop(.3,'#31485c');g.addColorStop(1,'#142030')
   c.beginPath();c.moveTo(-15,h)
   for(let x=0;x<=1360;x+=6)c.lineTo(x,h+7*sin(x*.016+t*6)+4*sin(x*.049-t*4))
   c.lineTo(1350,988);c.lineTo(-15,988);c.closePath();c.fillStyle=g;c.fill()

   for(let j=0;j<56;j++){
     const x=p.r(0,1344)
     p.line(x,h+3*sin(t+j),x+p.r(62,250),h-3*cos(t*4+j),p.r(.9,5.9),.72,cream,p.r(-14,14))
   }

   const dissolve=cue(t,2.43,3)
   if(dissolve>0){
     p.tint(dissolve,()=>depths(c,t-3,memo))
   }
   c.save();c.beginPath();c.rect(0,h+4,1344,942);c.clip()
   const [xx,yy]=curve(t,[[1.67,874,946],[2.09,804,666],[2.57,680,277],[2.81,652,187],[3,662,232],[3.2,687,314]])
   p.tint(cue(A,.16,.60),()=>fish(c,t-3,xx,Math.max(yy,h+281+15*sin(3*t)),1.82,1.397,1,0,.23+.49*dissolve,1+(t-3)*10.6))
   c.restore()
 }
}
function deep(){
 return cache(1344,756,(c,p)=>{
   const g=c.createRadialGradient(699,-164,0,640,-203,996)
   g.addColorStop(0,'#93aca8');g.addColorStop(.34,'#48647a');g.addColorStop(1,'#132033')
   c.fillStyle=g;c.fillRect(0,0,1344,756)
   for(let i=0;i<29;i++){
     const x=p.r(321,1004),d=(x-656)*1.68
     p.wash('M'+x+' -5l'+(d-51)+' 846l'+p.r(31,121)+' -7L'+(x+12)+' -5Z','#bbe0d5',p.r(.027,.115),17)
   }
   for(let i=0;i<250;i++){
     const x=p.r(0,1344),y=p.r(0,742)
     p.hatch(x,y,p.r(22,91),p.r(6,40),-.9,p.r(2.71,5.2),p.r(.041,.18),1.33,cream)
   }
   for(let i=0;i<163;i++){
    const x=p.r(-61,1322),y=p.r(-23,88)
    p.line(x,y,x+p.r(46,236),y+p.r(-9,9),p.r(.8,4.8),p.r(.08,.59),cream,p.r(-17,16))
   }
 })
}
function weed(p,t,j){
 const side=j%2===0?1:-1,x=side===1?(j*81)%426:1344-(j*141)%367
 const H=129+281*Math.pow(1-Math.min(x,1344-x)/501,1.78)+71*sin(j*12.1),X=side*117+41*sin(t*1.7+j)
 p.pose(x,799,0,()=>{
   const path='M0 0 C-71 -138 '+(X+110)+' '+(-H*.6)+' '+X+' '+(-H)+' C'+(X+83)+' '+(-H*.6)+' -93 -143 -14 0Z'
   p.shape(path,'#132131',1.22,.68,'#7d9b9f')
   p.ink('M-14 -14 C-68 -134 '+(X+92)+' '+(-H*.6)+' '+X+' '+(-H),.99,.74,'#dae4cd')
 })
}
function below(c,t,memo){
 return depths(c,t,memo)
}
function depths(c,t,memo){
 const p=brush(c,194)
 memo('deep',deep)(c)
 for(let j=0;j<120;j++){
   const x=p.r(11,1333)+23*sin(t*1.46+j),y=(p.r(0,930)-p.r(57,153)*t+942)%930-67
   const r=p.r(.9,7.1)
   p.oval(x,y,r,r*1.06,null,'#9aafb1',1.08)
   p.spot(x-r*.35,y-r*.52,r*.26,r*.21,'#ffedc5',.91)
 }
 if(t>=0)require('./shoal.cjs').submerged(c,p,t)

 for(let j=0;j<26;j++)weed(p,t,j)
}
function water(c,time,memo){return time<37?plop(c,time-34,memo):below(c,time-37,memo)}
module.exports={water}
