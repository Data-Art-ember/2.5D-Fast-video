const {brush,at}=require('./brush.cjs')
const {leg,arm}=require('./stride.cjs')
const legs=require('./legs.cjs')
const sleeve=require('./sleeve.cjs')
const {jacket,head}=require('./jacket.cjs')
module.exports=function runner(ctx,q,denim=legs){
 const pair=[leg(q,1),leg(q,0)],p=brush(ctx,422)
 p.pose(q.x,0,0,()=>{
   legs.shadow(ctx,q,pair)
   p.pose(0,q.y-454,0,()=>sleeve(ctx,arm(q,1),q))
   for(const l of pair){
     legs.bare(ctx,l)
     if(l.side===1)denim.seat(ctx,q.y)
     denim.shorts(ctx,l)
   }
   p.pose(0,q.y-454,0,()=>{
     p.pose(-660,0,0,()=>at(p,[660,454],q.lean,()=>{
       jacket(ctx,q)
       head(ctx,q)
     }))
     sleeve(ctx,arm(q,0),q)
   })
 })
}
