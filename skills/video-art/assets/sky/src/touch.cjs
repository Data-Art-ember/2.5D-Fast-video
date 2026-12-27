const {brush,E,clock,cache,flat,paper,ink,cream,curve,cue,sparkle}=require('./atelier.cjs')
const {head,jacket}=require(E+'jacket.cjs')
const {fish,turn}=require('./carp.cjs')
const {facade,lantern}=require('./oldtown.cjs')
const {sin,cos,PI,exp}=Math
function arm(p,t){
  const lift=cue(t,.16,1.65)*11+cue(t,2.38,2.83)*19-14*cue(t,2.9,3.84)
  const wrist=[779,366-lift]
  p.pose(...wrist,-.03-.13*cue(t,2.36,2.88),()=>{
    const hand='M-6 -10 Q10 -10 17 -16 Q26 -20 35 -30 Q39 -31 40 -28 Q41 -25 33 -18 Q42 -20 48 -23 L62 -31 Q66 -32 66 -28 Q71 -31 72 -27 L70 -24 Q76 -26 75 -21 L63 -10 Q53 -3 40 -1 Q31 6 10 7 L-5 11Z'
    p.shape(hand,'#f7d6ae',1.23,.98)
    p.wash('M4 -9 Q14 -9 20 -14 L25 -13 L35 -18 L40 -10 L67 -23 Q53 -9 43 -5 Q26 -2 12 4 L0 7Z','#c87346',.47)
    p.ink('M42 -15 Q56 -20 66 -28 M50 -13 Q62 -17 70 -24 M17 -15 Q23 -13 28 -16 M32 -18 Q25 -10 22 -7 M9 3 L7 0',.71,.88,'#874f37')
    p.hatch(18,2,12,3,-.9,1.31,.37,.74,'#985332')
    p.line(47,-22,61,-30,1.3,.88,cream)
  })
  const y=wrist[1]
  const cloth='M649 317 Q670 306 684 332 L710 377 Q722 370 745 '+(y-5)+' L760 '+(y-16)+' Q781 '+(y-15)+' 786 '+(y+13)+' L775 '+(y+22)+' Q752 '+(y+43)+' 721 416 Q698 427 682 408 Q644 384 635 350 Q632 333 649 317Z'
  p.shape(cloth,'#dba151',1.8,.94)
  p.clip(cloth,()=>{
    p.wash('M635 327 Q653 350 664 366 Q679 386 712 392 Q731 402 777 '+(y+7)+'L790 412 L682 436 L640 391Z','#9c552a',.66)
    p.wash('M642 327 Q682 310 691 375 L676 355 Q673 365 667 377 Q650 360 642 327Z','#ffe6a0',.77)
    p.hatch(668,382,22,16,-.6,1.85,.44,1.11)
    p.hatch(735,401-lift*.38,30,9,-.68,1.72,.43,.98)
    p.hatch(649,322,11,6,-.73,1.68,.3,.73)
    p.ink('M710 377 L693 389 L710 381 L703 397 M696 408 L715 415 M689 379 L671 363 M751 '+(y-8)+' Q762 '+(y-6)+' 772 '+(y+24),1,.8)
    for(let i=0;i<12;i++)p.line(756+i*1.28,y-15,774+i*1.12,y+18,.83,.61,ink,-3.6)
  })
}
function encounter(c,t,hold,memo,pen){
 const p=brush(c,302)
 flat(c,paper)
 if(!hold){
  const town=memo('close-town',()=>cache(1593,756,(a,b)=>{
    facade(b,16,488,354,2);facade(b,504,429,436,1);facade(b,933,614,362,0)
   }))
  town(c,-105+t*8,-173,2063,1140)
  lantern(c,1085,-96,2,.08*sin(t*2.5),0)
  p.wash('M0 0H1344V756H0Z',paper,.9,1)
 }else{
   const hills=memo('hill',()=>require(E+'panorama.cjs').panorama())
   hills(c,clock(t+1))
   p.wash('M0 0H1344V756H0Z',paper,.63)
 }
 const z=hold?3.72+.14*t:4.65+.21*sin(t*.78)
 const q={...clock(t+1),lean:0,rhythm:t*3.72,nod:hold?.083*sin(t*.91)-.17*cue(t,2.56,3.72):.024*sin((t-2)*3)-.28*cue(t,2.18,3.32)}
 q.blink=exp(-(((t-(hold?2.61:2.073))/.089)**2))
 p.pose(hold?503:638,hold?229:366,0,()=>p.pose(-749.3,-263.3,0,()=>{
    jacket(pen,q)
    head(pen,q)
    if(hold){
      arm(p,t)
      const [x,y,a]=curve(t,[[0,988,249,-.21],[.62,866,271,-.54],[1.1,818,305,-.72],[1.58,810,323,-.04],[2.35,809,324,.01],[2.74,806,300,.4],[3.13,832,268,.69],[3.66,923,245,.1],[4,1042,302,-.3]])
      const v=cue(t,2.49,2.96)
      turn(c,t,x+48*v,y,.54,v,a*(1-2*v))
      sparkle(p,(t-2.7)/.61,836,304,.29)
    }else{
      const [x,y,a]=curve(t,[[0,918,227,.13],[.52,865,260,-.43],[1.21,791,248,.24],[1.77,755,261,-.31],[2,749.3,264,-.04],[2.12,751,264,0],[2.47,790,236,.37],[2.8,829,215,-.36],[3.22,860,249,.33],[3.81,989,286,-.23],[4,1055,263,-.21]])
      turn(c,t,x,y,.64,cue(t,2.34,2.81),a)
      sparkle(p,(t-2)/.43,751,263,.32)
    }
 }),z)
}
module.exports={encounter}
