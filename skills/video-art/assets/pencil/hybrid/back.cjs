// Quarter turn, back seam, folded hood and cuffs in local jacket space.
const {brush,along}=require(__dirname+'/../../engine/Chay/brush.cjs')
const {cue}=require(__dirname+'/../../engine/Chay/clock.cjs')
const {sin,cos,PI,atan2,hypot}=Math
const sleeve=require('./sleeve.cjs')
const edge='#402918',shade='#8f4c24',amber='#dda65c',light='#ffde98'

function sweater(c,q,a){
 const v=a.upper,h=a.pelvis,g=a.race,t=a.t
 const p=brush(c,371,(x,y)=>{
   const u=cue(y,-125,0)
   const dx=(1-u)*(a.sx-3+3*(1-v))+u*(a.shift-1+4*(1-h))
   const ripple=g*(sin(.105*x+q.rhythm-.8)-1.1*cos(.051*x+t*6.35))
   return [x*(.82+.18*v)+dx+ripple*u,y+q.y-6*g*(1-u)+ripple*u+1.9*sin(.044*x+q.rhythm-.58)*u]
 })
 const {shape,ink,fill,patch,line,wash,hatch,clip}=p
 const shirt='M-28 -144 Q-45 -143 -53 -127 Q-60 -112 -53 -86 L-48 -55 Q-50 -43 -49 -37 Q-54 -18 -52 -14 L-49 -8 Q-53 -5 -47 1 L-46 16 Q-12 23 49 15 L50 2 Q55 -6 52 -16 Q46 -44 49 -60 L53 -93 Q57 -115 51 -130 Q46 -141 27 -144Z'
 shape(shirt,amber,1.63,.98,edge)
 clip(shirt,()=>{
   patch(8,-66,44,44,.37,light,-.52)
   wash('M-52 -124 Q-47 -152 26 -140 L54 -122 L41 -70 Q32 -97 31 -86 Q7 -56 -28 -66 L-41 -46Z',shade,.41,1.8)
   wash('M-54 -84 L-19 -51 L-32 -66 Q-35 -51 -17 -43 Q-35 -50 -26 -33 L-33 -38 L-45 -10 L-54 4Z',shade,.63,1.41)
   wash('M56 -99 Q35 -81 47 -43 L23 -19 L43 -29 L41 -16 Q32 -8 13 -3 Q39 -6 53 1Z','#ac5f28',.51,1.3)
   wash('M49 -77 Q24 -38 12 -61 Q-3 -59 -23 -32 L-17 -50 Q12 -54 22 -68 L9 -62 L37 -88Z',light,.52,2)
   wash('M-47 -3 Q-18 -16 -1 -46 Q-9 -21 -27 -15 L-18 -13 Q4 -25 17 -22 L19 -12 Q7 -5 -7 -4Z',light,.52,1.8)
   wash('M-51 -9 Q-33 -17 -26 -7 Q-3 6 17 -8 Q21 -15 34 -13 Q30 -6 54 -7 L55 12 L-56 10Z',shade,.46,1.5)
   for(const [x,y,w,l,r] of [[-29,-70,15,14,-.9],[-42,-41,11,24,-.88],[40,-32,10,19,-.71],[33,-110,18,24,-.74],[-32,-6,13,8,-.61]])hatch(x,y,w,l,r,2.45,.35,.95,'#65371c')
   fill('M-54 -2 Q-16 6 54 0 L55 21 L-55 25Z','#eab56c')
   for(let j=-48;j<51;j+=3)line(j,1.6+1.2*cos(j*.057),j+1,20,1.01,.5,shade,.47)
   ink('M-51 -3 Q-34 6 4 2 L26 0 Q40 -2 54 1 M-38 -8 Q-29 -3 -23 -4 M7 -2 Q13 -4 17 -6 M39 -61 Q44 -49 26 -35 M-45 -70 Q-40 -59 -29 -56 M-32 -26 Q-18 -33 -10 -46',1.14,.78,edge)
   ink('M27 -57 Q34 -61 39 -68 M8 -18 L20 -23 M-43 1 Q-14 6 -4 4',1.24,.87,'#fff0c8')
 })
 // The hood rests between the shoulders, moving a little later than the body.
 const hood=brush(c,852,(x,y)=>{
   const u=cue(y,-149,-78)
   return [a.sx+x*(.76+.24*v)-u*(13*(1-v)+g*3*sin(PI*q.beat-.93)),q.y+y-6*g-u*(29*(1-v)+g*(4+2.6*sin(q.rhythm-.82)))]
 })
 const rim='M-40 -149 Q-24 -165 -5 -159 Q19 -164 36 -151 Q54 -138 47 -119 C45 -101 21 -88 8 -84 Q-7 -79 -17 -88 Q-33 -95 -45 -112 Q-53 -126 -47 -138Z'
 hood.shape(rim,'#dea453',1.8,.95,edge)
 hood.clip(rim,()=>{
   hood.wash('M-48 -147 Q-40 -114 -17 -112 Q-7 -110 9 -109 L-6 -102 Q6 -96 33 -107 L54 -125 L41 -87 L4 -77 L-31 -85 L-51 -107Z',shade,.54,1.49)
   hood.wash('M-48 -147 Q-19 -138 -4 -143 Q20 -152 48 -138 Q14 -140 5 -127 Q-21 -126 -46 -137Z',light,.76,1.6)
   hood.patch(15,-118,26,12,.52,light,-.37)
   hood.hatch(-33,-108,14,12,-.93,2.35,.39,.86,'#6b3313')
   hood.hatch(-2,-88,21,7,-.64,2.61,.45,.88,'#733815')
   hood.ink('M-49 -139 Q-36 -142 -23 -137 Q4 -130 26 -141 Q39 -143 48 -133 M-42 -124 Q-39 -109 -19 -105 M19 -98 Q32 -101 40 -112 M0 -86 L-2 -98',1.29,.78,edge)
   hood.ink('M-32 -132 Q-9 -118 7 -126 M34 -133 Q45 -130 42 -122',1.38,.81,'#ffecb7')
 })
}

