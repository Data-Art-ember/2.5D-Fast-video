const {E,createCanvas}=require('./atelier.cjs')
const {execFileSync}=require('node:child_process')
const draft=process.env.DRAFT==='yes'
const spec=draft?{W:672,H:378,fps:12}:{W:1920,H:1080,fps:48}
function makePaper(){
 const {W,H}=spec,s=createCanvas(W,H),c=s.getContext('2d')
 c.imageSmoothingQuality='high'
 const field=execFileSync(process.env.PY||'python3',['-B',E+'../src/fibres.py'],{maxBuffer:8200000})
 const grain=new Float32Array(W*H)
 let r=623
 for(let i=0;i<grain.length;i++){
   r=(Math.imul(r,1664525)+1013904223)>>>0
   const j=Math.floor(i/W*1512/H)*2688+Math.floor(i%W*2688/W)
   grain[i]=(field[j]-128)*.131+((r>>>8)/16777216-.5)*11
 }
 return (canvas,night)=>{
   c.drawImage(canvas,0,0,W,H)
   const src=s.data(),dst=Buffer.allocUnsafe(W*H*3)
   for(let i=0,j=0;i<grain.length;i++,j+=4){
     const g=grain[i]*(.67+.41*(1-src[j+1]/255))
     for(let k=0;k<3;k++)dst[3*i+k]=Math.max(0,Math.min(255,src[j+k]+g+.5))
   }
   return dst
 }
}
module.exports={spec,makePaper}
