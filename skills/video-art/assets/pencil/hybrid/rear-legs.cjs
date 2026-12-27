const E=__dirname+'/../../engine/Chay/'
const {brush,along}=require(E+'brush.cjs')
const {cue}=require(E+'clock.cjs')
const sneaker=require('./shoes.cjs')
const denim=require(E+'quick/denim.cjs')()
const {abs,atan2,cos,exp,hypot,sin}=Math

function shorts(c,q,a){
 const p=brush(c,738)
 const {shape,clip,wash,hatch,ink,line,patch}=p
 const v=a.pelvis
 const x=a.shift+3*(1-v), y=q.y+1
 p.pose(x,y,.038*sin(q.beat*Math.PI)*q.run,()=>{
   const jeans='M-43 -18 Q0 -22 44 -18 Q52 -2 52 16 L48 40 Q28 44 5 41 L1 30 L-3 41 Q-29 44 -49 40 Q-54 12 -49 1Z'
   shape(jeans,'#58616c',1.54,.95,'#30262b')
   clip(jeans,()=>{
      wash('M-55 -14 L55 -12 L51 18 Q14 -1 6 31 L-3 50 L-28 21 Q-42 17 -55 25Z','#1f222f',.72,1.8)
      patch(29,18,19,13,.32,'#afb9bc',.12)
      hatch(-28,12,27,21,-.69,2.4,.35,.97,'#1b2330')
      hatch(15,21,25,20,.82,2.75,.34,.96,'#283143')
      ink('M-45 0 Q-22 9 1 12 Q19 9 49 0 M0 3 Q0 24 1 31 M3 12 L4 31',1.21,.86,'#2b2430')
      for(const s of [-1,1]){
        p.pose(0,0,0,()=>{
           const dy=s*(a.legs[0].knee[1]-a.legs[1].knee[1])*.035
           const back='M10 9 L40 5 L39 21 L28 27 L11 24Z'
           wash(back,'#8794a0',.28,1)
           ink(back,1,.85,'#342a29')
           line(13,12,37,9,1,.68,'#dfc795')
           line(28,25,37,20,.84,.71,'#e5c997')
           shape('M2 '+(32+dy)+' Q26 34 51 '+(28+dy)+' L52 43 L1 45Z','#a8a7a0',1.25,.94,'#302e32')
           hatch(27,36,22,4,-1.24,2.41,.51,.91,'#555660')
        },s,1)
      }
   })
 },.74+.26*v,1)
}
function shin(c,l){
 const p=brush(c,2611+31*l.side)
 const {ink,wash,clip,hatch,line,shape,patch}=p
 const side=l.side,edge='#56362a',skin=side?'#f2ccab':'#f9dbbd'
 const [x,y]=l.knee,[xx,yy]=l.ankle
 const yEnd=yy+9
 const t=l.hip,b=l.knee
 along(p,t,b,d=>{
    const thigh='M-22 1 Q-25 28 -14 '+(d-5)+' Q-11 '+(d+17)+' 12 '+(d+6)+' Q23 34 21 0Z'
    shape(thigh,skin,1.45,.92,edge)
    clip(thigh,()=>{
       wash('M-26 5 L25 15 L24 57 Q3 45 -19 57Z','#b7724e',.47,1.74)
       hatch(-4,45,23,10,-.61,2.43,.35,.91,'#824927')
       patch(9,d*.67,5,24,.55,'#fff0d0')
    })
 })
 // Calf is nearer the camera on recovery. Keep its contour round at the knee.
 const steps=yy-y

 const path='M'+(x-14)+' '+(y-7)+' C'+(x-20)+' '+(y+steps*.37)+' '+(xx-11)+' '+(y+steps*.53)+' '+(xx-10)+' '+yEnd+
   ' Q'+xx+' '+(yy+13)+' '+(xx+10)+' '+yEnd+' C'+(xx+8)+' '+(y+steps*.55)+' '+(x+19)+' '+(y+steps*.47)+' '+(x+14)+' '+(y-6)
 p.fill(path+'Z',skin)
 clip(path+'Z',()=>{
   wash('M'+(x-2)+' '+(y-7)+' Q'+(x-17)+' '+(y+steps*.49)+' '+(xx-3)+' '+(yy+8)+' l-19 5 L'+(x-26)+' '+(y-15)+'Z','#ca835a',.37,1.1)
   patch(x+6,y+steps*.33,7,Math.max(6,abs(steps)*.3),.44,'#fff4d2')
   line(xx-6,yy-1,xx-4,yy-13,.91,.42,edge)
 })
 ink(path,1.54,.9,edge)
 ink('M'+(x-10)+' '+(y+4)+' q7 -2 14 0',.8,.47,'#b56e49')
 sneaker(c,l)
}
function legs(c,q,a){
 const p=brush(c,3367)
 const v=a.pelvis
 p.spot(-11+11*v,674,89-17*v,9+4*v,'#584532',.21)
 p.spot(-13+13*v,675,65-9*v,5+4*v,'#564339',.17)
 for(const l of a.legs){
   const [x,y]=l.shoe(9,30)
   const m=exp(-(l.gap+l.lift)/10)

   const [dx,dy]=l.shade
   p.spot(dx,dy,21,6,'#392310',m*.18)
   p.spot(x+4*cos(l.a),y+1.5,47-21*l.spin,5+l.spin*4,'#5e4638',.29*m)
   p.spot(x+3*cos(l.a),y,35-17*l.spin,2.8+2*l.spin,'#47382f',.45*m)
 }
 const originals=require(E+'legs.cjs')
 const order=a.t>18.036&&a.legs[0].az>a.legs[1].az?[0,1]:[1,0]
 for(const id of order){
    const l=a.legs[id]
    if(l.spin<.126)originals.bare(c,l)
    else shin(c,l)
 }
 if(v<.265){
    denim.seat(c,q.y)
    denim.shorts(c,a.legs[1]);denim.shorts(c,a.legs[0])
 }else shorts(c,q,a)
}
module.exports=legs
