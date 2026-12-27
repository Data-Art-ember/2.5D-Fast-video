const {createCanvas,brush,cream,glow}=require('./atelier.cjs')
const {sin,cos}=Math
// Sample real house lighting at mirrored, wind-displaced scan lines.
function ripples(c,t,offset,memo){
 const surf=memo('mirror',()=>createCanvas(2688,460)),s=surf.getContext('2d')
 s.drawImage(c.canvas,0,615,2688,460,0,0,2688,460)
 c.save()
 const p=brush(c,3295)
 for(let j=0;j<111;j++){
   const v=j/111,depth=2*j,dx=sin(12.3*v+1.7*t)*5+sin(j*1.3-t*2.1)*3.1+4*sin(.72*j+t*1.6)
   const sample=455-depth*1.76+6*sin(.74*j+3*t)-8
   c.globalAlpha=(.63-.41*v)*(.84+.12*cos(2.2*j+t))
   c.drawImage(surf,0,sample,2688,5,dx*(1+v),541+depth,1344,2.2)
 }
 c.restore()
 for(let i=0;i<66;i++){
   const y=548+i*2.68+1.8*sin(2*t+.12*i),u=sin(.88*i+1.27*t)
   const x=1163-offset+17*u+26*sin(.23*i)
   p.line(x-i*.61,y,x+9+i*.79,y-1.3,.71+1.6*(.5+.49*sin(i+2*t)),.33+.27*cos(.24*i+1.3*t),cream)
 }
 glow(c,1163-offset,597,95,'244,198,110',.21)
}
function railReflection(p,c,q,draw){
 const edge='M0 662 Q320 656 579 661 Q642 658 781 662L928 660L1293 672V709L983 713L763 708L721 712L632 707L451 713L0 700Z'
 p.wash(edge,'#8b9a9b',.67,1.19)
 p.clip(edge,()=>{
    c.save()
    c.globalAlpha=.26;c.translate(0,1351);c.scale(1,-1);draw();c.restore()
    for(let i=0;i<77;i++){
      const x=(i*327-q.track+12000)%1300,y=662+(19*i)%53
      p.line(x,y,x+p.r(12,84),y+p.r(-1,1),p.r(.53,1.7),.66,cream)
    }
 })
}
module.exports={ripples,railReflection}
