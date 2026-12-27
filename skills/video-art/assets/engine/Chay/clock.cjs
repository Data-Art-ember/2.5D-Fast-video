const path=require('node:path'),{execFileSync}=require('node:child_process')
const root=path.resolve(__dirname,'../../..')
const {pen,layer}=require(root+'/assets/pencil/pen.cjs')
const {curve,clamp,joint,cue}=require(root+'/assets/pencil/motion.cjs')
const {materials}=require('../src/graphite.cjs')
const samples=JSON.parse(execFileSync(process.env.PY||'python3',['-B',__dirname+'/wind.py'],
 {env:{...process.env,PYTHONPATH:root+'/scripts'}}))
const fps=48,W=1344,H=756,ground=674,step=303
const {floor,sin,cos,PI}=Math
function value(t,i){
 const a=t*fps+48,j=floor(a)
 return samples[j][i]+(a-j)*(samples[j+1][i]-samples[j][i])
}
function breeze(t,x=.5,lag=0){
 const u=2+10*Math.max(-.175,Math.min(1.175,x)),i=floor(u)
 return (1-u+i)*value(t-lag,i+2)+(u-i)*value(t-lag,i+3)
}
function clock(t){
 const beat=value(t,0),rhythm=2*PI*beat
 const x=660-35*sin(t*.72)+10*sin(t*1.26)+8*cue(t,7.1,10)
 const y=454+10.35*sin(rhythm-.055)+1.2*sin(PI*beat)
 const track=step*beat-x+660
 const wind=breeze(t,x/W,.05)
 const lean=.009+.023*sin(rhythm-.75)+.025*wind-.038*cue(t,5,5.8)*(1-cue(t,6.8,7.9))
 return {t,x,y,beat,rhythm,track,wind,lean,cloud:value(t,1)}
}
function tool(ctx,seed){return materials(pen(ctx,seed))}
module.exports={root,tool,layer,curve,clamp,joint,cue,clock,breeze,fps,W,H,step,ground}
