// Ivory stock. The small-scale relief breaks up the edge of individual strokes.
// Pigment settles unevenly on the raised fibres. Dark graphite picks up a little sheen.
const {execFileSync}=require('node:child_process')
const path=require('node:path')
const sharp=require('sharp')
const W=1344,H=756,S=3
const clamp=x=>Math.min(255,Math.max(0,x))
function stock(){
 const texture=execFileSync(process.env.PY||'python3',['-B',path.join(__dirname,'fibres.py')],{maxBuffer:8*1024*1024})
 if(texture.length!==4*W*H)throw Error('Missing texture')
 return canvas=>{
 const pixels=canvas.data(),buf=Buffer.allocUnsafe(W*H*3)
 const stride=W*S*4
 let s=45
 const rand=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296)-.5
 for(let y=0,j=0;y<H;y++){
   for(let x=0;x<W;x++,j+=3){
     const index=4*W*y+2*x
     const g=(texture[index]+texture[index+1]+texture[index+2*W]+texture[index+2*W+1]-512)/148
     const high=rand()+rand()+rand()
     const smooth=(texture[2*W*(y>>1)+(x>>1)]-128)/40
     const k=g*.44+high*1.12+smooth*.103
     let offset=y*S*stride+x*S*4
     if(x>1&&x<W-2&&y>1&&y<H-2){
       offset+=Math.round((texture[index+2]-128)*.009+rand()*.47)*4
       offset+=Math.round((texture[index+stride/3]-128)*.009+rand()*.47)*stride
     }
     let R=0,G=0,B=0
     for(let row=offset;row<offset+3*stride;row+=stride){
        for(let i=row;i<row+12;i+=4){R+=pixels[i];G+=pixels[i+1];B+=pixels[i+2]}
     }
     R/=9;G/=9;B/=9
     // Put the broad, lightly coloured washes back on the same warm paper.
     // Retain the full pigments in the skin, denim and ochre fabric.
     const sepia=Math.max(0,Math.min(1,Math.max(473-x,x-820,183-y,y-678)/12))
     const neutral=Math.max(sepia,Math.min(1,(46-R+B)/17,(25-R+G)/11,(G-42)/43,(R-G+1)/9))
     const amber=Math.min(1,Math.max(0,(y-518)/110))
     R+=.74*neutral*(G+11.9+2*amber-R)
     B+=.65*neutral*(G-20.6-2.4*amber-B)
     const dark=1-G/255, pigment=Math.min(1,dark*3.5)
     const light=k*(3.92+pigment*(3.42+neutral*1.56))+Math.max(0,g-1)*dark*6+smooth*1.12*pigment
     const fade=Math.min(1,Math.max(0,Math.min(x,y,W-x,H-y)+3*g)/23)
     const wet=fade*(1+.024*g)
     buf[j]=clamp(246-(246-R)*wet+light)
     buf[j+1]=clamp(234-(234-G)*wet+light*1.12)
     buf[j+2]=clamp(213-(213-B)*wet+light*1.39+rand()*2)
   }
 }
 return buf
 }
}
function print(canvas,filename){
 const buf=stock()(canvas)
 return sharp(buf,{raw:{width:W,height:H,channels:3}}).png({compressionLevel:8}).toFile(filename)
}
module.exports={W,H,S,print,stock}
