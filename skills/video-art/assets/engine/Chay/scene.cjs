const {createCanvas}=require('@napi-rs/canvas')
const {clock,W,H}=require('./clock.cjs')
const {stock}=require('../src/stock.cjs')
const {panorama}=require('./panorama.cjs')
const {field}=require('./reeds.cjs')
const runner=require('./runner.cjs')
// A short horizontal shutter on the closest foliage. The subject stays in focus.
function exposure(paint,top,scale,taps){
 const strip=createCanvas(W*scale,(H-top)*scale)
 const s=strip.getContext('2d')
 s.scale(scale,scale);s.translate(0,-top)
 return (ctx,q)=>{
    s.clearRect(0,top,W,H-top)
    paint(s,q)
    ctx.save()
    for(const [x,k] of taps){
       ctx.globalAlpha=k
       ctx.drawImage(strip,x,top,W,H-top)
    }
    ctx.restore()
 }
}
function scene(fast=false){
 const scale=fast?2:3
 const canvas=createCanvas(scale*W,scale*H)
 const ctx=canvas.getContext('2d')
 ctx.scale(scale,scale)
 ctx.imageSmoothingEnabled=true
 ctx.imageSmoothingQuality='low'
 const environment=panorama()
 // Align only shutter samples with the 2x surface. Camera, stems and foot positions stay continuous.
 const bank=exposure(field(),254,2,fast?[[-1,.28],[1,.34],[0,.59]]:[[-.93,.28],[.96,.34],[0,.59]])
 const front=exposure(field(true),581,2,fast?
   [[-3.5,.19],[3.5,.21],[-1.5,.31],[1.5,.34],[0,.47]]:
   [[-3.33,.19],[3.27,.21],[-1.61,.31],[1.64,.34],[0,.47]])
 const paper=fast?require('./quick/paper.cjs')():stock()
 const pen=fast?require('./quick/groups.cjs')(ctx):ctx
 const denim=fast?require('./quick/denim.cjs')():undefined
 return t=>{
    const q=clock(t)
    environment(ctx,q)
    bank(ctx,q)
    runner(pen,q,denim)
    front(ctx,q)
    return paper(canvas)
 }
}
module.exports=scene
module.exports.exposure=exposure
