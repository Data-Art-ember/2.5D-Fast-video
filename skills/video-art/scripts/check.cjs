// An offline smoke test for the selector and reusable media primitives.
const {execFileSync}=require('node:child_process')
const assert=require('node:assert/strict')
const {createCanvas}=require('@napi-rs/canvas')
const {medium}=require('../assets/medium.cjs')
const {cache,useMemo}=require('../assets/layers.cjs')
const memo=useMemo()
const results=new Set()
for(let id=1;id<=8;id++){
 const dir=__dirname+'/style.py'
 const load=k=>JSON.parse(execFileSync(process.env.PY||'python3',[dir,k]))
 const files=['A','B'].map(type=>load(id+type))
 assert.equal(files[0].fallback,false)
 assert.equal(files[1].fallback,id===8)
 for(const f of files)results.add(f.sample)
 const c=createCanvas(176,108).getContext('2d')
 const get=()=>memo(id,()=>cache(176,108,(ctx)=>{
   const kit=medium(ctx,files[0])
   const d='M27 64 Q51 19 103 41 L153 68 Q62 99 27 64Z'
   kit.stock(176,108);kit.guide(27,64,153,68);kit.value(d,kit.accent)
   kit.edge(d);kit.shade(76,61,40,17)
 },1))
 assert.equal(get(),get())
 get()(c)
 const {data}=c.getImageData(0,0,176,108)
 let marks=0
 for(let i=0;i<data.length;i+=4){
   if(Math.abs(data[i]-data[0])>16)marks++
 }
 assert(marks>64)
 console.log(id,files[1].sample_id,marks)
}
assert.equal(results.size,15)
