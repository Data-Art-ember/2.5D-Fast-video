// World units are image pixels. Path points are [x,y,projected hull length].
// Distance is expressed in hull lengths, measured along the projected water plane.
export function river(points, tilt=.63) {
  if (!(tilt>0 && tilt<=1) || points.length<2 || points.some(p=>p.length!==3 || !p.every(Number.isFinite) || p[2]<=0)) throw RangeError('Invalid river')
  const nodes=[], dist=[0]
  const get=i=>points[Math.min(points.length-1,Math.max(0,i))]
  for(let i=0;i<points.length-1;i++) for(let k=0;k<48;k++){
    const t=k/48
    nodes.push(get(i).map((b,j)=>{
      const a=get(i-1)[j],c=get(i+1)[j],d=get(i+2)[j]
      return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    }))
  }
  nodes.push(points.at(-1).slice())
  for(let i=1;i<nodes.length;i++){
    const [x,y,s]=nodes[i], [a,b,l]=nodes[i-1]
    const ds=Math.hypot(x-a,(y-b)/tilt)*2/(s+l)
    if(!(ds>0 && s>0))throw RangeError('Degenerate path or scale')
    dist.push(dist[i-1]+ds)
  }
  function at(d){
    if(!Number.isFinite(d))throw RangeError('Invalid distance')
    let lo=0,hi=nodes.length-1
    while(hi-lo>1){const m=(lo+hi)>>1;if(dist[m]<d)lo=m;else hi=m}
    const u=(d-dist[lo])/(dist[hi]-dist[lo])
    const [x,y,s]=nodes[lo].map((v,j)=>v+u*(nodes[hi][j]-v))
    const a=nodes[Math.max(0,lo-1)],b=nodes[Math.min(nodes.length-1,hi+1)]
    return {x,y,s:Math.max(s,.001),angle:Math.atan2((b[1]-a[1])/tilt,b[0]-a[0]),inside:d>=0&&d<=dist.at(-1)}
  }
  return {at,length:dist.at(-1),tilt}
}
