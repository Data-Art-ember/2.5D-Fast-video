const currentFilm=findFilm(document.body.dataset.film)
const film=$('.film'),cues=$$('.chapters button')
const start=document.createElement('button')
start.className='start-film'
start.setAttribute('aria-label','Watch full film')
start.dataset.vi='Xem trọn phim'
start.innerHTML=icon('play')
film.controls=false
film.insertAdjacentElement('afterend',start)
function activate(){
  start.hidden=true
  film.controls=true
  playVideo(film)
}
start.onclick=activate
film.addEventListener('play',()=>{start.hidden=true;film.controls=true})
const order=collection.indexOf(currentFilm)
const browse=(delta)=>{
  const item=collection[(order+delta+collection.length)%collection.length]
  const title=delta===1?['Phim tiếp theo','Next film']:['Phim trước','Previous film']
  return `<a data-local href="${linkFilm(item.id)}">
   <img loading="lazy" src="../stills/${item.id}.jpg" alt="">
   <div><small>${icon(delta===1?'next':'back')} ${both(title)}</small>
   <strong>${both(item.title)}</strong></div></a>`
}
$('#more-films').innerHTML=browse(-1)+browse(1)
document.addEventListener('locale',()=>{
  swapVideo(film,mediaURL(currentFilm))
  $('meta[name=description]').content=$('.lead [lang='+lang()+']').textContent
})
localize()
function markTime(){
  const active=cues.findLast(b=>film.currentTime>=Number(b.dataset.time))
  for(const button of cues){
    if(active===button)button.setAttribute('aria-current','true')
    else button.removeAttribute('aria-current')
  }
}
film.addEventListener('timeupdate',markTime)
function playAt(t){
  film.currentTime=t
  activate()
  const rect=film.getBoundingClientRect()
  if(rect.top<parseFloat(getComputedStyle(root).scrollPaddingTop)||rect.bottom>innerHeight){
    film.scrollIntoView({block:'center',behavior:'instant'})
  }
  film.focus({preventScroll:true})
}
cues.forEach(b=>b.onclick=()=>playAt(Number(b.dataset.time)))
$$('[data-jump]').forEach(b=>b.onclick=()=>playAt(Number(b.dataset.jump)))
film.addEventListener('error',()=>{
  if($('.backup',film.parentElement))return
  film.insertAdjacentHTML('afterend',`<a class="backup" href="${mediaURL(currentFilm)}">${both(['Mở trực tiếp tệp MP4','Open the MP4 directly'])} ↗</a>`)
})
film.addEventListener('loadeddata',()=>$('.backup',film.parentElement)?.remove())
if(location.hash){
  const focus=document.getElementById(location.hash.slice(1))
  if(focus)window.addEventListener('load',()=>focus.scrollIntoView({behavior:'instant'}),{once:true})
}
