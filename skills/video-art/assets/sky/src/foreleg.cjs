const poses=require('../proof/foreleg.json')
const {cue,cream,brush}=require('./atelier.cjs')
const {hypot,sin,cos}=Math
const fur='#403b3a',line='#261e1d',light='#938477'
function hinge(p,x,y,X,Y,r,b){
 const a=Math.atan2(Y-y,X-x),l=hypot(Y-y,X-x)
 p.pose(x,y,a,()=>{
   const d='M0 '+(-r)+' Q'+l*.68+' '+(-b-3)+' '+l+' '+(-b)+' a'+b+' '+b+' 0 0 1 0 '+2*b+' Q'+l*.35+' '+(r+2)+' 0 '+r+'Z'
   p.fill(d,fur)
   p.ink('M0 '+(-r)+' Q'+l*.68+' '+(-b-3)+' '+l+' '+(-b)+' M'+l+' '+b+' Q'+l*.35+' '+(r+2)+' 0 '+r,1.3,.92,line)
   p.spot(0,0,r,r,fur,1)
   for(let j=0;j<27;j++){
    const u=j/27,k=u*l,v=sin(j*8.51)*((1-u)*r+u*b)*.87
    p.line(k,v,k+6,v-1,.69,.33,j%2?light:line,-.6)
   }
   p.line(2,-r+2,l,-b+1,1.14,.74,light,-1.2)
 })
}
function palm(p,x,y,a,s){
 p.pose(x,y,a,()=>{
   const d='M-13 7 Q-19 2 -21 -8 C-25 -17 -18 -24 -13 -23 Q-9 -34 -1 -29 Q8 -34 12 -24 Q20 -24 20 -15 Q25 -5 14 6 Q1 14 -13 7Z'
   p.shape(d,'#ffefd1',1.29,.92,line)
   p.hatch(-14,-5,5,11,-.93,1.41,.39,.87,'#915b38')
   p.wash('M-13 4 Q-15 -7 -5 -8 Q12 -14 16 -5 Q14 12 -13 4','#dcb891',.58)
   p.shape('M-10 0 Q-15 -4 -8 -8 Q-6 -15 0 -14 Q5 -14 7 -8 Q14 -4 10 0 Q8 3 2 1 Q0 0 -5 2 Q-10 3 -10 0','#bf7662',.63,.86,'#7f493e')
   for(let i=0;i<4;i++){
      const u=i-1.5,v=Math.abs(u)
      p.pose(u*9*(.93+.08*s),-26+v*6,u*.25,()=>{
        p.oval(0,0,3.45,4.36,'#c7816a','#854738',.71)
        p.line(-1,-2,1,-2,.95,.72,'#ffdabc')
      })
   }
 },.92+.1*s)
}
function foreleg(p,t,paw,behind=false){
 const [x,y,u,v,X,Y,r,s]=poses[Math.round(t*48)]
 if(behind){
   hinge(p,x,y,u,v,24,20)
   return
 }
 hinge(p,u,v,X,Y,18,13)
 const k=cue(t,.84,1.14)*(1-cue(t,1.86,2.21))
 const centerY=Y+14-22*k

 p.pose(X,centerY,0,()=>{
    if(k<.54)paw(p,0,0,-.05-.6*k)
    if(k>.16&&k<.79)p.tint(Math.min(cue(k,.16,.37),1-cue(k,.54,.79)),()=>{
      p.shape('M-16 9 Q-27 -3 -14 -15 Q-6 -22 9 -17 Q18 -13 21 -2 Q19 13 4 16Q-8 17 -16 9',cream,1.3)
      p.hatch(-7,5,10,7,-.57,1.7,.45,1.06,light)
      p.ink('M9 -15 Q14 -10 11 -6 M17 -9 L15 -3',1.17,.93,line)
    })
    if(k>.4)p.tint(cue(k,.4,.69),()=>palm(p,0,0,(r-.19)*k,s))
 },1,1-.20*sin(k*Math.PI))
}
module.exports={foreleg,poses}
