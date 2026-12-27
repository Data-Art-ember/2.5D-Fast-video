// Bookmarks in earlier READMEs and posts still go to the same film or study.
const oldChapters = {
  bridge:'walk silk gust forest',rice:'stalks roots',lake:'bones leaf rower',cave:'arms swallows',
  'trang-an':'trang-egrets trang-rowing trang-ripple trang-sky',poetry:'motion-plant motion-ride motion-oar',
  tombs:'tombs-lens tombs-drops tombs-walk tombs-steps',hue:'hue-gnm hue-mocap hue-rain hue-petals'
}
function restoreBookmark(){
  const key=location.hash.slice(1)
  if(!key)return
  if(key==='fansipan')return location.replace(linkFilm('making'))
  for(const [id,anchors] of Object.entries(oldChapters)){
    if(key===id||anchors.split(' ').includes(key)){
      return location.replace(linkFilm(id)+(key===id?'':'#'+key))
    }
  }
  const jump={plan:'workflow',library:'techniques',gpu:'techniques',results:'techniques',speed:'techniques'}
  if(jump[key]){
    if(['gpu','results','speed'].includes(key))$('#rendering summary')?.click()
    document.getElementById(jump[key]).scrollIntoView()
  }
}
addEventListener('hashchange',restoreBookmark)
addEventListener('DOMContentLoaded',restoreBookmark)

const featured = collection.filter(item=>item.cover)
const screenBox = $('#screen')
const player = $('video',screenBox)
let current = 0
function feature(step){
  current=(current+step+featured.length)%featured.length
  const film=featured[current]
  const photo=$('.backdrop img')
  const url='stills/'+film.cover+'.jpg'
  if(photo.getAttribute('src')!==url){
    const img=new Image()
    img.alt=''
    img.onload=()=>{
      if(featured[current]!==film)return
      $('.backdrop').prepend(img)
      requestAnimationFrame(()=>{img.classList.add('current');photo.classList.remove('current')})
      setTimeout(()=>photo.remove(),800)
    }
    img.src=url
  }
  $('.backdrop').dataset.feature=film.id
  $('.attribution').innerHTML=`<a data-local href="${linkFilm(film.id)}">${both(film.title)} <span>·</span> ${stamp(film.duration)}</a>`
  $('#explore').href=linkFilm(film.id)
  $('#screen-more').href=linkFilm(film.id)
  $('#screen-name').innerHTML=both(film.title)
}
for(const [key,delta] of [['previous',-1],['forward',1]]){
  const control=$('.'+key)
  control.innerHTML=icon(delta>0?'next':'back')
  control.onclick=()=>feature(delta)
}
feature(0)
$('button',screenBox).innerHTML=icon('close')
$('button',screenBox).onclick=()=>screenBox.close()
screenBox.addEventListener('click',e=>{
  if(e.target===screenBox){
    const box=screenBox.getBoundingClientRect()
    if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)screenBox.close()
  }
})
screenBox.addEventListener('close',()=>{player.pause();player.removeAttribute('src');player.load()})
$('#watch').onclick=()=>{
  const film=featured[current]
  player.src=mediaURL(film)
  player.poster='stills/'+film.id+'.jpg'
  screenBox.showModal()
  playVideo(player)
}

const filters={all:['Tất cả','All films'],nature:['Thiên nhiên','Nature'],heritage:['Di sản','Heritage'],pencil:['Vẽ chì','Pencil'],studio:['Hậu trường','Studio']}
$('.filters').innerHTML=Object.entries(filters).map(([key,pair])=>
  `<button data-filter="${key}" aria-pressed="false">${both(pair)}</button>`).join('')
$('#films').innerHTML=collection.map((f,i)=>`
  <a href="${linkFilm(f.id)}" class="poster" data-local data-id="${f.id}" data-type="${f.category}" style="--pos:${f.focus||50}%">
    <img alt="" ${i>3?'loading="lazy"':''} decoding="async" src="stills/${f.id}.jpg" width="960" height="540">
    <span class="duration">${icon('play')} ${stamp(f.duration)}</span>
    <span class="poster-copy"><span class="number" aria-hidden="true">${pad(i+1)}</span>
    <strong>${both(f.title)}</strong></span><span class="corner">${icon('open')}</span>
  </a>`).join('')
const cards=$$('.poster')
let hoverTimer
function stopPreview(){
  clearTimeout(hoverTimer)
  $$('.poster video').forEach(v=>{v.pause();v.removeAttribute('src');v.load();v.remove()})
}
function preview(card){
  stopPreview()
  if(calm.matches||navigator.connection?.saveData||!matchMedia('(hover:hover)').matches)return
  hoverTimer=setTimeout(()=>{
    const vid=document.createElement('video')
    vid.muted=true;vid.loop=true;vid.playsInline=true
    vid.setAttribute('aria-hidden','true')
    vid.src='previews/'+card.dataset.id+'.mp4'
    vid.onplaying=()=>vid.classList.add('ready')
    card.prepend(vid)
    vid.play().catch(()=>vid.remove())
  },260)
}
cards.forEach(card=>{
  card.addEventListener('pointerenter',()=>preview(card))
  card.addEventListener('pointerleave',stopPreview)
  card.addEventListener('focus',()=>{if(card.matches(':focus-visible'))preview(card)})
  card.addEventListener('blur',stopPreview)
})
addEventListener('pagehide',stopPreview)
function filterFilms(category){
  stopPreview()
  const buttons=$$('[data-filter]')
  const valid=Object.hasOwn(filters,category) ? category : 'all'
  buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter===valid)))
  cards.forEach(c=>c.hidden=valid!=='all'&&c.dataset.type!==valid)
  $('#films').dataset.selection=valid
  $('#count').textContent=pad(cards.filter(c=>!c.hidden).length)
}
filterFilms(new URL(location).searchParams.get('category'))
$$('[data-filter]').forEach(b=>b.onclick=()=>{
  const url=new URL(location), key=b.dataset.filter
  if(key==='all')url.searchParams.delete('category')
  else url.searchParams.set('category',key)
  history.replaceState(null,'',url)
  filterFilms(key)
})
$('#copy').onclick=async()=>{
  let message
  try{
    await navigator.clipboard.writeText($('#cmd').textContent)
    message=['Đã sao chép lệnh.','Command copied.']
  }catch{
    getSelection().selectAllChildren($('#cmd'))
    message=['Đã chọn lệnh. Nhấn Ctrl+C hoặc ⌘C để sao chép.','Command selected. Press Ctrl+C or ⌘C to copy.']
  }
  $('#copied').innerHTML=both(message)
}
localize()
