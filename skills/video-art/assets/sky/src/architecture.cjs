const {cream,ink,brush}=require('./atelier.cjs')
const {sin,cos,PI}=Math
const gold='#ac7c42'
function rub(ctx,type,x,y,w,h,opacity){
 const surface=images[type]
 if(!surface)return // The public study omits the optional local material maps.
 ctx.save();ctx.globalCompositeOperation='overlay';ctx.globalAlpha=opacity
 ctx.drawImage(surface,x,y,w,h)
 ctx.restore()
}
const images={}
for(const k of ['lime','stone']){
 const file=__dirname+'/../proof/'+k+'.png'
 if(!require('fs').existsSync(file))continue
 const buf=require('fs').readFileSync(file)
 const {createCanvas,ImageData}=require('@napi-rs/canvas')
 const raw=require('child_process').execFileSync('ffmpeg',['-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgba','pipe:1'],{input:buf,maxBuffer:6400000})
 const w=buf.readUInt32BE(16),h=buf.readUInt32BE(20)
 const c=createCanvas(w,h)
 c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(raw),w,h),0,0)
 images[k]=c
}
function bicycle(p,x,y){
 p.pose(x,y,0,()=>{
  p.hatch(6,0,117,9,-.3,2.7,.58)
  for(const h of [-59,60]){
    p.oval(h,-39,39,39,null,ink,4)
    p.oval(h,-39,36,36,null,'#f5d5a5',1.3)
    for(let i=0;i<20;i++)p.line(h,-39,h+36*cos(i*.314),-39+36*sin(i*.314),.86,.63,ink)
  }
  p.ink('M-59 -39L-22 -89 L-6 -39H-59 M-6 -39L42 -88L-24 -86 M60 -39L31 -114L17 -124M-24 -84L-31 -103',4.3,.94,ink)
  p.ink('M-59 -39L-24 -88L-5 -40L41 -87L-24 -86 M58 -39L30 -115',1.82,.86,'#879b88')
  p.ink('M-44 -105Q-28 -100 -15 -104 M7 -126L23 -122 M-95 -87L-39 -87',4.8)
  p.oval(-6,-40,12,12,null,ink,2.3)
  p.shape('M37 -109H92L84 -83H46Z','#af8154',1.7)
  for(let i=0;i<12;i++)p.line(39+i*4,-108,46+i*3,-84,1.31,.84)
  for(let i=0;i<24;i++)p.patch(p.r(40,93),p.r(-123,-108),7,6,.78,i%3?'#bb543a':'#7c703b')
 })
}
function arbor(p,x,y,z,night=false){
 const wood=night?'#131b28':'#635041',leaves=night?'#222634':'#797246'
 p.pose(x,y,0,()=>{
  p.shape('M-38 1Q-7 -5 -16 -93L-29 -174L-98 -263L-132 -355L-82 -278L-23 -232L6 -346L-5 -193L54 -243L114 -350L74 -229L7 -153Q-2 -24 32 3Z',wood,1.36,.85,night?'#c99b66':ink)
  for(let i=0;i<18;i++)p.line(p.r(-17,6),-5,p.r(-26,-3),-183,p.r(.73,1.86),.48,gold,9)
  for(let i=0;i<33;i++){
    let a=i*2.4,d=178*Math.sqrt(i/33),X=cos(a)*d,Y=-337+sin(a)*d*.52
    p.ink('M-13 -199Q'+X*.61+' '+(Y+39)+' '+X+' '+Y,3,.73,wood)
    p.patch(X,Y,74,54,.92,leaves)
    for(let j=0;j<43;j++){
      const u=X+p.r(-56,56),v=Y+p.r(-44,39),s=p.r(-1,1)
      p.pose(u,v,s,()=>{
       p.fill('M0 0 Q-10 -8 -20 -2Q-8 6 0 0Z',j%3?leaves:wood,.87)
       p.line(-21,-2,0,0,1.56,p.r(.2,.79),j%2?gold:cream,-6)
      })
    }
  }
 },z)
}
function alley(p,w,h,i){
 const c=p.ctx
 p.shape('M-2 0H'+(w+3)+'V'+h+'H-2Z','#e5d0a9',1.1)
 const path='M28 '+h+' V141 Q'+w*.48+' 17 '+(w-28)+' 141 V'+h+'Z'
 p.shape(path,'#655141',4)
 p.clip(path,()=>{
   for(let j=0;j<7;j++){
     const a=w/(2+j*.86),x=w/2-a,y=h-j*24
     p.shape('M'+x+' '+y+'v-333h'+(a*2)+'v333Z',j%2?'#af8051':'#cfa863',1.42)
     p.line(x+2,y,x+2,y-284,8,.87,ink)
     p.line(x+a*2,y,x+a*2,y-291,3.8,.87,ink)
     p.hatch(x+12,y-111,11,90,-.73,2,.53)
   }
   p.wash('M30 '+h+'L'+(w/2)+' '+(h-141)+' L'+(w-21)+' '+h+'Z',cream,.77)
   for(let j=0;j<14;j++)p.line(25,h-j*9,w-28,h-j*9,1.73,.62,ink,7)
   p.patch(w/2,h-159,33,28,.93,'#807b50')
 })
 p.ink('M16 '+h+' V134 Q'+w*.48+' -3 '+(w-16)+' 134 V'+h,3,.87,gold)
 p.hatch(24,56,25,56,-.87,3,.51)
}
function shop(p,x,w,h,i){
 const awning=i%3!==1
 const hue=['#73553d','#51564a','#594434','#65503f'][i%4]
 p.pose(x,h,0,()=>{
   p.shape('M13 -236h'+(w-34)+'v236H13Z',hue,2,.99)
   for(let k=0;k<3;k++){
     const X=37+k*(w-55)/3
     p.line(X,-213,X,0,12,.96,ink)
     p.line(X+3,-217,X+3,-10,2.14,.96,cream)
   }
   for(let j=0;j<6;j++){
     p.line(26,-32*j-3,w-26,-32*j-3,3.2,.85,ink)
     for(let a=39;a<w-32;a+=p.r(12,27)){
       p.spot(a,-32*j-16,4+3*sin(a),i===8?13:6+4*cos(a),i===8?['#d49055','#a85445','#809891','#efd5a0'][j%4]:j%2?gold:'#95704b',.8)
       p.line(a-2,-32*j-21,a+1,-32*j-18,3,.78,cream)
     }
   }
   p.shape('M14 -69H'+(w-18)+'V-3H14Z','#99653d')
   for(let d=19;d<w-17;d+=9)p.line(d,-66,d,-5,2.22,.8,ink)
   if(awning){
      p.shape('M4 -232 H'+w+'l13 62 H-8Z','#bd874e')
      for(let d=0;d<w;d+=20)p.line(d,-229,d-10,-172,12,.84,cream)
      p.line(0,-171,w+9,-171,3,.93)
   }
   p.shape('M30 -268H'+(w-32)+'V-224H30Z','#493932',2,.89)
   const c=p.ctx;c.save();c.textAlign='center';c.fillStyle='#eed49d';c.font='22px Georgia'
   c.fillText(i===1?'T R À   H O A':i===8?'L Ụ A   T Ơ':i===4?'G Ố M':'C À   P H Ê',w/2,-238);c.restore()
 })
}
function houses(p,facade,roof,blooms){
 let x=-37
 for(const [i,w] of [411,339,261,390,462,324,371,244,401,342,427,404,355,467,406,384].entries()){
   const h=[437,353,395,487,341,464,358,371,450,328,478,354,339,477,420,335][i]
   if(i===2){
    p.pose(x,583-h,0,()=>{alley(p,w,h,i);roof(p,0,0,w,58);blooms(p,-76,-16,w+65,123)})
   }else{
    facade(p,x,w,h,i)
    if([1,4,8,11].includes(i))shop(p,x,w,583,i)
    if([3,5,10,13].includes(i)){
     p.wash('M'+x+' 317h'+w+'v68h-'+w+'Z','#604127',.43)
     p.line(x,304,x+w,304,9,.95,ink)
     for(let u=11;u<w;u+=14)p.line(x+u,247,x+u,301,5,.91,ink)
     p.line(x,247,x+w,247,6,.96,ink)
     blooms(p,x+18,247,w*.57,65)
    }
   }
   if([3,10].includes(i))bicycle(p,x+w*.44,588)
   if(i===7){
      p.pose(x,583-h,0,()=>{
        p.shape('M0 0H244V370H0Z','#c78852',2)
        p.shape('M38 370V162Q121 96 207 162V370Z','#59453c',3)
        for(let d=43;d<207;d+=7)p.line(d,158,d,366,2,.68,'#c09059')
        p.line(39,244,207,244,8,.85,ink)
        p.oval(122,72,42,42,'#544732',cream,5)
        for(let a=-30;a<32;a+=9)p.line(122+a,72-Math.sqrt(1500-a*a),122+a,72+Math.sqrt(1500-a*a),3,.85,gold)
        blooms(p,64,-42,209,121)
      })
    }
    if([2,5,9,13].includes(i))p.pose(x+w-21,591,0,()=>arbor(p,0,0,i===5?.98:1.23),i===5?-.72:1,1)
   x+=w
 }
}
module.exports={houses,rub,arbor}