function arm(c,q,a,id,rearArm){
 const b=a.arms[id],{shoulder,elbow,wrist,s}=b
 const u=atan2(elbow[0]-shoulder[0],elbow[1]-shoulder[1])
 const w=atan2(wrist[0]-elbow[0],wrist[1]-elbow[1])
 if(!rearArm){
    const k=cue(a.upper,.02,.75)
    const h=cue(a.t,18.08,18.29)
    const factor=1+h*((wrist[1]-shoulder[1])/(72*cos(u)+55*cos(w))-1)
    // Fit the cuff to the projected wrist before the palm curls under the elbow.
    const adjusted=[wrist[0],shoulder[1]+(wrist[1]-shoulder[1])/factor]
    c.save()
    c.translate(0,shoulder[1]*(1-factor))
    c.scale(1,factor)
    sleeve(c,{...b,wrist:adjusted,upper:u,lower:w,hand:q.arms[id].hand*(1-k)+w*k},q)
    c.restore()
    return
 }
 const p=brush(c,4653+id)
 const {shape,clip,ink,line,hatch,wash,patch}=p
 // The fist and cuff go behind the elbow as the forearm swings away.
 const d=hypot(wrist[0]-elbow[0],wrist[1]-elbow[1])
 const angle=atan2(wrist[0]-elbow[0],Math.max(21,wrist[1]-elbow[1]))
 const r=cue(a.t,18.32,18.68)
 p.pose(...wrist,-angle,()=>{
   const bottom=29-12*r
   const hand='M-10 -5 L-12 10 Q-11 '+bottom+' -7 '+bottom+' Q3 '+(bottom+3)+' 10 '+(bottom-3)+' L11 12 Q20 17 14 7 L10 -4Z'
   shape(hand,'#f4cda4',1.31,.97,edge)
   clip(hand,()=>{
      patch(-8,6,7,23,.48,'#c0784c')
      for(let i=-6;i<=7;i+=5)line(i,bottom,i-1,bottom-13+6*r,.98,.8,'#7c492e')
   })
 })
 if(d>3){
   along(p,elbow,wrist,n=>{
     const path='M-18 -3 Q-24 '+(.49*n)+' -13 '+(n-10)+' L-13 '+n+' Q1 '+(n+6)+' 13 '+n+' L14 '+(n-9)+' Q21 '+(.49*n)+' 18 0Z'
     shape(path,amber,1.53,.95,edge)
     clip(path,()=>{
        patch(-12,n*.48,14,n*.54,.58,shade)
        hatch(-11,n*.57,9,13,-.75,2.33,.29,.95,edge)
        line(-16,n-10,15,n-10,1.28,.8,edge,1.8)
        for(let i=-12;i<=12;i+=3)line(i,n-9,i+1,n,1,.54,shade)
     })
   })
 }
 along(p,shoulder,elbow,n=>{
   const path='M-20 -3 Q-11 -25 9 -18 Q22 -15 21 6 Q24 '+(.46*n)+' 20 '+(.65*n)+' C24 '+n+' 17 '+(n+13)+' 4 '+(n+14)+' Q-16 '+(n+16)+' -20 '+(n-8)+' L-22 '+(.74*n)+' Q-21 '+(.55*n)+' -22 '+(.32*n)+'Z'
   shape(path,id?'#d59a50':amber,1.52,.92,edge)
   const bend=1-cue(wrist[1]-elbow[1],4,54)
   clip(path,()=>{
     patch(-14,n*.5,11,42,.56,shade)
     patch(7,3,11,28,.68,light,.09)
     wash('M-22 '+(n-15)+' L-6 '+(n-5)+' L-8 '+(n-19)+' Q-3 '+(n-4)+' 22 '+(n-6)+' L22 '+(n+16)+' L-25 '+(n+17)+'Z',shade,.53,1.34)
     hatch(-12,n-8,13,21,-.81,2.18,.4,.92,edge)
     ink('M-18 2 Q-6 -11 1 -9 M-18 '+(n-9)+' q8 10 17 9 M12 '+(n-11)+' q4 -4 6 -10',1.19,.76,edge)
     ink('M-19 '+(n-12)+' q4 5 4 11 M4 '+(n-4)+' q6 -6 11 -4 M-19 24 Q-12 32 -9 30',.93,.6,shade)
     line(15,8,16,n*.53,1.4,.83,'#ffebbe',2)
   })
   if(bend<.95){
       wash('M-17 '+(n-4)+' Q-9 '+(n+3)+' 19 '+(n-3)+' L17 '+(n+18)+' Q0 '+(n+22)+' -18 '+(n+15)+'Z',id?'#d19a51':'#daa25c',.98*(1-bend),1.3)
       patch(-9,n+8,8,13,.5*(1-bend),shade)
       hatch(-9,n+5,6,13,-.77,2.28,.26*(1-bend),.91,shade)
       ink('M-18 '+n+' q5 8 14 9 M13 '+(n+9)+' q5 -5 5 -11',1.15,.62*(1-bend),edge)
   }
 })
}
module.exports={sweater,arm}
