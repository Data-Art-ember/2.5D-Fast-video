const root=document.documentElement,$=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)]

// ---- language
const feature=$('#fansipan video')
const langs=$$('[data-lang]')
$$('[data-vi]').forEach(e=>{e.attr=e.tagName==='IMG'?'alt':'aria-label';e.en=e.getAttribute(e.attr)})
function language(l){
 root.lang=l
 const src='media/fansipan-'+l+'.mp4'
 if(feature.getAttribute('src')!==src){
  const time=feature.currentTime,playing=!feature.paused&&!feature.ended
  feature.src=src
  if(time>0&&time<90)feature.currentTime=time
  if(playing)feature.play().catch(()=>{})
 }
 langs.forEach(b=>b.setAttribute('aria-pressed',b.dataset.lang===l))
 document.title='2.5D-Fast-video · '+(l==='vi'?'Làm phim từ ảnh bằng code':'Animate a photo with code')
 $$('[data-vi]').forEach(e=>e.setAttribute(e.attr,l==='vi'?e.dataset.vi:e.en))
}
language(root.lang)
langs.forEach(b=>b.addEventListener('click',()=>{language(b.dataset.lang);try{localStorage.lang=b.dataset.lang}catch{}
 const u=new URL(location);u.searchParams.set('lang',b.dataset.lang);history.replaceState(null,'',u)}))

// ---- motion: everything that moves by itself obeys one button
const calm=matchMedia('(prefers-reduced-motion: reduce)'),loops=new Set(),seen=new WeakSet()
let moving=!calm.matches
const sync=v=>moving&&seen.has(v)?v.play().catch(()=>{}):v.pause()
function motion(on){moving=on;root.classList.toggle('still',!on);loops.forEach(sync)}
const near=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target.loop_;e.isIntersecting?seen.add(v):seen.delete(v);sync(v)}),{rootMargin:'120px 0px'})
const watch=(el,v)=>{loops.add(v);el.loop_=v;near.observe(el)}
$('#motion').addEventListener('click',()=>motion(!moving))
calm.addEventListener('change',e=>motion(!e.matches))

// ---- film over drawing: one file holds both halves, stacked, so they can never drift apart
$$('.look').forEach(f=>{
 const c=$('canvas',f),g=c.getContext('2d'),slider=$('input',f),still=$('[data-poster]',f),W=c.width,H=c.height
 const v=Object.assign(document.createElement('video'),{muted:true,loop:true,playsInline:true,preload:'none',src:f.dataset.src})
 v.setAttribute('aria-hidden','true');v.tabIndex=-1;v.className='source';$('.stage',f).append(v)
 function draw(){
  const s=v.readyState>1?v:still;if(s===still&&!still.naturalWidth)return
  const sw=s.videoWidth||s.naturalWidth,sh=(s.videoHeight||s.naturalHeight)/2,x=Math.round(W*slider.value/100)
  if(x>0)g.drawImage(s,0,0,sw*x/W,sh,0,0,x,H)
  if(x<W)g.drawImage(s,sw*x/W,sh,sw*(1-x/W),sh,x,0,W-x,H)
 }
 const move=()=>{f.style.setProperty('--x',slider.value+'%');slider.setAttribute('aria-valuetext',slider.value+'% '+(root.lang==='vi'?'phim':'film'));draw()}
 slider.addEventListener('input',move)
 still.addEventListener('load',draw);v.addEventListener('loadeddata',draw)
 const next=v.requestVideoFrameCallback?fn=>v.requestVideoFrameCallback(fn):requestAnimationFrame
 let run=0;const tick=()=>{draw();v.paused?run=0:next(tick)}
 v.addEventListener('play',()=>{if(!run){run=1;next(tick)}})
 move();watch(f,v)
})
$$('video.loop').forEach(v=>watch(v,v))

// ---- the painting opens by itself once, then it is yours
const deck=$('#deck'),pull=$('#pull'),open=()=>deck.style.setProperty('--open',pull.value/100)
let touched=false
pull.addEventListener('input',()=>{touched=true;open()})
new IntersectionObserver((es,o)=>{
 if(!es[0].isIntersecting)return;o.disconnect()
 if(!moving){pull.value=75;return open()}
 let t0;requestAnimationFrame(function step(t){t0??=t;const k=Math.min(1,(t-t0)/2200);if(touched)return
  pull.value=75*(k<.5?4*k**3:1-(2-2*k)**3/2);open();if(k<1)requestAnimationFrame(step)})
},{threshold:.35}).observe(deck)

// ---- full films with sound: one at a time
const films=$$('video.film')
films.forEach(v=>v.addEventListener('play',()=>films.forEach(o=>o!==v&&o.pause())))
$$('.switch').forEach(s=>s.addEventListener('change',()=>$('video.film',s.parentNode).pause()))
// Safari and Firefox fetch lazy posters early: hold them back until the film is near.
if(!Object.hasOwn(HTMLMediaElement.prototype,'loading')){
 const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.poster=e.target.dataset.poster;io.unobserve(e.target)}}),{rootMargin:'600px 0px'})
 $$('video[loading]').forEach(v=>{v.dataset.poster=v.getAttribute('poster');v.removeAttribute('poster');io.observe(v)})
}
motion(moving)

// ---- contents: mark the screen crossing the middle of the window, and lend its night to the page
const toc=$('.toc'),marks=$$('a',toc)
function mark(scene){
 const id=scene.id,a=marks.find(m=>m.hash==='#'+id)
 marks.forEach(m=>m===a?m.setAttribute('aria-current','true'):m.removeAttribute('aria-current'))
 root.dataset.chapter=scene.closest('article')?.className||''
 const top=a.closest('.toc>ol>li')
 if(toc.scrollWidth>toc.clientWidth)toc.scrollTo({left:top.offsetLeft-toc.clientWidth/2+top.offsetWidth/2,behavior:calm.matches?'auto':'smooth'})
}
// Scenes are only as tall as their content, so the last ones may never reach the line: the page end settles it.
const scenes=$$('.scene'),line=()=>innerHeight*.4
function where(){const end=innerHeight+scrollY>=root.scrollHeight-2
 const target=end&&scenes.find(s=>'#'+s.id===location.hash)
 const selected=target&&target.getBoundingClientRect().top>=parseFloat(getComputedStyle(root).scrollPaddingTop)-1
 mark(end?(selected?target:scenes.at(-1)):scenes.findLast(s=>s.getBoundingClientRect().top<=line())||scenes[0])}
addEventListener('hashchange',where)
addEventListener('scroll',where,{passive:true});addEventListener('resize',where);where()

$('#copy').addEventListener('click',async()=>{
 const vi=root.lang==='vi';let m
 try{await navigator.clipboard.writeText($('#cmd').textContent);m=vi?'Đã chép lệnh.':'Copied.'}
 catch{getSelection().selectAllChildren($('#cmd'));m=vi?'Đã chọn lệnh. Nhấn Ctrl+C hoặc ⌘C để sao chép.':'The command is selected. Press your copy shortcut.'}
 $('#copied').textContent=m
})

const chapters=$$('#fansipan [data-time]')
chapters.forEach(button=>button.addEventListener('click',()=>{
 feature.currentTime=Number(button.dataset.time)
 feature.play().catch(()=>feature.focus())
 if(feature.getBoundingClientRect().top<64)feature.scrollIntoView({block:'center'})
}))
feature.addEventListener('timeupdate',()=>{
 const active=feature.currentTime<82&&chapters.findLast(b=>feature.currentTime>=Number(b.dataset.time))
 chapters.forEach(b=>b===active?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'))
})
