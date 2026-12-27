// Side view poses in rig coordinates. Ground=674, +Y down. The 13th joint follows the world path.
const {bakeAll}=require('./motion.cjs')
function flatten(q){
 const legs=q.legs.flatMap(l=>[l.hip,l.knee,l.ankle])
 const arms=q.arms.flatMap(l=>[l.shoulder,l.elbow,l.wrist].map(([x,y])=>[x,y+q.y-454]))
 return [...legs,...arms,[q.px+q.camera,674]]
}
function bind(original,points){
 if(!points)return original
 if(points.length!==13||!points.every(a=>a.length===2&&a.every(Number.isFinite))){
    throw Error('Expected 13 finite drawing anchors')
 }
 const q={...original}
 q.y=(points[0][1]+points[3][1])/2
 const angle=([x,y],[u,v])=>Math.atan2(u-x,v-y)
 q.legs=original.legs.map((l,i)=>{
    const [hip,knee,ankle]=points.slice(3*i,3*i+3)
    return {...l,hip,knee,ankle}
 })
 q.arms=original.arms.map((a,i)=>{
    const [shoulder,elbow,wrist]=points.slice(6+3*i,9+3*i).map(([x,y])=>[x,y+454-q.y])
    const upper=angle(shoulder,elbow),lower=angle(elbow,wrist)
    return {...a,shoulder,elbow,wrist,upper,lower,hand:lower,swing:Math.sin(upper)}
 })
 return q
}
if(require.main===module){
 const [s,first,count]=process.argv.slice(2).map(Number)
 const poses=bakeAll(s)
 console.log(JSON.stringify(Array.from({length:count},(_,i)=>{
    const q=poses[first+i]
    if(!q)throw Error('Requested interval outside the calibrated performance')
    return {beat:q.beat,points:flatten(q)}
 })))
}
module.exports={flatten,bind}
