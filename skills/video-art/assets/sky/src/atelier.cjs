const {createCanvas,Path2D}=require('@napi-rs/canvas')
const path=require('path')
const root=process.env.PENCIL_ROOT||path.resolve(__dirname,'../../..')
const E=root+'/assets/engine/Chay/'
const {brush}=require(E+'brush.cjs')
const {clock,cue,curve,W,H}=require(E+'clock.cjs')
const {sin,cos,PI}=Math
const day=require('../proof/1B.json').recipe, night=require('../proof/6A.json').recipe
const paper=day.paper,ink=day.ink,red='#d33928',cream='#fff2cd'
const {cache,useMemo}=require(root+'/assets/layers.cjs')
function flat(c,color){c.fillStyle=color;c.fillRect(-1,-1,W+2,H+2)}
function mix(a,b,t){return a.map((v,i)=>Math.round(v+(b[i]-v)*t)).join(',')}
function glow(c,x,y,r,col,opacity){
 const g=c.createRadialGradient(x,y,0,x,y,r)
 g.addColorStop(0,'rgba('+col+','+opacity+')')
 g.addColorStop(.4,'rgba('+col+','+opacity*.44+')')
 g.addColorStop(1,'rgba('+col+',0)')
 c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)
}
function star(p,x,y,a,col=cream){
 p.pose(x,y,0,()=>p.fill('M0 -1 Q.10 -.10 .75 0 Q.09 .07 0 1 Q-.1 .09 -.75 0 Q-.14 -.13 0 -1',col),a)
}
function sparkle(p,t,x,y,k=1){
 for(let j=0;j<8;j++){
   const a=j*PI/4+.18,l=13+67*t
   if(t>0&&t<1)star(p,x+cos(a)*l*k,y+sin(a)*l*k,Math.sin(t*PI)*(j%2?6:12)*k,j%2?'#e67734':'#fffdf2')
 }
}
module.exports={E,brush,clock,cue,curve,W,H,createCanvas,Path2D,cache,flat,glow,mix,star,sparkle,useMemo,paper,ink,red,cream,day,night}
