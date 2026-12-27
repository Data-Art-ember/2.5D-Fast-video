// Each comparison uses two views stacked in the same video so playback never drifts.
const loops=new Set(),inView=new WeakSet(),toggle=$('.loop-control')
let motionOn=!calm.matches
const preferences=new Map()
const enabled=v=>preferences.get(v)??motionOn
function sync(v){
  if(enabled(v)&&inView.has(v)&&!document.hidden)v.play().catch(()=>{})
  else v.pause()
  v.refreshControls()
}
function addControls(el,v,draw){
  const parent=el.closest('figure')||el.parentElement
  const stage=$('.stage',parent)
  const bar=document.createElement('div')
  bar.className='controls'
  const phrasing=['Vị trí trong minh họa','Position in the excerpt']
  bar.innerHTML=`<button class="pause"></button>
    <input type="range" min="0" step="0.01" max="1" value="0" aria-label="${local(phrasing)}">
    <button class="rate" data-rate=".25">¼×</button>
    <button class="rate" data-rate=".5">½×</button>
    <button class="rate" data-rate="1" aria-pressed="true">1×</button>`
  ;(stage||el).after(bar)
  const play=$('.pause',bar),seek=$('input',bar)
  const rates=$$('.rate',bar)
  function updateLabels(){
    seek.setAttribute('aria-label',local(phrasing))
    for(const b of rates)b.setAttribute('aria-label',local(['Tốc độ phát','Playback speed'])+' '+b.textContent)
  }
  v.refreshControls=()=>{
    play.innerHTML=enabled(v)?both(['Tạm dừng','Pause']):both(['Phát','Play'])
    play.classList.toggle('paused',!enabled(v))
  }
  const select=on=>{preferences.set(v,on);sync(v)}
  play.onclick=()=>select(!enabled(v))
  for(const b of rates)b.onclick=()=>{
    v.playbackRate=Number(b.dataset.rate)
    for(const other of rates)other.setAttribute('aria-pressed',String(other===b))
    select(true)
  }
  v.addEventListener('loadedmetadata',()=>{seek.max=v.duration})
  v.addEventListener('timeupdate',()=>{if(!v.seeking){seek.value=v.currentTime;seek.style.setProperty('--progress',100*v.currentTime/v.duration+'%')}})
  v.addEventListener('seeked',()=>{if(draw)draw()})
  let pending=null
  v.addEventListener('loadedmetadata',()=>{
    if(pending!==null){
      v.currentTime=pending*v.duration
      pending=null
    }
  })
  function move(){
    select(false)
    if(v.readyState===0){
      pending=Number(seek.value)/Number(seek.max)
      v.preload='auto'
    }else v.currentTime=Number(seek.value)
  }
  seek.addEventListener('input',move)
  document.addEventListener('locale',updateLabels)
  updateLabels()
  if(!stage)return
  const presets=document.createElement('div')
  presets.className='compare'
  const divider=$('input',stage)
  const edits=parent.hasAttribute('data-edits')
  const options=[[100,edits?['Bản mới','Revised']:['Phim','Film']],[50,['Đặt cạnh nhau','Side by side']],[0,edits?['Bản đầu','Original']:['Sơ đồ','Drawing']]]
  presets.innerHTML=options.map(([p,t])=>`<button data-split="${p}">${both(t)}</button>`).join('')
  stage.before(presets)
  const choices=$$('button',presets)
  function indicate(){
    choices.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.split===divider.value)))
  }
  choices.forEach(b=>b.onclick=()=>{
    divider.value=b.dataset.split
    divider.dispatchEvent(new Event('input'))
  })
  divider.addEventListener('input',indicate)
  indicate()
}
function setMotion(on){
  preferences.clear()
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
    if(f.hasAttribute('data-edits'))$('.cut',f).hidden=['0','100'].includes(slider.value)
    slider.setAttribute('aria-valuetext',slider.value+'% '+local(f.hasAttribute('data-edits')?['bản mới','revised']:['phim','film']))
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
  addControls(f,v,draw)
  watch(f,v)
})
$$('video.loop').forEach(v=>{addControls(v,v);watch(v,v)})
toggle.hidden=!loops.size
toggle.onclick=()=>setMotion(!motionOn)
calm.addEventListener('change',e=>setMotion(!e.matches))
document.addEventListener('visibilitychange',()=>loops.forEach(sync))
addEventListener('pageshow',()=>loops.forEach(sync))
setMotion(motionOn)
