const root = document.documentElement
const $ = (s, el=document) => el.querySelector(s)
const $$ = (s, el=document) => [...el.querySelectorAll(s)]
const onFilm = !!document.body.dataset.film
const base = onFilm ? '../' : ''
const repo = 'https://github.com/Data-Art-ember/2.5D-Fast-video'
const lang = () => root.lang === 'vi' ? 'vi' : 'en'
const local = pair => pair[lang()==='vi' ? 0 : 1]
const both = ([vi,en]) => `<span lang="vi">${vi}</span><span lang="en">${en}</span>`
const linkFilm = id => base+'films/'+id+'.html?lang='+lang()
const home = id => base+'index.html?lang='+lang()+'#'+id
const mediaURL = f => base+'media/'+(lang()==='vi' && f.viSource || f.source)+'.mp4'
const calm = matchMedia('(prefers-reduced-motion: reduce)')
const icons = {
  next:'<path d="M4 12h16m-7-7 7 7-7 7"/>',
  back:'<path d="M20 12H4m7-7-7 7 7 7"/>',
  down:'<path d="M12 3v18m7-7-7 7-7-7"/>',
  open:'<path d="M5 19 19 5M5 5h14v14"/>',
  play:'<path d="M5 3.7v16.6L20.5 12Z" stroke="currentColor" fill="currentColor"/>',
  close:'<path d="m5 5 14 14M5 19 19 5"/>',
  menu:'<path d="M2 8h20M2 16h20"/>',
  download:'<path d="M4 15v5h16v-5M12 3v13m-5-5 5 5 5-5"/>',
  github:'<path fill="currentColor" stroke="none" d="M12 .7A11.6 11.6 0 0 0 8.33 23.3c.58.1.79-.25.79-.56v-2.18c-3.22.7-3.9-1.37-3.9-1.37-.52-1.35-1.29-1.71-1.29-1.71-1.05-.72.08-.7.08-.7 1.17.08 1.78 1.2 1.78 1.2 1.03 1.77 2.72 1.26 3.39.97.1-.75.4-1.26.74-1.55-2.57-.29-5.28-1.29-5.28-5.73 0-1.27.46-2.3 1.2-3.12-.12-.3-.52-1.48.12-3.08 0 0 .98-.31 3.19 1.19a11.1 11.1 0 0 1 5.82 0c2.21-1.5 3.18-1.19 3.18-1.19.64 1.6.24 2.78.12 3.08.75.82 1.2 1.85 1.2 3.12 0 4.46-2.72 5.44-5.3 5.73.42.36.79 1.06.79 2.14v3.2c0 .31.21.67.8.56A11.6 11.6 0 0 0 12 .7Z"/>'
}
const icon = k => `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${icons[k]}</svg>`
const brand = `<a class="brand" href="${onFilm?home('top'):'#top'}" data-local><img width="38" height="36" alt="" src="${base}mark.svg">video-art</a>`
const sections = {gallery:['Thư viện phim','Films'],workflow:['Quy trình','Process'],techniques:['Kỹ thuật','Techniques'],install:['Cài đặt','Get started']}
const topbar = $('#site-header')
topbar.innerHTML = `${brand}
 <nav id="navigation">${Object.entries(sections).map(([id,title])=>`<a data-local href="${onFilm?home(id):'#'+id}">${both(title)}</a>`).join('')}</nav>
 <div class="tools">
 <div class="locales" role="group" aria-label="Language / Ngôn ngữ"><button data-lang="vi" aria-label="Tiếng Việt">VI</button><span aria-hidden="true">/</span><button data-lang="en" aria-label="English">EN</button></div>
 <a class="git" href="${repo}" aria-label="GitHub">${icon('github')}</a>
 <button class="menu" aria-controls="navigation" aria-expanded="false" aria-label="Menu">${icon('menu')}</button></div>`
$('#site-footer').innerHTML = `${brand}
 <div class="credits">${both(['Mã nguồn theo giấy phép MIT. Phim và hình ảnh có quyền sử dụng riêng.', 'Code under MIT. Films and images have separate terms.'])}
 <a href="${repo}/blob/main/NOTICE.md">${both(['Nguồn tư liệu','Credits'])} ${icon('open')}</a>
 </div><a href="https://akella.github.io/codevember-2026/">${both(['Cảm hứng từ','Inspired by'])} Codevember ${icon('open')}</a>`
const menu = $('.menu')
function showMenu(open){
  topbar.classList.toggle('expanded',open)
  menu.setAttribute('aria-expanded',String(open))
  menu.innerHTML=icon(open?'close':'menu')
}
menu.onclick=()=>showMenu(!topbar.classList.contains('expanded'))
document.addEventListener('click',e=>{if(!e.composedPath().includes(menu)&&topbar.classList.contains('expanded'))showMenu(false)})
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&topbar.classList.contains('expanded')){showMenu(false);menu.focus()}
})
function scrollBar(){topbar.classList.toggle('scrolled',scrollY>32)}
addEventListener('scroll',scrollBar,{passive:true})
scrollBar()
function localize(){
  $$('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.lang===lang())))
  $$('[data-vi]').forEach(el=>{
    const prop=el.tagName==='IMG'?'alt':'aria-label'
    el.dataset.en??=el.getAttribute(prop)
    el.setAttribute(prop,el.dataset[lang()])
  })
  $$('a[data-local]').forEach(a=>{
    if(a.getAttribute('href').startsWith('#'))return
    const u = new URL(a.href)
    u.searchParams.set('lang',lang())
    a.href=u.href
  })
  document.title=onFilm ? local(findFilm(document.body.dataset.film).title)+' · video-art' :
    local(['video-art · Từ ảnh tĩnh đến thước phim','video-art · From stills to film'])
  document.dispatchEvent(new Event('locale'))
}
$$('[data-lang]').forEach(b=>b.onclick=()=>{
  root.lang=b.dataset.lang
  try{localStorage.lang=lang()}catch{}
  const url=new URL(location.href)
  url.searchParams.set('lang',lang())
  history.replaceState(null,'',url)
  localize()
})
function playVideo(video){
  video.play().catch(()=>{if(!video.hidden)video.focus({preventScroll:true})})
}
function swapVideo(video,src){
  if(video.getAttribute('src')===src)return
  const t=video.currentTime, playing=!video.paused&&!video.ended
  const rate=video.playbackRate
  // A paused player with preload=none otherwise stays blank on a language change.
  if(t>0&&!playing&&video.preload==='none')video.preload='metadata'
  video.src=src
  video.playbackRate=rate
  if(t>0)video.currentTime=t
  if(playing)playVideo(video)
}
window.addEventListener('pagehide',()=>$$('video').forEach(v=>v.pause()))
