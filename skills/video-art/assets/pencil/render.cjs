// node render.cjs key shots | node render.cjs film output.mp4 [start seconds] [end seconds]
const fs=require('node:fs'),path=require('node:path')
const {spawn}=require('node:child_process')
const {once}=require('node:events')
const {createCanvas,ImageData}=require('@napi-rs/canvas')
const {setup}=require('./scene.cjs')
const {stock}=require('./paper.cjs')
const width=1600,height=900,rate=24
const frame=setup(width/1280),grain=stock(width,height)
const render=t=>grain(frame(t).data())
function key(dir){
 fs.mkdirSync(dir,{recursive:true})
 const canvas=createCanvas(width,height)
 const ctx=canvas.getContext('2d')
 const times=[6.5,8,14,20,24,31.5,33.5,37.7]
 times.forEach((t,i)=>{
   ctx.putImageData(new ImageData(new Uint8ClampedArray(render(t)),width,height),0,0)
   fs.writeFileSync(path.join(dir,String(i+1).padStart(2,'0')+'.jpg'),canvas.toBuffer('image/jpeg',95))
 })
}
async function film(file,a,b){
 if(!(a>=0&&a<b&&b<=40))throw Error('Time must be within 0–40 seconds')
 const proc=spawn('ffmpeg',['-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s',width+'x'+height,'-framerate',String(rate),'-i','pipe:0','-an','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',file],{stdio:['pipe','ignore','inherit']})
 const done=once(proc,'close')
 proc.stdin.on('error',err=>{if(err.code!=='EPIPE')throw err})
 for(let n=Math.round(a*rate);n<Math.round(b*rate);n++){
    if(proc.stdin.destroyed)break
    const rgba=render(n/rate)
    await new Promise((resolve,reject)=>proc.stdin.write(rgba,err=>err?reject(err):resolve()))
    if(n%120===0)console.error('Rendered frame',n)
 }
 proc.stdin.end()
 const [code]=await done
 if(code)throw Error('FFmpeg failed, exit '+code)
}
const [mode,dest,from,to]=process.argv.slice(2)
if(mode==='key'&&dest)key(dest)
else if(mode==='film'&&dest)film(dest,Number(from??0),Number(to??40)).catch(e=>{console.error(e.message);process.exitCode=1})
else throw Error('Choose key DIRECTORY or film FILE.mp4 [start] [end]')
