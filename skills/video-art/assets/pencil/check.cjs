// Deterministic model checks for this particular short. No image classification here.
const assert=require('node:assert/strict')
const {body,shot,paper}=require('./motion.cjs')
const fps=24
let previous=null,contacts=0,maxSlip=0,landing=0,flightFrames=0
const counts=Array(7).fill(0),beats=[]
for(let n=0;n<40*fps;n++){
 const t=n/fps,b=body(t),cam=shot(t),plane=paper(t,b,cam)
 counts[cam.shot]++
 if(cam.insert){previous=null;continue}
 if(t<28.2)beats.push([cam.shot,b.step])
 const stance=b.legs.map(l=>l.h<1e-6?l.x+cam.distance:null)
 if(!stance.some(v=>v!==null)){
   assert.ok(b.run,'flight phase while walking at '+t)
   flightFrames++
 }
 if(previous&&previous.id===cam.shot)stance.forEach((v,j)=>{
    if(v===null||previous.stance[j]===null)return
    maxSlip=Math.max(maxSlip,Math.abs(v-previous.stance[j]));contacts++
 })
 previous={id:cam.shot,stance}
 for(const l of b.legs){
   assert(l.knee.every(Number.isFinite))
   assert(Math.abs(l.y+l.h+19-b.hips)<1e-6)
 }
 for(const a of b.arms)assert([...a.shoulder,...a.hinge,...a.end,a.roll].every(Number.isFinite))
 if(t>=31.34&&t<33){
   const [x,y]=b.arms[0].end
   assert(plane&&plane.dock>.999)
   assert(Math.abs(plane.x-(cam.x+(x+24)*cam.s))<.01)
   assert(Math.abs(plane.y-(cam.floor+(y-b.hips-8)*cam.s))<.01)
   landing++
 }
}
assert.deepEqual(counts,[168,72,192,96,96,168,168])
assert(maxSlip<.01&&contacts>400&&flightFrames>40&&landing>=36)
console.log(JSON.stringify({counts,contacts,maxSlip,flightFrames,landing,...(process.argv.includes('--beats')?{beats}:{})}))
