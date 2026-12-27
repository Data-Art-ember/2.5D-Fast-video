const {brush,cache,glow,flat,ink,paper,cream}=require('./atelier.cjs')
const {sin,cos}=Math
const brown='#554539',gray='#826f5b',stone='#c2aa85',shade='#443932'
function roof(p,x,y,w,h,black=false){
 const col=black?'#202433':'#9c8b74',edge=black?'#e9dabe':shade
 p.pose(x,y,0,()=>{
   const shape='M-18 -8 Q12 -12 33 -'+h+' L'+(w-29)+' -'+(h+3)+' Q'+(w-7)+' -13 '+(w+18)+' -10 L'+(w+14)+' 1 Q'+(w*.65)+' 8 -18 0Z'
   p.shape(shape,col,1.7,.87,edge)
   p.clip(shape,()=>{
     p.wash('M-8 -17 L'+(w+20)+' -32 L'+w+' 8 L-10 8Z',black?'#0e121d':'#5c5045',.78,2)
     for(let i=-20;i<w+22;i+=8){
       const u=34+(w-63)*i/w
       p.line(i,0,u,-h,3.7,.64,black?'#111723':shade,1)
       p.line(i+3,-2,u+3,-h,1.62,.6,black?'#917b62':'#eee0c3',1.29)
     }
     for(let a=0;a<h;a+=12)p.line(-16,-a,w+20,-a,1.47,.46,black?'#b29d81':shade,4)
   })
   p.ink('M-17 -8 Q'+w*.5+' 1 '+(w+17)+' -9 M-16 -4 Q'+w*.54+' 6 '+(w+12)+' -6',1.72,.91,edge)
   for(let i=-11;i<w+16;i+=9)p.ink('M'+i+' 0 q4 6 8 0',1,.6,edge)
   p.line(24,-h-5,w-19,-h-6,3.1,.94,edge,-2.19)
   p.line(28,-h-8,w-25,-h-8,1.8,.87,black?'#fbd494':cream)
 })
}
function door(p,x,y,w,h){
 p.pose(x,y,0,()=>{
  const rect='M0 0h'+w+'v'+h+'h-'+w+'Z'
  p.shape(rect,'#7b6956',2.6,.95,brown)
  p.fill('M7 5h'+(w-14)+'v'+(h-10)+'h-'+(w-14)+'Z','#53473d')
  for(let a=11;a<w-9;a+=9){
    const v=p.r(4.5,6.5)
    p.line(a,8,a,h-12,v,.75,'#b49873')
    p.line(a+1,9,a+1,h-12,1.27,.78,'#f2d7a2')
  }
  for(let v of [3,h*.21,h*.66,h-6]){
    p.line(2,v,w-3,v,11,.97,brown)
    p.line(0,v-4,w-3,v-4,1.52,.89,'#dfc39c')
  }
  for(let i of [0,w/2,w-3]){
    p.line(i,.3,i,h,6.5,.83,shade)
    p.line(i-2,0,i-2,h,1.54,.76,'#d3bd97')
  }
  p.hatch(w/2,h*.19,w*.47,h*.12,-.85,3.6,.65,1.7,shade)
  p.hatch(w*.54,h*.83,w*.44,h*.1,-.84,3.1,.64,1.2,shade)
 })
}
function blooms(p,x,y,w,h){
 const {r}=p
 p.pose(x,y,0,()=>{
  for(let i=0;i<12;i++){
    p.ink('M0 -5 Q'+r(0,w)+' '+r(-h*.3,h*.7)+' '+r(w*.2,w)+' '+r(.3*h,h),1.91,.61,shade)
  }
  for(let i=0;i<85;i++){
    const a=r(0,w),b=r(0,h)*(.34+.66*sin(3.14*a/w))
    p.patch(a,b,22,19,r(.19,.63),i%3?brown:'#9b7853')
    for(let j=0;j<6;j++){
      p.pose(a+r(-22,22),b+r(-17,16),r(-1.9,1.9),()=>{
        p.shape('M0 0 Q0 -9 13 -12 Q14 -3 0 0Z',r()<.4?'#8d7755':'#b9a57a',.73,.58,brown)
        p.line(0,0,12,-10,.78,.86,brown)
      })
    }
    if(r()<.68)for(let j=0;j<5;j++){
     const xx=a+r(-12,18),yy=b+r(2,22)
     p.patch(xx,yy,10,8,.82,j%2?'#ba6251':'#cc7759')
     p.line(xx,yy,xx+6,yy-3,2.6,.93,'#f3b17a')
    }
  }
 })
}
function facade(p,x,w,h,i){
 const y=583-h
 p.pose(x,y,0,()=>{
   p.shape('M0 0 L'+w+' 0v'+h+'H0Z',['#d4a658','#ddbb85','#f4deb3','#bf965c','#bb7253'][i%5],1.53,.67)
   p.clip('M0 0h'+w+'v'+h+'H0Z',()=>require('./architecture.cjs').rub(p.ctx,'lime',-x,-y,5720,610,.68))
   p.wash('M0 0h'+w+'v45L41 60 0 123Z',gray,.73,4)
   for(let j=0;j<89;j++)p.patch(p.r(3,w-8),p.r(12,h-6),p.r(8,47),p.r(2,29),p.r(.06,.21),p.r()<.5?'#fff8d6':'#8f6a43')
   p.hatch(w*.3,32,w*.34,33,-.82,3.2,.6,1.3)
   const panes=Math.floor(w/127),pw=(w-66)/panes
   for(let j=0;j<panes;j++){
     const tall=j===panes-1||i%3===1
     door(p,39+j*pw,h-249,pw-14,tall?243:152)
     if(h>408)door(p,45+j*pw,35,pw-24,h-346)
   }
   if(h>408)roof(p,14,h-276,w-28,39)
   for(let x of [1,17,w-5]){
    p.line(x,3,x,h,5.2,.74,brown)
    p.line(x+2,8,x+2,h,2.12,.8,cream)
   }
   p.hatch(39,h-30,31,35,-.77,2.4,.52,1.44)
   p.line(0,h,w,h,6.48,.83,brown)
   roof(p,0,0,w,p.r(55,83))
   if(i%4===0)blooms(p,-27,0,w*.67,128)
   if(i===0||i===6)p.pose(w-48,h,0,()=>{
    p.shape('M-21 0 Q-39 -18 -34 -38H36Q35 -13 22 0Z','#9a6644',1.6)
    p.hatch(-17,-21,11,13,-.7,2,.76)
    for(let a=0;a<32;a++){
      let dx=p.r(-64,64),dy=p.r(-132,-57)
      p.line(p.r(-10,13),-38,dx,dy,2.2,.87,brown,p.r(-18,18))
      p.patch(dx,dy,18,8,.58,gray,p.r(-1,1))
      p.hatch(dx,dy,14,9,-.51,2.5,.73,1,brown)
    }
   })
 })
}
const lamps=[]
function lantern(c,x,y,z,a=0,k=0,lit=false){
 const p=brush(c,1813)
 if(lit)glow(c,x,y+48*z,125*z,'255,153,41',.78)
 lamps[k]??=cache(136,182,(ctx,b)=>{
   b.pose(68,11,0,()=>{
     const shade=k===0?'#813a26':'#854420',mid=k===0?'#c45b34':'#dc9643'
     const d='M-15 1 C-67 11 -76 83 -13 105 L14 105 C77 81 68 11 15 1Z'
     b.shape(d,mid,2,.96,shade)
     b.clip(d,()=>{
       b.patch(8,51,43,53,.83,k?'#fff199':'#faa649')
       b.hatch(-41,66,19,47,-.62,2.1,.68,1.12,shade)
       for(let a=-4;a<=4;a++){
          b.ink('M'+a*3+' 2Q'+a*25+' 57 '+a*3+' 105',1.44,.8,shade)
          b.ink('M'+a*3+' 4Q'+(a*25+3)+' 57 '+a*3+' 104',1.64,.84,'#ffe598')
       }
       for(let i=7;i<107;i+=4)b.line(-65,i,65,i,.87,.4,shade,2.6)
     })
     for(let y of [-6,104]){
       b.shape('M-16 '+y+' h32v8h-32Z',brown,1.4)
       b.line(-12,y+2,13,y+2,1.91,.94,cream)
     }
     for(let j=-5;j<=5;j++)b.line(j*.8,113,j*2+3,155+b.r(-4,4),2.65,.85,mid,2.4)
     b.spot(0,121,6,5,'#f1bf62',.97)
   })
 },2)
 p.pose(x,y,a,()=>lamps[k](c,-68,-11),z)
}
function street(){
 const walls=cache(5720,620,(c,p)=>{
  const {houses,rub}=require('./architecture.cjs')
  houses(p,facade,roof,blooms)

  p.ink('M-5 588 Q3000 572 5760 591 M0 595 L5760 598',2.1,.9,shade)
  p.hatch(1100,590,1100,12,-.53,3,.8,1.22)
 },1.2)
 const paving=cache(8780,205,(c,p)=>{
   c.fillStyle='#d1b895';c.fillRect(0,0,8780,205)
   for(let y=0;y<204;y+=31){
    p.line(0,y,8780,y,1.9,.76,brown)
    for(let x=-160;x<8780;x+=p.r(105,225)){
      p.line(x,y,x-46,y+31,1.46,.66,brown)
      p.hatch(x+51,y+25,58,7,-.45,3.48,.57,1.4,gray)
      p.patch(x+43,y+12,65,9,.3,cream)
    }
   }
   for(let j=0;j<3700;j++){
    const x=p.r(0,8780),y=p.r(8,202)
    p.line(x,y,x+p.r(2,29),y+p.r(-1.7,1.7),p.r(.5,2),.58,gray)
   }
  require('./architecture.cjs').rub(c,'stone',0,0,8780,205,.87)
 },1.25)
 return (c,q)=>{
  flat(c,paper)
  const p=brush(c,743)
  paving(c,-q.track,564)
  walls(c,-q.track*.53,0)
  p.wash('M0 0H1344V756H0Z',paper,.19,1)
  const dx=q.track*.67
  for(let i=Math.floor(dx/936);i<=Math.floor((dx+1344)/936);i++){
    const x=i*936-dx
    p.ink('M'+x+' -32 q468 230 936 0',2.48,.85,brown)
    for(let j=1;j<6;j++){
     if((i*3+j*2)%5===0||i===2&&j===3)continue
     const u=j/6
     lantern(c,x+936*u,-32+460*u*(1-u),.64+.27*sin(i+j),.06*sin(2*q.t+i+j)+.125*q.wind,j%2)
    }
  }
 }
}
module.exports={roof,door,blooms,lantern,street,facade}
