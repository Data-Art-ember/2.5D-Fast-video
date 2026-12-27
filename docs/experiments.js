// Small, scrubbed illustrations of the principles in the films. The drawings
// are explanatory models, independent of the measured data in the film studies.
;(()=>{
  const lab=$('.lab'),slider=$('#scrub'),svg=$('.sketch',lab)
  const PI=Math.PI,{sin,cos,exp,pow}=Math,clamp=x=>Math.max(0,Math.min(1,x))
  const gold='#f0c47c',ink='#122526',white='#fff0ce',jade='#8fc5b9'
  const group=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
  const stroke=(d,c,w=2,o=1)=>`<path d="${d}" stroke="${c}" stroke-width="${w}" opacity="${o}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`
  const shape=(d,c,o=1)=>`<path d="${d}" fill="${c}" opacity="${o}"/>`
  const dot=(x,y,r,c,o=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" opacity="${o}"/>`
  const ring=(x,y,r,c,o)=>`<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r*.22}" fill="none" stroke="${c}" stroke-width="2" opacity="${o}"/>`
  const place=(x,y,art,a=0,s=1)=>`<g transform="translate(${x} ${y}) rotate(${a}) scale(${s})">${art}</g>`
  const sky=`<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#1b3539"/><stop offset="1" stop-color="#cfab7b"/></linearGradient>
    <linearGradient id="river" x2="0" y2="1"><stop stop-color="#4d726d"/><stop offset="1" stop-color="#12282b"/></linearGradient></defs>
    <path d="M0 0H800V292H0Z" fill="url(#sky)"/>`
  function mountains(delta=0){
    return sky+dot(595-delta,66,42,white,.08)+dot(595-delta,66,29,white,.93)+
      place(-delta,0,shape('M-100 152L0 93 62 130 150 80 212 127 273 81 330 102 378 72 457 114 503 100 556 126 655 69 785 123 900 80V300H-100Z','#59716b'))+
      place(delta*2,0,shape('M-100 105L0 152 91 106 245 171 303 122 421 153 525 115 594 169 739 105 900 181V300H-100Z','#354f4d'))+
      place(-delta*3,0,shape('M-100 147L0 138 86 178 246 150 399 204 485 190 542 156 662 179 788 123 920 139V300H-100Z','#263d3c'))
  }
  const water=(h=148)=>shape(`M0 ${h}H800V292H0Z`,'url(#river)')+
    group(43,i=>stroke(`M${390+410*sin(i*175)} ${h+(292-h)*(i/43)}h${18+21*(1+cos(i*3))}`,jade,1.25,.24))
  function meadow(t,rice){
    const land=shape(rice?'M0 171Q160 134 393 182T800 163V292H0Z':'M0 189 Q220 130 450 187T800 205V292H0Z',ink)
    const row=(n,j)=>group(n,i=>{
      const x=12+730*i/(n-1)+sin(i*51+j*19)*3
      const y=202+(rice?j*34:37)+sin(x/139-3)*19
      const h=(rice?63+j*12:108)+(rice?13:21)*cos(47*i+.2)+9*sin(93*i)
      const u=t*14-x/95-j*.3+sin(i*53)*.45-2
      const bend=9+4*sin(21*i)+h*(.35+.087*cos(i))*(exp(-u*u/2)+.28*sin(3.6*u)*exp(-pow(u-1,2)/4))
      const end=x+bend,d=y-h,c=i%3?gold:white
      const a=Math.atan2(1.8*bend,h)*180/PI
      const plume=rice?group(7,k=>dot(k*2.5,-k*2.7+(k*k)*.42,2.6,c)):
        shape('M0 2Q-8 -16 5 -39Q8 -14 0 2Z',c)+group(5,k=>stroke(`M0 ${-k*6}l${9-k} -10`,c,1.1))
      return stroke(`M${x} ${y}Q${x} ${y-h*.58} ${end} ${d}`,rice?'#cfb47d':'#9eb69b',1.7)+
        shape(`M${x} ${y}q-4 -32 -22 -45q16 7 22 45`,'#668b73')+
        place(end,d,plume,a)+dot(x,y,2.6,white)
    })
    return mountains()+land+(rice?row(43,0)+row(35,1)+row(31,2):row(47,0))
  }
  function roof(x,y,s,shade){
    const tile=shape('M-78 -34Q-66 -23 -41 -32L-23 -47H23L41 -32Q66 -23 78 -34L65 -22H-65Z',shade)
    return place(x,y,shape('M-59 -23H59V1H-59Z',shade)+tile+
      group(5,i=>stroke(`M${i*23-46} -17v11`,'#f2b565',5,.74)),0,s)
  }
  function quay(){
    const houses=group(10,i=>{
      const h=26+34*Math.abs(cos(i*121))
      return place(84*i,157,shape(`M0 0V-${h}H80V0Z`,i%3?'#665135':'#846237')+
        shape(`M-4 -${h}l17 -18h52l18 18Z`,'#1c2b2b')+
        group(4,k=>stroke(`M${k*16+15} -9v-13`,ink,10))+
        place(0,-h,group(3,k=>dot(13+26*k,3,9,'#ef8135',.18)+dot(13+26*k,3,4,'#ffb353'))))
    })
    const lanterns=group(18,i=>{
      const x=20+45*i,y=12+.21*x*(1-x/800)
      return stroke(`M${x} ${y}v15`,ink,1)+dot(x,y+9,9,'#ff963b',.12)+dot(x,y+9,4,i%2?'#e5803a':'#ffe1a1')
    })
    return sky+shape('M0 0H800V292H0Z','#101e29',.68)+houses+
      stroke('M0 12Q400 96 800 12',ink,1.4)+lanterns+water(156)+
      group(17,i=>stroke(`M${i*51} 157v${8+8*sin(i)}`,'#ffb357',3,.6))
  }
  function citadel(){
    const wall=shape('M0 170H800V292H0Z','#483835')+stroke('M0 170H800','#171f20',6)
    const gate=place(628,168,shape('M-75 -42H75V80H-75Z','#353c36')+
      shape('M-19 80V16A19 19 0 0 1 19 16V80Z',ink)+roof(0,-35,1.26,ink)+roof(0,-78,.81,ink))
    return mountains()+shape('M0 0H800V300H0Z',ink,.6)+wall+gate+
      group(115,i=>stroke(`M${i*61%800} ${i*139%275}l-3 10`,jade,1,.26))
  }
  function tower(){
    return shape('M495 164Q557 126 651 164Z','#213a31')+roof(574,150,.55,'#243836')+
      roof(574,127,.44,'#233b38')+roof(574,108,.32,'#213532')+stroke('M574 91v-12',ink,3)
  }
  function rowers(t){
    return quay()+group(5,i=>{
      const phase=2*PI*(t*(1+i*.045)+[0,.31,.15,.72,.52][i])
      const lean=sin(phase)*11,tilt=sin(phase)*(27+3*i)+i*1.5
      const x=76+i*158,y=207+sin(4*i)*26
      const oar=stroke('M0 -26V74',white,3)+shape('M-2 46L-6 79H6L2 46Z',gold)
      return place(x,y,
        ring(0,2,69,jade,.37)+shape('M-69 -12Q0 -1 68 -12L47 2H-52Z',ink)+
        stroke(`M0 -15L${lean} -47`,i%2?'#bd8055':'#ecc37c',18)+dot(lean,-59,10,ink)+
        shape(`M${lean-21} -63l21 -14 22 14Z`,white)+
        stroke(`M${lean} -46L19 -30L29 -40`,white,5)+place(29,-40,oar,tilt))
    })
  }
  function bridge(t){
    const posts=(y,shade)=>stroke(`M0 ${y}H800`,shade,9)+group(9,i=>place(15+i*100,y,
      shape('M-8 92V-12H8V92Z',shade)+dot(0,-18,11,shade)))
    const wave=t*10*PI
    const body=dot(0,-126,15,ink)+dot(-11,-140,8,ink)+
      stroke(`M0 -34L${20*sin(wave)} -5 M0 -34L${-20*sin(wave)} -5`,gold,8)+
      shape(`M-9 -111Q-23 -90 -17 -68L${-37-9*sin(wave)} -12Q-16 -4 22 -9L13 -70Q23 -106 8 -111Z`,white)+
      stroke(`M6 -98L5 -71L${8+13*sin(wave)} -46`,'#d6c7a2',12)
    return mountains()+posts(148,'#647671')+shape('M0 211H800V291H0Z','#8d8875')+
      group(14,i=>stroke(`M${i*62} 212l-18 51`,ink,1,.24))+
      place(50+t*700,237+2*sin(wave*2),body)+posts(177,ink)+shape('M0 253H800V300H0Z',ink)
  }
  function lake(t){
    const u=clamp(t/.58),drift=clamp((t-.58)/.42)
    const x=215+172*u+41*sin(u*PI*2)+drift*103,y=44+155*pow(u,1.4)
    return mountains()+tower()+water(155)+stroke('M-20 85Q70 25 219 43',ink,9)+stroke('M120 45l42 -36',ink,4)+
      group(7,i=>place(30+i*25,42+14*cos(i*.7),shape('M0 0Q-5 33 23 31Q30 12 0 0Z','#243e33'),sin(i*6)*65))+
      stroke('M215 44Q324 75 299 103T387 199',white,1,.28)+
      group(3,i=>{const p=clamp(drift*1.36-.19*i);return p>0?ring(387,199,215*p,white,1-p):''})+
      place(x,y,shape('M-23 0Q0 -20 23 0Q0 17 -23 0Z',gold)+stroke('M-20 0H20',ink,1.4),64*(1-u)+30*sin(u*4*PI))+
      (drift>0?dot(387,199,3,white):'')
  }

  function river(t){
    const route=u=>[30+740*u,150+70*cos(PI*2*u+.55)]
    const path=(lo,hi)=>group(85,i=>(i?'L':'M')+route(lo+(hi-lo)*i/84).join(' ')+' ')
    const u=t*.82+.09,[x,y]=route(u)
    const angle=Math.atan2(-140*PI*sin(2*PI*u+.55),740)*180/PI
    const bend=path(-.10,1.10)
    return shape('M0 0H800V292H0Z','#1a342e')+
      group(125,i=>dot(i*117%800,i*61%292,19+(i*13%38),i%3?'#476453':'#9a985e',.18))+
      stroke(bend,'#b9b37b',129,.75)+stroke(bend,'#284e4d',118)+
      group(16,i=>{
        const a=u-.05-i*.015
        if(a<0)return ''
        const [px,py]=route(a)
        return ring(px,py,6+i*1.35,jade,.8-i*.048)
      })+place(x,y,shape('M-39 0Q0 -23 42 0Q0 24 -39 0Z',white)+shape('M-29 0Q0 -17 31 0Q0 17 -29 0Z',ink)+
      stroke(`M${14*sin(12*PI*u)} -25L-9 0L${14*sin(12*PI*u)} 25`,gold,3)+dot(-8,0,8,gold),angle)
  }
  function cave(t){
    const rim=shape('M0 0H800V292H0ZM158 256L211 284 333 260 441 274 577 256 660 277 692 132 636 78 579 49 497 29 348 40 287 17 198 74 179 132 136 172Z',ink)
    const face=shape('M0 33L108 67 162 53 115 185 136 235 33 195ZM622 0L741 155 699 218 800 137V0Z','#0c1818')
    return mountains(t*11)+place(400,146+t*54,place(-400,-146,rim+face),0,.82+t*.86)+
      group(6,i=>place(320+i*34+90*t,108+sin(i)*15-55*t,stroke('M-10 -4Q-4 -5 0 0Q3 -6 11 -4',ink,2)))
  }
  function bounce(t){
    const path=(u,r)=>[50+700*u,148-r*(sin(4*PI*u)+.14*cos(8*PI*u))]
    const curve=(r,c)=>{
      const line=group(101,i=>(i?'L':'M')+path(i/100,r).join(' '))
      const [x,y]=path(t,r)
      return stroke(line,c,3)+dot(x,y,12,c,.23)+dot(x,y,6,c)
    }
    return shape('M0 0H800V292H0Z','#162b2a')+
      group(9,i=>stroke(`M${50+87.5*i} 25V267`,jade,1,.2))+
      stroke('M50 148H750',jade,1,.28)+stroke(`M${50+700*t} 24V268`,white,1.7,.8)+curve(94,jade)+curve(42,gold)
  }
  function stairs(t){
    const ground=shape('M0 258H192V227H311V196H430V165H549V134H668V103H800V300H0Z',ink)
    const pos=n=>[126+n*119,255-n*31]
    const step=Math.min(4,Math.floor(t*5)),p=5*t-step,[x,y]=pos(step)
    const arc=stroke(`M${x} ${y}q64 -124 119 -31`,white,1.8,.5)
    const shoe=(ax,ay,c)=>place(ax,ay,shape('M-21 0L-17 -12Q-4 -4 14 -7L27 -2V1H-21Z',c))
    return mountains()+ground+group(6,i=>{
      const [a,b]=pos(i)
      return stroke(`M${a-38} ${b+3}h102`,white,3,.6)+dot(a,b,4,white,.4)
    })+arc+shoe(x,y,t===1?jade:gold)+shoe(x+119*p,y-31*p-184*p*(1-p),t===1?gold:white)
  }
  function walkers(t){
    const x=174+440*t
    function person(x,s,steps,arm,color){
      const phase=t*steps,angle=PI*phase,bob=3*cos(2*angle)
      function leg(shift){
        // A planted foot stays in world space until the other foot takes the weight.
        const q=(phase+shift)%2,dx=(q<1?.5-q:q-1.5)*440/(steps*s)
        const lift=q<1?0:20*sin((q-1)*PI)
        const knee=dx*.45+10+lift*.5
        return stroke(`M0 ${-79+bob}L${knee} ${-40-lift*.65}L${dx} ${-5-lift}h9`,color,9,shift?.66:1)
      }
      return place(x,246,leg(1)+leg(0)+stroke(`M0 ${-80+bob}L4 ${-133+bob}`,color,22)+dot(6,-158+bob,17,color)+
        stroke(`M3 ${-129+bob}L${-17+19*sin(angle)} -97L${-2+37*sin(angle)} -72`,color,7,.64)+
        stroke(`M4 ${-129+bob}L${arm*.46} -105L${arm} ${-84/s}`,color,7),0,s)
    }
    return citadel()+shape('M0 236H800V300H0Z',ink)+stroke('M0 248H800',jade,1,.44)+
      person(x,1,8,59,white)+person(x+106,.68,12,-47/.68,jade)+dot(x+59,162,6,gold)
  }
  const drawings={
    'ta-xua':t=>meadow(t,false),rice:t=>meadow(t,true),'hoi-an':rowers,
    fansipan:bridge,lake,'trang-an':river,cave,poetry:bounce,tombs:stairs,hue:walkers
  }
  function render(){
    const t=Number(slider.value)/Number(slider.max)
    slider.style.setProperty('--progress',100*t+'%')
    if(svg)svg.innerHTML=drawings[currentFilm.id](t)
    else if($('.spread',lab))$('.spread>div',lab).style.setProperty('--open',t)
    else{
      const cue=cues[Number(slider.value)],play=$('.timeline-play')
      const title=$('span[lang='+lang()+']',cue).textContent
      const label=$('time',cue).textContent+' · '+title
      if(!$('.workbench img'))$('.workbench').append(new Image())
      const img=$('.workbench img')
      img.alt=label
      img.src=$('img[lang='+lang()+']',cue).src
      play.textContent=local(['Xem','Play'])+' '+label
      play.onclick=()=>playAt(Number(cue.dataset.time))
      slider.setAttribute('aria-valuetext',label)
    }
  }
  for(const key of $$('.layer-keys button',lab))key.onclick=()=>{
    const on=key.getAttribute('aria-pressed')==='true'
    key.setAttribute('aria-pressed',String(!on))
    $$('.spread img',lab)[key.dataset.layer].hidden=on
  }
  if(svg){
    const drag=e=>{
      const rect=svg.getBoundingClientRect()
      slider.value=Math.round(clamp((e.clientX-rect.left)/rect.width)*100)
      render()
    }
    svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);drag(e)}
    svg.onpointermove=e=>{if(svg.hasPointerCapture(e.pointerId))drag(e)}
  }
  slider.oninput=render
  document.addEventListener('locale',render)
  render()
  lab.hidden=false
})()
