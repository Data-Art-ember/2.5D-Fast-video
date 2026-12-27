// Cache expensive drawn layers. Each worker owns its own surfaces.
const {createCanvas}=require('@napi-rs/canvas')
const {brush}=require('./engine/Chay/brush.cjs')
function cache(w,h,draw,z=1.5){
 const a=createCanvas(Math.ceil(z*w),Math.ceil(z*h))
 const c=a.getContext('2d');c.scale(z,z)
 draw(c,brush(c,1839))
 return (ctx,x=0,y=0,width=w,height=h)=>ctx.drawImage(a,x,y,width,height)
}
function useMemo(){
 const items=new Map()
 return (id,make)=>{if(!items.has(id))items.set(id,make());return items.get(id)}
}
module.exports={cache,useMemo}
