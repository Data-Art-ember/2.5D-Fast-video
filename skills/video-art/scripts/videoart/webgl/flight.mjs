const {sin}=Math
export function stroke(phrases,t){
 for(let [start,length,gain] of phrases){
  let u=(t-start)/length
  if(u<0||u>1)continue
  // Rounded lift, fast power phase and a slower return to level.
  let keys=[0,.235,.616,1],v=[0,.95,-.8,0]
  let j=u<keys[1]?0:u<keys[2]?1:2
  let s=(u-keys[j])/(keys[j+1]-keys[j])
  return gain*(v[j]+(v[j+1]-v[j])*s*s*(3-2*s))
 }
 return 0
}

export function wingMotion(keys,{lag=.078,offset=0,sideDelay=.016}={}){
 let end=-Infinity
 for(const [start,duration,gain] of keys){
   if(![start,duration,gain].every(Number.isFinite)||start<end-1e-8||duration<=0||gain<0)throw RangeError('Each beat needs a start, positive duration and nonnegative gain. Leave gaps for gliding.')
   end=start+duration
 }
 return (t,side=0,brake=0,settle=0)=>{
   const u=t-offset,f=u-sideDelay*side,e=stroke(keys,f),w=stroke(keys,f-lag),fold=Math.max(0,e-w)
   return {shoulder:(.095+.92*e+.49*brake+.046*sin(2.2*u+side))*(1-settle)-.08*settle,
     wrist:(-.18+.85*(w-e)-.26*fold+.08*w)*(1-settle),fold,body:-.61*stroke(keys,u-.12)*(1-brake)}
 }
}
