// A film is a stateless timeline in seconds. Reuse all drawing resources in one worker.
const {spawn,execFileSync}=require('node:child_process')
const fs=require('node:fs'),path=require('node:path'),{once}=require('node:events')
process.env.PENCIL_ROOT=path.resolve(__dirname,'..')
const [file,mode,out,...args]=process.argv.slice(2)
const movie=require(path.resolve(file))
const {make,seconds,W=1344,H=756,fps=48}=movie
const frames=Math.round(seconds*fps)
function check(a,b){
 if(!Number.isInteger(a)||!Number.isInteger(b)||a<0||a>=b||b>frames)throw Error('Invalid frame range')
}
async function encode(dest,a,b){
 check(a,b)
 const draw=make()
 const encoder=spawn('ffmpeg',['-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24',
  '-video_size',W+'x'+H,'-framerate',String(fps),'-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p',
  '-c:v','libx264','-crf',process.env.CRF||'17','-preset','fast','-threads','2','-tune','animation',
  '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale',String(fps*1000),
  '-movflags','+faststart',dest],{stdio:['pipe','ignore','inherit']})
 const done=once(encoder,'close')
 try{
   for(let i=a;i<b;i++){
     const frame=draw(i/fps)
     if(frame.length!==W*H*3)throw Error('Expected packed RGB24')
     await new Promise((res,rej)=>encoder.stdin.write(frame,err=>err?rej(err):res()))
   }
 }finally{encoder.stdin.end()}
 if((await done)[0])throw Error('FFmpeg failed')
 console.log('Frames',a,b,'RSS',Math.round(process.memoryUsage().rss/1048576),'MiB')
}
async function film(){
 const start=+(args[0]||0),end=+(args[1]||frames)
 check(start,end)
 if(!out.endsWith('.mp4')||fs.existsSync(out))throw Error('Choose a new .mp4 output')
 const folder=fs.mkdtempSync(path.join(path.dirname(path.resolve(out)),'.pencil-'))
 const stops=movie.cuts?.map(t=>Math.round(t*fps)).filter(i=>i>start&&i<end)||[]
 const points=[start,...stops,end],jobs=[]
 for(let j=1;j<points.length;j++){
    let a=points[j-1]
    while(a<points[j]){
       const b=Math.min(points[j],a+fps*6)
       check(a,b)
       jobs.push({a,b,f:'part'+jobs.length+'.mp4'})
       a=b
    }
 }
 const queue=jobs.slice().sort((a,b)=>b.b-b.a-(a.b-a.a))
 async function worker(){
   while(queue.length){
     const {a,b,f}=queue.shift()
     const proc=spawn(process.execPath,[__filename,file,'encode',path.join(folder,f),String(a),String(b)],{stdio:'inherit'})
     if((await once(proc,'close'))[0]){queue.length=0;throw Error('Failed at frame '+a)}
   }
 }
 const count=Math.max(1,Math.min(4,Number(process.env.JOBS)||4,jobs.length))
 await Promise.all(Array.from({length:count},worker))
 const list=path.join(folder,'cuts.txt')
 fs.writeFileSync(list,jobs.map(({f})=>'file '+f).join('\n')+'\n')
 const dest=path.join(folder,'joined.mp4')
 execFileSync('ffmpeg',['-loglevel','error','-f','concat','-safe','1','-i',list,'-c','copy','-movflags','+faststart',dest])
 const info=JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-of','json',dest])).streams[0]
 if(+info.nb_frames!==end-start||Math.abs(+info.duration-(end-start)/fps)>.006)throw Error('Frame count or duration mismatch')
 fs.renameSync(dest,out)
 fs.rmSync(folder,{recursive:true})
}
async function stills(){
 const draw=make(),sharp=require('sharp')
 fs.mkdirSync(out,{recursive:true})
 for(const v of args){
   const i=Math.round(+v*fps)
   check(i,i+1)
   const frame=draw(i/fps)
   await sharp(frame,{raw:{width:W,height:H,channels:3}}).png().toFile(path.join(out,v+'.png'))
 }
}
const job=mode==='frames'?stills():mode==='encode'?encode(out,+args[0],+args[1]):mode==='film'?film():Promise.reject(Error('Use frames or film'))
job.catch(e=>{console.error(e);process.exitCode=1})
