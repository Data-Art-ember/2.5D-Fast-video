// Roll over the real curved outsole in Pencil's sneaker(), in ankle coordinates.
const {sin,cos,max,PI}=Math
const points=[]
function curve(a,b,c){
 for(let i=0;i<=48;i++){
  let u=i/48,w=1-u
  const x=a[0]*w*w+2*b[0]*u*w+c[0]*u*u-754
  const y=a[1]*w*w+2*b[1]*u*w+c[1]*u*u-641
  points.push([cos(.432)*x-sin(.432)*y,sin(.432)*x+cos(.432)*y])
 }
}
curve([816.6,638],[805,654],[786,659])
curve([786,659],[770,664],[758,672.5])
curve([758,672.5],[752,676],[750,672])
curve([750,672],[741,657],[742,645.4])
curve([813.8,633.7],[815.2,635.85],[816.6,638])
const table=[]
const step=.001
let run=0
for(let i=-800;i<=2250;i++){
 const s=sin(i*step),c=cos(i*step)
 let y=-Infinity,index=0
 points.forEach(([u,v],j)=>{if(u*s+v*c>y){y=u*s+v*c;index=j}})
 y+=.79
 if(table.length)run+=.5*(table.at(-1).height+y)*step
 table.push({run,height:y,index})
}
function sole(a){
 const k=a/step+800,i=Math.floor(k),u=k-i,f=table[i],g=table[i+1]
 if(!g||!f)throw Error('Sole angle '+a)
 return {dx:f.run+(g.run-f.run)*u-table[800].run,dy:f.height+(g.height-f.height)*u,pin:points[f.index]}
}
module.exports=sole
