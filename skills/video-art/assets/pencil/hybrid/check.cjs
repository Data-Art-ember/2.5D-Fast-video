const {bakeAll}=require('./motion.cjs')
const sole=require('./sole.cjs')
const {sin,cos,abs,max,hypot}=Math
for(const s of [1,2,3]){
 const qs=Object.values(bakeAll(s));const peak=f=>{const a=qs.map(f),m=max(...a);return [+m.toFixed(3),+qs[a.indexOf(m)].time.toFixed(3)]}
 const dist=(q,i,k,l,j)=>i<j?0:hypot(...q.legs[l][k].map((a,n)=>a+(j===2?qs[i-2].legs[l][k][n]-2*qs[i-1].legs[l][k][n]:-qs[i-1].legs[l][k][n])))
 let slip=0,reach=0,penetration=0,contacts=0
 for(let i=1;i<qs.length;i++)for(const l of [0,1]){
    const q=qs[i],p=qs[i-1],a=q.legs[l],b=p.legs[l]
    const d=(u,v)=>hypot(u[0]-v[0],u[1]-v[1])
    reach=max(reach,abs(d(a.hip,a.knee)-99),abs(d(a.ankle,a.knee)-109))
    penetration=max(penetration,a.ankle[1]+sole(a.angle).dy-674)
    if(a.on&&b.on){
      const [x,y]=sole((a.angle+b.angle)*.5).pin
      const pt=(r,g)=>r.px+r.camera+(g.ankle[0]+x*cos(g.angle)-y*sin(g.angle))*r.k
      slip=max(slip,abs(pt(q,a)-pt(p,b)));contacts++
    }
 }
 const motion={}
 for(const k of ['ankle','knee','hip'])motion[k]=[1,2].map(j=>peak((q,i)=>max(...[0,1].map(l=>dist(q,i,k,l,j)))))
 console.log(JSON.stringify({s,slip,reach,penetration,contacts,motion}))
 if(!(slip<.65&&reach<.0001&&penetration<.001&&motion.hip[1][0]<4&&motion.knee[0][0]<35))process.exitCode=1
}
