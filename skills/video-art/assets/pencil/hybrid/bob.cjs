// Tapered locks drawn in local head space. Delay increases from crown to tips.
const {brush}=require(__dirname+'/../../engine/Chay/brush.cjs')
const {cue}=require(__dirname+'/../../engine/Chay/clock.cjs')
const {PI,sin,cos}=Math
function bob(c,q,a){
 const t=a.t,look=a.look,r=a.race,b=PI*q.beat
 const [x0,y0]=a.head
 const rot=.04*sin(PI*look)+.032*sin(b-.4)*r
 const p=brush(c,933,(x,y)=>{
    const d=cue(y,-23,56)
    const wave=sin(t*4.7+.05*x)+.69*cos(t*6.39-x*.021)
    const air=sin(b-d*.75-.75)*5+3.4*sin(.12*x+q.rhythm-d*1.8)
    const sway=-d*(4*sin(PI*look)+2.1*wave+r*air)
    return [x*(.96+.04*look)+sway-d*x0*.17,y+d*(1.48*wave-r*(6+4.7*sin(q.rhythm-1.1*d)+.068*Math.abs(x)))]
 })
 const {pose,clip,shape,ink,line,patch,wash}=p
 const edge='#231f1c'
 const mass='M-45 -5 C-43 -32 -29 -54 0 -54 C29 -54 44 -36 46 -7 Q46 28 51 39 L45 37 L48 43 Q44 46 39 45 L42 48 Q24 53 13 48 L15 52 Q3 51 -13 48 L-12 51 Q-34 50 -41 42 L-40 45 Q-49 40 -49 33 Q-44 14 -45 -5Z'
 pose(x0,y0,rot,()=>{

   shape(mass,'#403934',1.54,.98,edge)
   clip(mass,()=>{
     patch(7,-28,48,30,.36,'#89796a',-.35)
     patch(-25,29,55,35,.53,'#211f1f',.22)
     wash('M-49 -39 Q-32 0 -44 40 L-28 47 Q-34 27 -24 9 L-32 28 Q-37 0 -25 -42Z','#211e1e',.47,1.18)
     wash('M-11 -54 C-1 -28 -32 23 -4 48 L-15 36 L4 55 L27 56 Q3 22 14 -26 Q0 6 8 34 Q-9 -5 4 -46Z','#252021',.58,1.19)
     wash('M17 -52 Q50 -15 28 45 L48 52 Q38 20 47 -8 L46 -40Z','#262222',.54,1.46)
     for(let i=0;i<48;i++){
        const x=-48+i*2+1.1*sin(i*27.5),a0=6.7*sin(i*4)
        const end=31+21*cos(i*7.31)
        const path='M'+(.13*x+3)+' -53 Q'+(x*1.05)+' -38 '+(.88*x)+' -4 Q'+(x+a0-5)+' 33 '+(x+3.5*cos(i*6.9))+' '+end
        ink(path,.48+.47*(.5+.5*sin(i*1.7)),i%4?.225:.149,i%3===0?'#b2a18b':'#1d181b')
     }
     for(let j=0;j<32;j++){
       const x=j*2.89-45,y=-19-2.5*sin(j*1.85)-x*.112+.004*x*x
       line(x,y+sin(2*j),x+1.5-.04*x,y-4-4*sin(4.35*j),.9+.7*cos(2.8*j),.21+.12*cos(2.21*j),'#fff3d6',.2)
       line(x,y-2,x+2.8,y-2.5+3*cos(j*2.74),1.61,.29,'#d6c4ab')
     }
     ink('M-26 -42 Q3 -62 29 -42 M20 -34 Q31 -24 32 -16 M-40 13 Q-41 29 -43 34 M-22 28 Q-20 41 -16 44',1.15,.59,'#baa890')
   })
   ink('M-32 -39 Q-48 -21 -46 3 Q-47 22 -54 30 M-34 -40 Q-45 -31 -46 -15 M21 -50 Q49 -38 48 8 Q46 21 54 35 M-44 19 Q-56 46 -33 47 M34 9 Q32 43 45 49 M-24 30 Q-17 51 -6 53 M9 28 Q14 43 26 52',.97,.76,edge)
   ink('M-21 -48 Q-4 -64 14 -52 M-40 -24 Q-51 -3 -47 19 M34 -34 Q51 -19 46 16',.71,.55,'#423637')
 })
}
module.exports=bob
