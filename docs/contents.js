// Keep the reading position visible even when the chapter list is taller than the screen.
;(()=>{
  const sidebar=$('.rail-menu')
  const reveal=$('.reveal'),name=$('.active-name')
  const links=$$('#contents a')
  const sections=links.map(a=>document.getElementById(a.hash.slice(1)))
  const compact=matchMedia('(max-width:900px)')
  let current=-1,queued=false
  function show(on){
    reveal.setAttribute('aria-expanded',String(on))
    if(on)links[current]?.scrollIntoView({block:'nearest',behavior:'instant'})
  }
  function highlight(){
    queued=false
    const top=parseFloat(getComputedStyle(root).scrollPaddingTop)
    const edge=top+Math.max(25,Math.min(126,(innerHeight-top)*.19))
    let ix=Math.max(0,sections.findLastIndex(s=>s.getBoundingClientRect().top<=edge))
    // On tall screens two links can land at the same bottom scroll position.
    if(innerHeight+scrollY>root.scrollHeight-3){
      const target=links.findIndex(a=>a.hash===location.hash)
      ix=target>=0&&sections[target].getBoundingClientRect().top>=top-2?target:links.length-1
    }
    if(ix===current)return
    links[current]?.removeAttribute('aria-current')
    const link=links[ix]
    link.setAttribute('aria-current','location')
    name.innerHTML=link.innerHTML
    current=ix
    if(compact.matches)return
    const a=link.getBoundingClientRect(),b=sidebar.getBoundingClientRect()
    if(a.top<b.top||a.bottom>b.bottom)sidebar.scrollTop+=a.top-b.top-60
    if(ix===0)sidebar.scrollTop=0
  }
  function refresh(){
    if(!queued)requestAnimationFrame(highlight)
    queued=true
  }
  reveal.hidden=false
  reveal.onclick=()=>show(reveal.getAttribute('aria-expanded')!=='true')
  links.forEach((a,i)=>a.addEventListener('click',()=>{
    show(false)
    sections[i].tabIndex=-1
    sections[i].focus({preventScroll:true})
  }))
  document.addEventListener('click',e=>{if(!sidebar.contains(e.target))show(false)})
  document.addEventListener('focusin',e=>{if(!sidebar.contains(e.target))show(false)})
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&reveal.getAttribute('aria-expanded')==='true'){
      show(false)
      reveal.focus({preventScroll:true})
    }
  })
  compact.addEventListener('change',()=>show(false))
  addEventListener('hashchange',refresh)
  addEventListener('scroll',refresh,{passive:true})
  addEventListener('resize',refresh)
  addEventListener('pageshow',refresh)
  // Keep the same passage in view when the translation wraps differently.
  $('.locales').addEventListener('click',e=>{
    if(!e.target.closest('[data-lang]')||current<1)return
    const anchor=sections[current]
    const y=anchor.getBoundingClientRect().top
    requestAnimationFrame(()=>{
      const shift=anchor.getBoundingClientRect().top-y
      if(shift)scrollBy({top:shift,behavior:'instant'})
      refresh()
    })
  },true)
  document.addEventListener('locale',refresh)
  new ResizeObserver(refresh).observe($('article'))
  highlight()
})()
