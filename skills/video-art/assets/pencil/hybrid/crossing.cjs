// Ground coordinates start at the planted heels. +Z goes through the crossing.
const {cue}=require(__dirname+'/../../engine/Chay/clock.cjs')
const {cos,sin,PI,atan2,exp}=Math
const blend=(a,b,t)=>a+(b-a)*t
const lens=764, horizon=546, vanishing=961, floor=995, origin=680
const heading=atan2(1,.213)
const fx=cos(heading),fz=sin(heading)
const pinhole=(x,y,z)=>[vanishing+(origin+x-vanishing)*lens/(lens+z),
 horizon+(floor-horizon+y-674)*lens/(lens+z)]

function crossing(q){
 const t=q.time
 if(q.s!==2||t<=16.65)return
 const look=cue(t,16.65,17.52)
 const upper=cue(t,16.98,17.98)
 const pelvis=cue(t,17.17,18.13)
 const race=cue(t,18.12,18.86)
 const travel=q.px-origin
 const shift=-4.3*sin(PI*pelvis)+2.3*sin(q.beat*PI+.53)*race
 const [rx,rz]=[travel*fx,travel*fz]
 const k=lens/(lens+rz)
 const [px,py]=pinhole(rx,674,rz)
 function project(x,y,z){
   const [a,b]=pinhole(x,y,z)
   return [(a-px)/k,674+(b-py)/k]
 }
 function run(f,y,lateral){
   const d=travel+f
   return project(fx*d+fz*lateral,y,fz*d-fx*lateral)
 }
 // The feet come around one at a time. The pivoting foot stays put while the other lifts.
 const legs=q.legs.map(l=>{
    const side=l.side, s=side?-1:1
    const spin=side?cue(t,17.88,18.31):cue(t,17.36,17.91)
    const lift=(side?5.7:9.6)*sin(PI*spin)**2
    const a=heading*spin
    const lateral=s*(22-5*race)
    const base=side?-13:5
    const w=travel+l.ankle[0]
    const ax=blend(base,fx*w+fz*lateral,spin),az=spin*(fz*w-fx*lateral)
    const ay=l.ankle[1]-lift
    const shoe=(front,vertical,cross=0)=>{
       const u=front*cos(l.angle)-vertical*sin(l.angle)
       const v=front*sin(l.angle)+vertical*cos(l.angle)
       return project(ax+u*cos(a)+cross*sin(a),ay+v,az+u*sin(a)-cross*cos(a)*cue(spin,0,.65))
    }
    const ankle=shoe(0,0)
    const mixJoint=(joint,bend)=>{
       const [x,y]=joint,dx=x*cos(pelvis*heading)
       const width=bend?18:20
       return project(rx+dx+pelvis*(width*s+shift),y-(bend?.6*lift:0),
          rz+x*sin(pelvis*heading)-fx*pelvis*width*s)
    }
    const knee=mixJoint(l.knee,true),hip=mixJoint(l.hip,false)
    // At take-off, the far knee disappears under the hem, never outside it.
    const jointOffset=knee[0]-hip[0]
    const forward=cue(84-(knee[1]-hip[1]),0,40)
    knee[0]-=jointOffset*forward*.34
    hip[0]-=s*forward*3
    const shade=project(ax,674,az)
    return {...l,hip,knee,ankle,a,spin,shade,shoe,ax,az,lift,ay}
 })
 const bodyYaw=upper*heading+.105*sin(q.beat*PI-.42)*race
 const sx=blend(15+122*q.lean,shift+8+2*sin(q.beat*PI)*race,upper)
 const sy=q.y-120-q.breath*1.2-race*6
 const arms=q.arms.map(a=>{
    const s=a.side?-1:1
    const elbowOut=7+9*race+3*cue(t,18.16,18.57)
    const pitch=a.upper
    const tuck=cue(t,18.18,18.68)
    const low=a.lower+tuck*.57*(1-cue(a.lower,.45,1.62))
    const shoulder=[sx+s*48*sin(bodyYaw),sy+2*sin(pitch)+s*(2.1*sin(q.beat*PI)*race+2)]
    const fore=s*7+72*sin(pitch)
    const point=(x,y,l)=>[sx+l*sin(bodyYaw)+x*cos(bodyYaw),
       sy+y-(x*sin(bodyYaw)-l*cos(bodyYaw))*(sy+y-674+floor-horizon)/(lens+rz)]
    const elbow=point(fore,72*cos(pitch),s*(48+elbowOut))
    const wrist=point(fore+55*sin(low),72*cos(pitch)+55*cos(low),s*(53+race*4))
    const [ox,oy]=a.shoulder
    const mix=cue(upper,0,.75)
    const cover=(u,v)=>u.map((x,j)=>blend(x,v[j],mix))
    return {shoulder:cover([ox,oy+q.y-454],shoulder),elbow:cover([a.elbow[0],a.elbow[1]+q.y-454],elbow),
       wrist:cover([a.wrist[0],a.wrist[1]+q.y-454],wrist),side:a.side,pitch,low,s}
 })
 // Preserve the neck position as the head leads the shoulders into the turn.
 const head=[blend(33*cos(q.lean)+164*sin(q.lean),sx+4+2.5*race*sin(PI*q.beat-.38),look),
             q.y-207-5*race+1.2*sin(PI*q.beat)*race]
 return {t,k,px,py,upper,pelvis,look,shift,travel,bodyYaw,race,legs,arms,sx,sy,head}
}
module.exports={crossing,pinhole}
