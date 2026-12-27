const {brush,E,cache,flat,paper,ink,cream,cue,curve,clock,glow}=require('./atelier.cjs')
const {fish,turn}=require('./carp.cjs')
const {lantern,street,roof}=require('./oldtown.cjs')
const {sin,cos,PI,floor}=Math
const runner=require(E+'runner.cjs')
function swallow(p,x,y,z,a,t){
 const f=15*sin(13*t)+4
 p.pose(x,y,a,()=>{
    p.shape('M-4 2 Q-12 '+(-f-3)+' -26 '+(-f-12)+' Q-13 '+(-f-7)+' 4 -2 Q8 -6 14 -2 L22 0 L13 1 Q4 8 -11 4 L-27 8 L-15 2 L-26 -2Z','#51443c',1.04)
    p.ink('M-4 0 Q-6 '+f+' -18 '+(f+5)+' Q-6 '+(f+2)+' 4 -1',3.4,.94,ink)
    p.line(3,3,12,.8,1.72,.83,cream)
 },z)
}
function roofs(){
 const sky=cache(1780,612,(c,p)=>{
   p.pose(31,-42,0,()=>require(E+'../src/sky.cjs')(p),1.38)
   p.hatch(1277,233,220,72,-.46,3.12,.18,1.41)
 })
 const row=zoom=>cache(zoom?3200:2100,680,(c,p)=>{
    c.translate(0,174)
    let x=-65
    while(x<(zoom?3200:2100)){
      const w=p.r(187,374),h=p.r(165,290)
      p.shape('M'+x+' '+h+'h'+w+'v377h-'+w+'Z',zoom?'#c4ab86':'#efdebc',1.7)
      const spacing=zoom?Math.round(p.r(54,118)):88
      for(let d=17;d<w-55;d+=spacing){
        p.shape('M'+(x+d)+' '+(h+31)+'h54v93h-54Z','#84725f',1.78)
        for(let j=0;j<8;j++)p.line(x+d+5+j*6,h+35,x+d+5+j*6,h+120,1.68,.82,cream)
        p.hatch(x+d+25,h+50,31,34,-.62,2.6,.71,1.39)
      }
      if(x>0&&x%410<92){
        p.shape('M'+(x-6)+' '+h+'l'+w*.47+' -109L'+(x+w+6)+' '+h+'Z','#c39f77',4,.96)
        p.hatch(x+w*.44,h-29,w*.32,21,-.68,3,.56)
        p.oval(x+w*.47,h-51,19,19,'#473b31',cream,3)
      }else roof(p,x,h,w,p.r(51,108))
      if(x>0&&x%515<107)require('./architecture.cjs').arbor(p,x,h+172,p.r(.47,.77))
      if(zoom&&x>0&&x%510>326)require('./oldtown.cjs').blooms(p,x,h,w*.61,64)

      x+=w-4
    }
 })
 const far=row(false),near=row(true)
 return (c,t)=>{
  flat(c,paper)
  const p=brush(c,247),dy=106*sin(t*.78)
  const sunX=846-21*t,sunY=223+dy*.45
  glow(c,sunX,sunY,215,'255,180,67',.26)
  p.spot(sunX,sunY,57,56,'#df945a',.72)
  p.hatch(sunX,sunY,52,53,-.82,3.2,.34,1.03,'#b85936')
  sky(c,-81*t,dy*.65)
  far(c,-153*t,90+dy*.64)
  p.wash('M0 0H1344V800H0Z',paper,.43)
  near(c,-432*t,217+dy*.91)
  for(let j=0;j<7;j++)swallow(p,49*j+t*224+sin(j*6.32)*120-55,223+94*sin(j*2.9+t*.98)+.47*dy,.59+.153*j,.29*sin(j+t*4),t+j)
  const [x,y,z,a]=curve(t,[[0,-22,584,.86,-.8],[1.5,548,287,1.24,-.63],[2.41,815,187,1.41,.04],[3.25,1030,300,1.63,.64],[4,1420,741,2.24,.82]])
  fish(c,t,x,y,z,a)
  if(t>3)p.pose(2230-(t-3)*2684,139+(t-3)*451,-.16,()=>swallow(p,0,0,4.03,0,t),-1,1)
 }
}
function splash(p,q){
 const elapsed=q.beat-floor(q.beat)
 for(let j=0;j<3;j++){
   const u=(elapsed+j)/2.68,d=1-u/.62
   if(d<=0)continue
   const x=q.x+89-(elapsed+j)*303
   p.tint(d,()=>{
     for(let i=0;i<4;i++)p.oval(x+4,676,21+129*u-3*i,1.83+u*8.1,'#dfd1b3',i%2?'#7b6a5b':cream,.66)
   })
   for(let i=0;i<26;i++){
     const a=62*sin(i*4.3)+135,b=251*cos(i*9.8)-45
     const X=x+u*b,Y=673+u*(410*u-a)
     if(Y<675){
       p.line(X,Y,X+b*.023,Y+(820*u-a)*.019,1.8,d,'#fff8da')
       p.spot(X,Y,1.2+(i%4)*.6,1.5+i%3,'#fff6dd',d)
       p.line(X,Y+2,X+2,Y+1,.66,d,ink)
     }
   }
 }
}
function garden(){
 const {exposure}=require(E+'scene.cjs')
 const {field}=require(E+'reeds.cjs')
 return {land:require(E+'panorama.cjs').panorama(),
  bank:exposure(field(),254,2,[[-1,.28],[1,.34],[0,.59]]),
  front:exposure(field(true),581,2,[[-3.5,.19],[3.5,.21],[-1.5,.31],[1.5,.34],[0,.47]])}
}
function chase(c,time,id,memo,pen){
 if(id===5)return memo('roofs',roofs)(c,time-20)
 const p=brush(c,711),denim=memo('denim',require(E+'quick/denim.cjs'))
 const t=time-(id===6?24:11),q=clock(t)
 if(id===6){
   const {land,bank,front}=memo('banks',garden)
   land(c,q)
   for(let i=0;i<3;i++)swallow(p,516+i*54+t*114,169+29*sin(t*2+i*2.28),.49+i*.13,.09*sin(3*t),t+i)
   bank(c,q)
   runner(pen,q,denim)
   const x=q.x+389+64*sin(3*t)-163*cue(t,3.62,5.98)
   const u=cue(t,5.12,5.67)
   turn(c,t,x-49*u,268+68*sin(t*2.9)+65*cue(t,4.13,5.87),.93+.13*cos(3*t),1-u,.35*cos(t*2.9)*(1-2*u))
   front(c,q)
   return
 }
 const lane=memo('street',street)
 if(id===3){
   lane(c,q)
   runner(pen,q,denim)
   fish(c,t,q.x+336+53*cos(t*2.7),254+78*sin(3*t)+47*cos(1.6*t),.91+.14*sin(t*1.3),.4*cos(3*t))
   for(let i=0;i<74;i++){
     const x=((i*413-q.track*1.16+85*t+30000)%1631)-135
     const y=(38*i+97*t+40*sin(2*t+i))%844-44
     p.pose(x,y,i+2.7*t,()=>p.fill('M-2 0 Q1 -7 12 -4 Q7 5 -2 0','#b65b40',.68),.72+.56*sin(i))
   }
   for(const [time,size] of [[2.31,3.7],[4.87,5.3]]){
     const x=663-1810*(t-time)
     if(x>-526&&x<1840)lantern(c,x,-194,size,.12*sin(t*2))
   }
 }else{
   const z=2.61+.24*cue(t,6,8)
   p.pose(660,578,-.033*sin(t*2.47),()=>p.pose(-q.x,-674,0,()=>{
      lane(c,q)
      require('./reflections.cjs').railReflection(p,c,q,()=>runner(pen,q,denim))
      runner(pen,q,denim)
      splash(p,q)
   }),z)
   const r=cue(t,8.69,9)
   if(r>0){
     glow(c,745+101*r,571-348*r,251*r,"255,231,171",.66*r)
     p.spot(745+101*r,571-348*r,5+52*r,6+50*r,'#fff1c5',r*.7)
     p.oval(745+101*r,571-348*r,5+52*r,6+50*r,null,'#e7a464',1.1)
   }
 }
}
module.exports={chase,swallow}
