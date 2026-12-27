// Same seeded Synth-6K stock as the still. Keep the paper fixed while the pigment moves.
const {execFileSync}=require('node:child_process')
const path=require('node:path')
const {W,H}=require('../../src/stock.cjs')
const stride=W*2*4
const clamp=x=>Math.min(255,Math.max(0,x))
function grain(){
  const texture=execFileSync(process.env.PY||'python3',['-B',path.join(__dirname,'../../src/fibres.py')],{maxBuffer:8*1024*1024})
  if(texture.length!==4*W*H)throw Error('Missing paper texture')
  const offsets=new Int16Array(W*H), fields=new Float32Array(6*W*H)
  let seed=45
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)-.5
  for(let y=0,i=0,j=0;y<H;y++)for(let x=0;x<W;x++,i++){
    const index=4*W*y+2*x
    const g=(texture[index]+texture[index+1]+texture[index+2*W]+texture[index+2*W+1]-512)/148
    const high=rand()+rand()+rand()
    const smooth=(texture[2*W*(y>>1)+(x>>1)]-128)/40
    if(x>1&&x<W-2&&y>1&&y<H-2){
      const dx=Math.round((texture[index+2]-128)*.009+rand()*.47)
      const dy=Math.round((texture[index+4*W]-128)*.009+rand()*.47)
      offsets[i]=dx*4+dy*stride
    }
    fields[j++]=Math.max(0,Math.min(1,Math.max(473-x,x-820,183-y,y-678)/12))
    fields[j++]=g*.44+high*1.12+smooth*.103
    fields[j++]=Math.max(0,g-1)
    fields[j++]=smooth*1.12
    fields[j++]=Math.min(1,Math.max(0,Math.min(x,y,W-x,H-y)+3*g)/23)*(1+.024*g)
    fields[j++]=rand()*2
  }
  return {offsets,fields}
}
module.exports=function paper(){
  const {offsets,fields}=grain()
  return (canvas,night=null)=>{
    const red=246-night*222,green=234-night*201,blueEdge=213-night*166
    if(canvas.width!==2*W||canvas.height!==2*H)throw Error('Expected a 2x drawing surface')
    const p=canvas.data(),buf=Buffer.allocUnsafe(W*H*3)
    for(let y=0,i=0,j=0,z=0;y<H;y++){
      const amber=Math.min(1,Math.max(0,(y-518)/110))
      for(let x=0,a=y*2*stride;x<W;x++,i++,a+=8){
        const b=a+stride
        let R=(p[a]+p[a+4]+p[b]+p[b+4])*.25
        let G=(p[a+1]+p[a+5]+p[b+1]+p[b+5])*.25
        let B=(p[a+2]+p[a+6]+p[b+2]+p[b+6])*.25
        // On the 2x canvas a full sample moves half a pixel. Match the original third-pixel displacement.
        if(offsets[i]){
          const c=a+offsets[i],d=c+stride
          R=(2*R+p[c]+p[c+4]+p[d]+p[d+4])/6
          G=(2*G+p[c+1]+p[c+5]+p[d+1]+p[d+5])/6
          B=(2*B+p[c+2]+p[c+6]+p[d+2]+p[d+6])/6
        }
        const sepia=fields[j++],k=fields[j++],crest=fields[j++],smooth=fields[j++],wet=fields[j++],blue=fields[j++]
        const neutral=night!==null?0:sepia===1?1:Math.max(sepia,Math.min(1,(46-R+B)/17,(25-R+G)/11,(G-42)/43,(R-G+1)/9))
        R+=.74*neutral*(G+11.9+2*amber-R)
        B+=.65*neutral*(G-20.6-2.4*amber-B)
        const dark=1-G/255,pigment=Math.min(1,dark*3.5)
        const light=k*(3.92+pigment*(3.42+neutral*1.56))+crest*dark*6+smooth*pigment
        buf[z++]=clamp(red-(red-R)*wet+light)
        buf[z++]=clamp(green-(green-G)*wet+light*1.12)
        buf[z++]=clamp(blueEdge-(blueEdge-B)*wet+light*1.39+blue)
      }
    }
    return buf
  }
}
