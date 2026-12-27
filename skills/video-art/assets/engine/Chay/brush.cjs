// Bind randomness to the stroke number, so changes in path length never re-seed its neighbours.
const {Path2D}=require('@napi-rs/canvas')
const {tool}=require('./clock.cjs')
const {hypot,atan2}=Math
const pair=/(-?(?:\d+\.)?\d+(?:e[-+]?\d+)?)[ ,]+(-?(?:\d+\.)?\d+(?:e[-+]?\d+)?)/gi
function bend(d,warp){
 const str=typeof d==='string'?new Path2D(d).toSVGString():d.toSVGString()
 return str.replace(pair,(_,x,y)=>warp(+x,+y).join(' '))
}
function brush(ctx,seed,warp){
 const p=tool(ctx,seed)
 let id=seed
 for(const method of ['ink','shape','clip','wash','fill','patch','spot','hatch','line']){
   p[method]=(...a)=>{
     if(warp){
       if(typeof a[0]!=='number')a[0]=bend(a[0],warp)
       else{
          const [x,y]=warp(a[0],a[1])
          a[0]=x;a[1]=y
          if(method==='line')[a[2],a[3]]=warp(a[2],a[3])
       }
     }
     id=(id+2654435761)>>>0
     return tool(ctx,id)[method](...a)
   }
 }
 return p
}
// A tool for drawing in a bone's local coordinates. Positive y follows the bone.
function along(p,a,b,fn){
 const x=b[0]-a[0],y=b[1]-a[1]
 p.pose(...a,-atan2(x,y),()=>fn(hypot(x,y)))
}
function at(p,center,angle,fn){
 p.pose(...center,angle,()=>p.pose(-center[0],-center[1],0,fn))
}
module.exports={along,at,brush}
