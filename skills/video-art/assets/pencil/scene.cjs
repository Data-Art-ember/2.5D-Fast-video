const {layer,pen}=require('./pen.cjs')
const {createCanvas}=require('@napi-rs/canvas')
const {body,shot,paper,cue}=require('./motion.cjs')
const {sampan,string,glints,swifts,flight,petals}=require('./air.cjs')
const figure=require('./figure.cjs')
const {sin,cos}=Math
function ground(p){
 const {ctx:c,r}=p
 c.fillStyle='#e9d4b1';c.fillRect(0,0,1536,256)
 for(let i=0;i<5;i++){
   let y=[0,29,66,114,174,256][i],h=[29,37,48,60,82][i]
   p.line(0,y,1536,y,'#87705991',1.4)
   p.line(0,y+2,1536,y+2,'#fff4d7ba',1.6)
   for(let j=0;j<8;j++){
     const x=(j+(i%2)*.48)*192
     p.line(x,y,x-31,y+h,'#98795383',1.4)
     p.line(x+2,y,x-29,y+h,'#fff5d7b5',1.8)
   }
 }
 for(let i=0;i<2400;i++){
   let x=r(0,1500),y=r(0,242)
   p.line(x,y,x+r(0,14),y+r(-2,1),i%4===0?'#6e50353b':'#fffbda88',r(.4,1.4))
 }
 for(let i=0;i<44;i++){
   let x=r(0,1500),y=r(0,201)
   p.pose(x,y,r(-.6,.6),()=>p.oval(0,0,r(2,5),r(1,2.5),i%2?'#d27456aa':'#9162378a'))
 }
}
function quay(p,cam){
 const {floor,s,x,distance,river}=cam
 const shadow=river?'#724d2945':'#684f3138'
 const y=river?570:528
 const offset=x-distance*s
 for(let i=Math.floor(-offset/(1536*s));i*1536*s+offset<1280;i++){
   p.ctx.drawImage(this.road,offset+i*1536*s,y,1536*s+.4,256*s)
 }
 p.poly([[0,y],[1280,y],[1280,y+8],[0,y+12]],'#795c363c')
 if(!river){
   for(let i=0;i<14;i++){
     let a= ((i*137-134+distance)*s)%1900
     p.poly([[1180-a,y],[1280-a,y],[1370-a,y+52],[1265-a,y+55]],'#614d3d0c')
   }
 }
 p.oval(x-48*s,floor-1,153*s,9*s,shadow)
}
function title(p,t){
 let c=p.ctx
 c.save()
 c.globalAlpha=cue(t,34.62,35.94)
 c.fillStyle='#583528';c.textAlign='center';c.textBaseline='middle'
 c.font='italic 108px Georgia, "Times New Roman", serif'
 c.fillText('Thư gửi gió',838,155,690)
 c.globalAlpha=cue(t,35.38,36.4)
 c.font='small-caps 25px Georgia, serif'
 c.fillText('H Ộ I   A N',844,244)
 c.restore()
}
function setup(scale){
 const cache={}
 const W=Math.round(1280*scale),H=Math.round(720*scale)
 function frame(t){
  const a=body(t),cam=shot(t),plane=paper(t,a,cam)
  const {x,floor,s,shot:k,distance}=cam
  const canvas=createCanvas(W,H),ctx=canvas.getContext('2d')
  ctx.scale(scale,scale)
  ctx.fillStyle='#ffefcd';ctx.fillRect(0,0,1280,720)
  const p=pen(ctx,191+Math.floor(t*8))
  // The camera settles with the walker, then follows the plane into her hand.
  if(k===5){
    const u=cue(t,29.15,31.55),zoom=1+.86*u
    ctx.translate(640,360)
    ctx.scale(zoom,zoom)
    ctx.translate(-640-30*u,-360+121*u)
  }
  cache.road??=layer(1536,256,scale,ground)
  if(cam.river){
    cache.bank??=layer(3200,570,scale,require('./song.cjs'))
    if(k===4){
      const r=1.85+.1*cue(t,22,26)
      ctx.drawImage(cache.bank,-860-(t-22)*39,635-r*453,3200*r,570*r)
      p.pose(-860-(t-22)*39,635-r*453,0,()=>glints(p,t),r)
      sampan(p,336+50*(t-22),600,1.96,t,a.wind)
    }else{
      const offset=k===3?28+(t-18)*52:k===5?222+distance*.21:33
      ctx.drawImage(cache.bank,-offset,0,3200,571)
      glints(p,t)
      if(k!==6)swifts(p,t)
      if(k===3)sampan(p,1101-81*(t-18),502,1.13,t,a.wind)
      if(k===5)sampan(p,708-49*(t-26),481,.84,t,a.wind)
      if(k===6)sampan(p,1142-26*(t-33),502,1.08,t,a.wind)
      quay.call(cache,p,cam)
    }
  }else{
    cache.street??=layer(3840,540,scale,require('./pho.cjs'))
    ctx.save()
    ctx.globalAlpha=k===1?.43:.69
    const scroll=k===2?distance*.49:distance*.52
    if(k===1)ctx.drawImage(cache.street,-2833-(t-7)*179,-237,3840*2.28,540*2.28)
    else ctx.drawImage(cache.street,-scroll,0,3840,540)
    ctx.restore()
    if(k!==1){
     quay.call(cache,p,cam)
     string(p,scroll,t,a.wind)
    }
  }
  if(!cam.insert){
    for(const l of a.legs){
      const size=1-.8*cue(l.h,0,80)
      p.oval(x+(l.x+9)*s,floor,32*s*size,3.2*s*size,l.h>6?'#65412b28':'#49301eb5')
    }
    p.pose(x,floor-s*a.hips,0,()=>figure(p,a),s)
  }
  flight(p,plane,t)
  petals(p,t,a.wind)
  if(k===6)title(p,t)
  return canvas
 }
 return frame
}
module.exports={setup}
