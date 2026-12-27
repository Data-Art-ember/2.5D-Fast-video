// A single sheet for the entire cut. Luminance controls pressure and hatch density.
// Distortions are shorter than the width of the main contour, preserving contact points.
function stock(w,h){
 const n=w*h,grain=new Int8Array(n),pressure=new Int8Array(n),warp=new Int32Array(n)
 let seed=17
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)-.5
 for(let y=0,i=0;y<h;y++){
  let fibre=0
  for(let x=0;x<w;x++,i++){
    const g=rand()+rand()
    fibre=fibre*.86+rand()
    grain[i]=g*22+fibre*5+2*Math.sin(y*.16+x*.041)
    const z=x+y*.73+1.4*Math.sin(.064*y+.012*x)+rand()*2
    pressure[i]=(z%5<1.25?-19:4)+((x*1.33-y+rand()+h)%9<1.04?-11:1)+rand()*8
    if(g>.62&&x>1)warp[i]=-4
    if(g<-.62&&y>0)warp[i]=-w*4
  }
 }
 const out=Buffer.allocUnsafe(n*4)
 return data=>{
   for(let i=0,j=0;i<n;i++,j+=4){
     const j2=j+warp[i],r=data[j2],g=data[j2+1],b=data[j2+2]
     const density=(745-r-g-b)*.0014
     const val=grain[i]+pressure[i]*density
     out[j]=Math.min(255,Math.max(0,r*.95+11+val))
     out[j+1]=Math.min(255,Math.max(0,g*.952+8+val))
     out[j+2]=Math.min(255,Math.max(0,b*.93+9+val))
     out[j+3]=255
   }
   return out
 }
}
module.exports={stock}
