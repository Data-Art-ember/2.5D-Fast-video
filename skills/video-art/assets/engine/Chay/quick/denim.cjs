// The three denim pieces are rigid in hip space. Their transforms still follow the rig at 48 fps.
const {createCanvas}=require('@napi-rs/canvas')
const legs=require('../legs.cjs')
function piece(paint){
  const tile=createCanvas(336,336)
  const ctx=tile.getContext('2d')
  ctx.scale(3,3)
  ctx.translate(56,46)
  paint(ctx)
  return (target,x,y,angle)=>{
    target.save()
    target.translate(x,y)
    target.rotate(angle)
    target.drawImage(tile,-56,-46,112,112)
    target.restore()
  }
}
module.exports=function denim(){
  const seat=piece(ctx=>legs.seat(ctx,0))
  const cuffs=[0,1].map(side=>piece(ctx=>legs.shorts(ctx,{hip:[0,0],knee:[0,99],side})))
  return {
    seat:(ctx,y)=>seat(ctx,0,y,0),
    shorts(ctx,{hip:[x,y],knee:[kx,ky],side}){
      cuffs[side](ctx,x,y,-.85*Math.atan2(kx-x,ky-y))
    }
  }
}
