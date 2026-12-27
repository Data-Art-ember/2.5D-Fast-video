const {E,createCanvas,brush,useMemo,cue,W,H}=require('./src/atelier.cjs')
const cuts=[0,4,8,11,17,20,24,30,34,37,42,48]
function make(){
 const canvas=createCanvas(W*2,H*2),c=canvas.getContext('2d')
 c.scale(2,2); c.imageSmoothingEnabled=true;c.imageSmoothingQuality='low'
 const paper=require('./src/finish.cjs').makePaper()
 const pen=require(E+'quick/groups.cjs')(c)
 const memo=useMemo()
 return time=>{
  const idx=cuts.findLastIndex(v=>v<=time),t=time-cuts[idx]
  c.save()
  c.fillStyle='#f6ead5';c.fillRect(0,0,W,H)
  switch(idx){
   case 0: memo('desk',require('./src/sketchbook.cjs').desk)(c,t);break
   case 1: case 7: require('./src/touch.cjs').encounter(c,t,idx===7,memo,pen);break
   case 2: memo('cat',require('./src/cat.cjs').catWindow)(c,t);break
   case 3: case 4: case 5: case 6: require('./src/chase.cjs').chase(c,time,idx,memo,pen);break
   case 8: case 9: require('./src/water.cjs').water(c,time,memo);break
   case 10: case 11: require('./src/night.cjs').ending(c,time-42,memo);break
  }
  // A single lantern crosses both shots. It masks the cut at 11 seconds.
  if(Math.abs(time-11)<.65){
    require('./src/oldtown.cjs').lantern(c,624-2690*(time-11),-446,16,-.057)
  }
  c.restore()
  return paper(canvas,cue(time,35.9,37.16))
 }
}
module.exports={make,seconds:52,cuts,...require('./src/finish.cjs').spec}
