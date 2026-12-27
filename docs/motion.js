// Each comparison uses two views stacked in the same video so playback never drifts.
const loops=new Set(),inView=new WeakSet(),toggle=$('.loop-control')
let motionOn=!calm.matches
const sync=v=>motionOn && inView.has(v) && !document.hidden?v.play().catch(()=>{}):v.pause()
function setMotion(on){
  motionOn=on
  toggle.innerHTML=both(on?['Dừng minh họa','Pause studies']:['Phát minh họa','Play studies'])
  toggle.setAttribute('aria-pressed',String(!on))
  loops.forEach(sync)
}
const observer=new IntersectionObserver(entries=>entries.forEach(e=>{
  const v=e.target.studyVideo
  if(e.isIntersecting)inView.add(v)
  else inView.delete(v)
  sync(v)
}))
function watch(el,v){loops.add(v);el.studyVideo=v;observer.observe(el)}
$$('.look').forEach(f=>{
  const c=$('canvas',f),g=c.getContext('2d'),slider=$('input',f),still=$('[data-poster]',f)
  const v=Object.assign(document.createElement('video'),{muted:true,loop:true,playsInline:true,preload:'none',src:f.dataset.src})
  v.setAttribute('aria-hidden','true')
  v.tabIndex=-1
  v.className='source'
  $('.stage',f).append(v)
  function draw(){
    const s=v.readyState>1?v:still
    if(s===still&&!still.naturalWidth)return
    const w=s.videoWidth||s.naturalWidth,h=(s.videoHeight||s.naturalHeight)/2
    const x=Math.round(c.width*slider.value/100),split=w*x/c.width
    if(x>0)g.drawImage(s,0,0,split,h,0,0,x,c.height)
    if(x<c.width)g.drawImage(s,split,h,w-split,h,x,0,c.width-x,c.height)
  }
  function move(){
    f.style.setProperty('--x',slider.value+'%')
    slider.setAttribute('aria-valuetext',slider.value+'% '+local(['phim','film']))
    draw()
  }
  slider.addEventListener('input',move)
  document.addEventListener('locale',move)
  still.addEventListener('load',draw)
  v.addEventListener('loadeddata',draw)
  const next=v.requestVideoFrameCallback?fn=>v.requestVideoFrameCallback(fn):requestAnimationFrame
  let running=false
  const tick=()=>{draw();if(v.paused)running=false;else next(tick)}
  v.addEventListener('playing',()=>{if(!running){running=true;next(tick)}})
  move()
  watch(f,v)
})
$$('video.loop').forEach(v=>watch(v,v))
toggle.hidden=!loops.size
toggle.onclick=()=>setMotion(!motionOn)
calm.addEventListener('change',e=>setMotion(!e.matches))
document.addEventListener('visibilitychange',()=>loops.forEach(sync))
addEventListener('pageshow',()=>loops.forEach(sync))
setMotion(motionOn)
