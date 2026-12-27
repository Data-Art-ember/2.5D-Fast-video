const {brush,cache,glow,star,curve,cue,cream}=require('./atelier.cjs')
const {vista,glints}=require('./quay.cjs')
const {fish}=require('./carp.cjs')
const {sin,cos,PI}=Math
const outline='#ffd68d',coal='#1d1d25',bees='#c98235'
function watcher(c,t,x){
 const p=brush(c,1563)
 p.pose(x,422+1.75*sin(t*2.33),.028*cos(t*1.4),()=>{
   p.shape('M-30 -22 L-42 29 Q-98 48 -101 85 Q-125 169 -115 226 Q-87 229 -79 210 L-76 311 Q-28 324 86 306 L78 199 Q143 172 135 144 Q126 105 70 55 L41 36 L32 -22Z','#a56632',2.48,.94,outline)
   p.wash('M-100 88 Q-78 49 -63 51 Q-26 86 73 48 Q48 89 93 159 L65 180 L71 213 L21 227 L63 238 L78 290 L-8 302 L-76 285 L-74 158 L-92 176Z','#50332b',.69,3.94)
   p.wash('M-101 86 Q-116 144 -115 202 Q-105 158 -88 157 L-93 131 L-78 105 L-89 102 L-71 63Z M66 51 Q122 91 133 146 L113 137 L103 107 L88 106Z','#eda241',.78)
   p.hatch(-58,168,24,87,-.82,2.6,.71,1.69,coal)
   p.hatch(11,242,44,48,-.63,3.3,.57,1.5,coal)
   p.hatch(-98,102,9,37,-.82,2.76,.73,1.48,cream)
   p.ink('M-97 144 Q-94 124 -83 128 L-77 158 Q-53 189 -76 216 M-86 199 Q-83 174 -93 172 M-64 234 Q-45 247 -28 239 M70 82 Q89 127 78 199 L65 176 L34 189 M70 163 Q75 148 81 149 M72 76 Q79 78 90 102',2.05,.92,coal)
   p.ink('M-73 133 Q-57 177 -71 203 M-94 110 L-87 92 M108 101 L116 124 M78 123 Q69 146 73 172 M71 187 L72 236',1.6,.94,outline)
   // Hood sits over the upper arm. Each lock has its own lag from the gust.
   p.shape('M-55 11 Q-69 21 -81 58 Q-86 75 -63 93 L-65 103 Q-10 146 53 107 L69 89 Q86 78 71 42 Q68 23 43 19Z','#aa662c',2.42,.95,outline)
   p.wash('M-74 44 Q-40 63 59 22 Q67 62 13 81 Q50 84 62 72 Q41 115 -20 105 L-69 79 L-61 67Z','#713d22',.87)
   p.hatch(-32,74,42,21,-.64,2.63,.81,1.39,coal)
   p.ink('M-79 55 C-60 76 23 29 57 43 M-62 97 Q-2 124 39 89 M48 33 Q73 47 64 77',1.84,.78,outline)
   p.pose(0,6,.043*cos(t*1.26)-.084*cue(t,1.4,3.6),()=>{
      const hair=brush(c,698,(X,Y)=>{
        const w=cue(-X,5,117)*cue(Y,-80,0)
        return [X+w*15*sin(3.2*t+Y*.035),Y+w*(11*sin(3.42*t+.026*X)+4.76*sin(8*t+X*.062))]
      })
      const d='M-66 -36 Q-71 -94 -25 -106 Q21 -121 49 -86 Q73 -57 58 -28 Q48 4 70 11 Q52 17 40 9 Q36 26 19 28 L21 20 Q-9 50 -71 34 L-52 30 Q-104 42 -142 3 Q-123 14 -94 8 Q-116 -16 -157 -7 Q-139 -25 -105 -14 Q-80 -10 -66 -36Z'
      hair.shape(d,coal,1.9,.89,outline)
      hair.wash('M-61 -64 Q-18 -128 35 -88 Q-11 -93 -47 -49 L-25 -58 Q-44 -29 -75 -17Z','#876149',.63,1.41)
      hair.wash('M47 -74 Q71 -46 53 -23 Q47 -6 54 1 Q31 -11 44 -28Z','#a66737',.77)
      for(let j=0;j<33;j++){
        const a=p.r(-46,41),b=p.r(-16,24)
        hair.ink('M'+a+' '+(-71+p.r(-18,29))+' Q'+(a+12)+' '+b+' '+(a-56)+' '+(31+p.r(-8,3)),p.r(.64,1.86),p.r(.07,.41),cream)
      }
      hair.ink('M-75 -7 Q-110 -33 -148 -12 M-31 13 C-78 33 -91 -11 -142 8 M-27 -105 Q20 -137 38 -77 M10 -103 C-30 -120 -33 -145 -6 -127 M-47 -42 Q-57 -11 -110 10 M52 -72 Q81 -47 55 -10 M4 21 Q-65 69 -98 28',1.45,.83,outline)
   })
 },1.26)
}
function kitten(p,t,x){
 p.pose(x,613+x*.07,.044*sin(2*t),()=>{
    const Y=70+12*sin(2.12*t),X=138+9*cos(2*t)
    p.shape('M-3 -6 C61 0 63 '+(Y-8)+' 102 '+(Y-10)+' Q'+X+' '+(Y-10)+' '+X+' '+(Y-41)+' q4 -15 10 -2 C157 '+(Y-11)+' 130 '+(Y+12)+' 100 '+(Y+9)+' C51 '+(Y+4)+' 49 21 -8 17Z','#171823',1.65,.91,outline)
    for(let j=0;j<6;j++)p.ink('M18 '+j+' C65 11 65 '+(Y-7+j)+' 100 '+(Y-6+j),1.07,.38,'#c68f58')
    p.shape('M-34 -21 Q-41 -74 -26 -85 Q-29 -104 -19 -119 L-3 -104 Q8 -108 22 -102 L40 -114 L41 -76 Q58 -39 43 -10 Q38 19 -39 9Z',coal,1.99,.96,cream)
    p.hatch(-26,-34,11,29,-.6,2.1,.62,1.58,'#957560')
    p.pose(2,-84,.11*sin(t*2.15)-.18*cue(t,2.7,4.3)+.19*cue(t,5,6.1),()=>{
      p.shape('M-41 -16 L-43 -55 L-18 -39 Q0 -46 23 -38 L41 -52 L38 -13 Q56 32 4 36 Q-51 31 -41 -16Z',coal,1.55,.93,outline)
      p.hatch(22,-17,12,21,-.58,2.5,.48,1.48,'#ac8766')
      for(let i=0;i<4;i++){
        p.line(33,6+i*3,56,3+i*6,1.18,.91,cream)
        p.line(-35,5+i*3,-55,3+i*7,1.18,.91,cream)
      }
    })
 },1.07)
}
function title(){
 return cache(844,221,(c,p)=>{
   const en=process.env.FILM_LANG==='en'
   c.font=en?'italic 78px Georgia, serif':'italic 102px Georgia, serif'
   c.textAlign='center';c.textBaseline='alphabetic'
   c.fillStyle='#ffebc3'; c.fillText(en?'Swimming in the Sky':'Bơi giữa trời',422,136)
   c.fillStyle='#ffcc81';c.font='18px Georgia, serif'
   c.fillText('H Ộ I    A N',421,189)
 },2)
}
function ending(c,t,memo){
 const p=brush(c,293),dx=72*cue(t,0,9),rise=cue(t,0,1.02)
 memo('night',vista)(c,-dx,0)
 require('./reflections.cjs').ripples(c,t,dx,memo)
 p.pose(-dx,0,0,()=>glints(p,t))
 require('./shoal.cjs').sky(c,p,t,dx)
 const post=411-dx*1.49
 p.shape('M0 617L1344 711V748L0 668Z','#211c21',2.3,.9,outline)
 for(let i=0;i<8;i++)p.line(0,619+i*4,1344,713+i*4,1.52,.46,'#986240',3)
 for(let x=66-dx*1.46;x<1409;x+=169){
  p.shape('M'+x+' '+(642+.07*x)+'v143h35v-142Z',coal,1.76,.92,'#86624a')
 }
 kitten(p,t,post+174)
 watcher(c,t,post-33)
 p.tint(cue(t,6.37,7.61),()=>memo('letters',title)(c,234,56))
}
module.exports={ending}
