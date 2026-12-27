// Pass point edits to the other language in this tab, without storing the artwork.
;(() => {
  const key='video-art.fansipan.switch'
  const locale=document.documentElement.lang
  const switcher=document.getElementById('switch-lang')
  try {
    const saved=JSON.parse(sessionStorage.getItem(key)||'null')
    sessionStorage.removeItem(key)
    if(saved && saved.target===locale){
      data.forEach((shot,i)=>shot.objects.forEach(o=>{
        const pts=saved.positions[i]?.[o.id]
        if(!Array.isArray(pts)||pts.length!==o.pt.length||!pts.every(x=>Number.isFinite(x)&&x>=0&&x<=1280))return
        if(pts.length===4 && pts.some((x,j)=>x!==o.pt[j]))o.action=locale==='vi'?'Hướng đã chỉnh':'Edited path'
        o.pt=pts
      }))
      if(data[saved.scene]?.objects[saved.index]){
        openShot(saved.scene)
        choose(saved.index)
        progress=Math.max(0,Math.min(1,Number(saved.progress)||0))
        q('input').value=progress*100
        draw()
      }
    }
  } catch {}
  switcher.addEventListener('click',()=>{
    const target=locale==='vi'?'en':'vi'
    const positions=data.map(shot=>Object.fromEntries(shot.objects.map(o=>[o.id,o.pt])))
    try{
      sessionStorage.setItem(key,JSON.stringify({target,positions,scene,index,progress}))
      localStorage.lang=target
    }catch{}
  })
})()
