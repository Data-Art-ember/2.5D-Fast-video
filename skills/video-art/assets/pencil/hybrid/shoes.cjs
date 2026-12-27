// Project the upper, heel counter and tread separately. The sole is visible at toe-off.
const {brush}=require(__dirname+'/../../engine/Chay/brush.cjs')
const {cue}=require(__dirname+'/../../engine/Chay/clock.cjs')
const {cos,sin}=Math
const edge='#4a392b'
const xy=a=>a.join(' ')
const trace=ps=>'M'+ps.map(xy).join('L')+'Z'
function sneaker(c,l){
 const p=brush(c,1792+481*l.side)
 const {shape,ink,clip,fill,line,patch}=p
 const f=l.shoe
 // Each section defines distance along the shoe, upper edge, bottom and half width.
 const sections=[[-19,12,27,4],[-16,5,30,11],[-8,5,31,14],[6,4,31,14],[17,0,30.5,13],
                 [25,3,30.4,13.5],[38,9,29,15],[49,13,27,14],[55,15,25,10],[59,18,22,4]]
 const path=(height,scale=1)=>trace([1,-1].flatMap(s=>{
   const rows=s===1?sections:[...sections].reverse()
   return rows.map(([x,up,down,r])=>f(x,height(up,down),s*r*scale))
 }))
 const sole=path((a,b)=>b),top=path(a=>a,.89)
 // Side wall faces the viewer on the turn, then the back panel does.
 const outside=sections.map(([x,u,b,r])=>f(x,b,r))
 const inside=sections.map(([x,u,b,r])=>f(x,u,r*.89)).reverse()
 shape(top,'#efe3ce',1.25,.93,edge)
 const body=trace([...outside,...inside])
 shape(body,l.side?'#e6d6c3':'#f8ebd7',1.33,.9,edge)
 clip(body,()=>{
    fill(trace([...outside,...sections.map(([x,u,b,r])=>f(x,b-7,r)).reverse()]),'#c4b5a2')
    ink('M'+sections.map(([x,u,b,r])=>xy(f(x,b-6,r))).join('L'),.92,.79,edge)
    ink('M'+xy(f(-9,6,12))+'Q'+xy(f(5,19,17))+' '+xy(f(31,6,14)),.96,.68,edge)
    for(let j=0;j<9;j++)line(...f(j*4-12,20,14),...f(j*4-16,25,14),.71,.52,'#856c5b')
 })
 if(l.angle<.65){
   const tongue=trace([f(7,1,-8),f(16,-8,-6),f(21,-7,7),f(26,2,10),f(14,6,10)])
   shape(tongue,'#f4e7d7',1.13,.92,edge)
   if(l.spin<.79){
     const k=f(22,-1,7)
     p.pose(...k,0,()=>{
        ink('M0 0 C-8 -15 -16 -5 -7 -5 Q3 -4 0 1 Q10 -13 13 -9 Q17 -3 0 0 L13 -3 M0 0 L8 -11',1.03,.89,edge)
     })
   }
   for(let j=0;j<5;j++){
     const x=17+j*5,y=(x-17)*.38-1
     ink('M'+xy(f(x,y,-10))+'Q'+xy(f(x-2,y-3,6))+' '+xy(f(x,y+2,12)),1.1,.86,edge)
   }
 }
 const a=f(-16,6,-11),b=f(-15,6,11),d=f(-16,30,11),e=f(-16,30,-11)
 const heel='M'+xy(a)+'Q'+xy(f(-18,12,0))+' '+xy(b)+'Q'+xy(f(-20,18,14))+' '+xy(d)+'Q'+xy(f(-19,32,0))+' '+xy(e)+'Q'+xy(f(-20,18,-14))+' '+xy(a)+'Z'
 shape(heel,'#e6d7c3',1.18,.92,edge)
 clip(heel,()=>{
    patch(...f(-18,16,5),6,10,.5,'#fff0cd')
    ink('M'+xy(f(-17,23,-13))+'Q'+xy(f(-21,26,0))+' '+xy(f(-17,23,13)),1.24,.82,edge)
    ink('M'+xy(f(-18,10,-9))+'Q'+xy(f(-21,12,0))+' '+xy(f(-18,10,9)),1,.61,edge)
    line(...f(-19,12,-1),...f(-19,22,-1),.95,.54,edge)
 })
 const n=f(-16,30),m=f(54,26)
 if(m[1]>n[1]+.8){
    shape(sole,'#bda990',1.31,.93,edge)
    clip(sole,()=>{
      fill(path((a,b)=>b-.1,.72),'#cdb99f')
      for(let j=-12;j<=56;j+=5){
        ink('M'+xy(f(j,30,-14))+'l0 .1'+'L'+xy(f(j+3,30,0))+'L'+xy(f(j,30,14)),.87,.66,'#816955')
      }
    })
 }
}
module.exports=sneaker
