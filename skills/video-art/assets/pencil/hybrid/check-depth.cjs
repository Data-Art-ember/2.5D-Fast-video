// Check the projected trajectory and lock a ground-space point on the sole between frames.
const {crossing}=require('./crossing.cjs')
const poses=require('./motion.cjs').bakeAll(2)
const sole=require('./sole.cjs')
const {round,abs,hypot,max,min}=Math
const tests=[],keys=[],contacts=[]
function screen(a,[x,y]){return [a.px+a.k*x,a.py+a.k*(y-674)]}
function track(a){
 const box=[(a.px-a.k*115)/1920,(a.py-a.k*201)/1080,
            (a.px+a.k*115)/1920,(a.py+a.k*36)/1080]
 return [a.t,box.map(v=>+v.toFixed(6))]
}
let prev,prevVisible,finish
for(let i=800;i<=950;i++){
  const a=crossing(poses[i]);if(!a)continue
  if(a.t>18.22&&i%4===0)keys.push(track(a))
  if(a.t>=18.25 && prev){
     if(a.k>prev.k||prev.py<a.py||prev.px>a.px)throw Error('Reversal frame '+i)
  }
  if(a.t<19.82)finish=a
  for(const leg of a.legs){
    if(!prev)continue
    const last=prev.legs[leg.side]
    if(leg.spin===1&&last.spin===1&&last.on&&leg.on&&last.plant===leg.plant){
      const v=sole((leg.angle+last.angle)/2).pin
      const [x,y]=screen(a,leg.shoe(...v)),[px,py]=screen(prev,last.shoe(...v))
      contacts.push([+hypot(x-px,y-py).toFixed(5),i,leg.side])
    }
  }
  if([799,810,840,857,870,876,888,906,921,934,948].includes(i)){
     const pos=[a.t,a.px,a.py,a.k].map(v=>+v.toFixed(3))
     tests.push(pos)
  }
  prev=a
}
const peak=contacts.sort((a,b)=>b[0]-a[0])[0]
const upright={lookStart:16.65,fullTurn:18.31,firstTouch:18.50}
const report={upright,tests,projectedContactPairs:contacts.length,peakSlipPxFrameSide:peak,track:keys}
console.log(JSON.stringify(report,null,2))
if(peak[0]>.5||finish.py>780||abs(finish.px-961)>50||finish.k>.5)process.exitCode=1
