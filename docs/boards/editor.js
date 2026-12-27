// One small trial in Process and the complete, editable shot lists in the film journals.
;(()=>{
  const board=$('[data-board]')
  const slug=board.dataset.board, sample=board.classList.contains('sample')
  const src=base+'boards/'+slug+'/'
  const shots=structuredClone(storyboardShots)
  const q=name=>$('.board-'+name,board)
  const txt=(vi,en)=>local([vi,en])
  const clock=t=>'00:'+t.toLocaleString(lang(),{minimumIntegerDigits:2,maximumFractionDigits:2})
  const decimal=t=>t.toFixed(2).replace('.',txt(',','.'))
  const label=(el,s)=>{el.setAttribute('aria-label',s);el.title=s}
  const expand='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6"/></svg>'
  const reset='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M4 4v6h6M4 10a8.1 8.1 0 1 1 .4 5"/></svg>'
  const pause='<svg aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-width="4"><path d="M8 4v16M16 4v16"/></svg>'
  let reviewing=false
  let scene=slug==='fansipan'?4:0,subject=0,fraction=0,frame=0,grid=false,sketch=false
  const current=()=>shots[scene]
  const active=()=>current().objects[subject]
  const modified=()=>active().pt.join()!==storyboardShots[scene].objects[subject].pt.join()
  const fanLink=$('.story-links a')
  // Pass only the end of the trial path through to the full storyboard.
  if(!sample&&slug==='fansipan'){
    const coords=new URLSearchParams(location.search).get('bridge')
    if(/^\d{1,4},\d{1,3}$/.test(coords)){
      const [x,y]=coords.split(',').map(Number)
      if(x<=1280&&y<=720)active().pt.splice(2,2,x,y)
    }
  }

  if(!sample){
    q('head').insertAdjacentHTML('beforeend',`<button class="board-save">${icon('download')} ${both(['Tải JSON','Save JSON'])}</button>`)
    board.insertAdjacentHTML('beforeend',`<div class="board-strip" role="group">
      ${shots.map((shot,i)=>`<button data-scene="${i}" aria-pressed="false"><img src="${src+shot.id}.webp" loading="lazy" alt=""><span>${shot.id}</span></button>`).join('')}
    </div>`)
  }
  board.insertAdjacentHTML('beforeend',`<div class="board-stage">
    <div class="board-player">
      <div class="board-photo">
        <img class="board-image" draggable="false" loading="lazy" alt="">
        <div class="board-grid" hidden></div>
        <svg class="board-map" viewBox="0 0 1280 720" tabindex="0" role="group"></svg>
        <span class="board-flag" hidden>${both(['Đã chỉnh','Edited'])}</span>
      </div>
      <div class="board-bar">
        <button class="board-play"></button>
        <input class="board-time" type="range" min="0" max="1000" value="0">
        <output class="board-elapsed"></output>
        <button class="board-reset">${reset}</button>
        ${sample?'':`<button class="board-expand">${expand}</button>`}
      </div>
    </div>
    ${sample?'':`<div class="board-notes">
      <div class="board-info"><h3 class="board-title"></h3><button class="board-watch">${icon('play')}<span></span></button></div>
      <div class="board-direction"></div>
      <div class="board-options">
        <select class="board-objects"></select>
        <button class="board-toggle" aria-pressed="false">${both(['Lưới','Grid'])} 3×3</button>
      </div>
      <div class="board-views">
        <button aria-pressed="true">${both(['Chuyển động','Motion'])}</button>
        <button aria-pressed="false">${both(['Cần kiểm tra','What to check'])}</button>
      </div>
      <div class="board-action" aria-live="polite"></div>
      <div class="board-hint"></div>
      <button class="board-draw" hidden></button>
    </div>`}
  </div>`)
  const path=motionPath(q('map'),{select:pickObject,change:refresh,stop:()=>{stop();seek(0)},edit})
  const slider=q('time')
  function seek(f){
    fraction=f
    slider.value=Math.round(f*1000)
    slider.style.setProperty('--played',f*100+'%')
    const t=decimal(f*current().seconds)+' / '+decimal(current().seconds)+' s'
    q('elapsed').textContent=t
    slider.setAttribute('aria-valuetext',t)
    path.progress(f)
  }
  function playText(){
    q('play').innerHTML=(frame?pause:icon('play'))+' '+(frame?txt('Dừng','Pause'):txt('Chạy thử','Preview'))
    label(q('play'),frame?txt('Dừng xem thử','Pause preview'):txt('Chạy thử đường đi','Preview path'))
  }
  function stop(){
    cancelAnimationFrame(frame)
    frame=0
    playText()
  }
  q('play').onclick=()=>{
    if(frame)return stop()
    const duration=current().seconds*1000
    const then=performance.now()-(fraction===1?0:fraction)*duration
    function tick(now){
      seek(Math.max(0,Math.min(1,(now-then)/duration)))
      if(fraction===1)return stop()
      frame=requestAnimationFrame(tick)
    }
    frame=requestAnimationFrame(tick)
    playText()
  }
  slider.oninput=()=>{stop();seek(slider.value/1000)}
  q('reset').onclick=()=>{
    current().objects=structuredClone(storyboardShots[scene].objects)
    pickObject(subject)
    if(!sample&&slug==='fansipan'&&scene===4){
      const url=new URL(location.href)
      url.searchParams.delete('bridge')
      history.replaceState(null,'',url)
    }
  }
  function edit(on){
    sketch=on
    path.drawNew(on)
    if(on)q('map').focus({preventScroll:true})
    refresh()
  }
  function refresh(){
    const item=active(),size=item.pt.length
    slider.disabled=q('play').disabled=size<4
    q('flag').hidden=!modified()
    if(sample){
      const url=new URL(fanLink.href)
      if(modified())url.searchParams.set('bridge',item.pt.slice(-2).join())
      else url.searchParams.delete('bridge')
      fanLink.href=url.href
      return
    }
    const action=reviewing?local(item.check):(modified()?txt('Chỉ dẫn gốc · ','Original cue · '):'')+local(item.action)
    if(q('action').textContent!==action)q('action').textContent=action
    q('draw').hidden=size>0&&!sketch
    q('draw').textContent=sketch?txt('Hủy vẽ','Cancel drawing'):txt('Vẽ đường thử','Draw a path')
    q('hint').textContent=sketch?
      txt('Kéo trên ảnh từ điểm đầu đến điểm cuối. Hoặc nhấn Enter rồi dùng phím mũi tên.','Drag from start to finish, or press Enter and use the arrow keys.'):
      size===0?txt('Bản gốc chỉ đánh dấu vùng này. Bạn có thể vẽ thêm đường đi.','The original marks this area only. You can add a path.'):
      size===2?txt('Điểm xanh giữ vật đứng yên. Kéo để đặt lại điểm.','The blue pin holds this object still. Drag to reposition it.'):
      txt('Kéo đầu mũi tên rồi bấm Chạy thử để xem chấm trắng đi theo đường vẽ.','Drag the arrowhead, then press Preview to follow the white dot along the path.')
  }
  function pickObject(i){
    subject=i
    stop()
    sketch=false
    path.show(current().objects,active(),sample)
    seek(0)
    describe()
  }
  function describe(){
    label(q('map'),local(active().name)+'. '+txt('Dùng phím mũi tên để di chuyển điểm.','Use the arrow keys to move the point.'))
    if(!sample)q('objects').value=String(subject)
    refresh()
  }
  function showGrid(){
    const cells=local(current().grid)
    q('grid').replaceChildren(...cells.map(note=>{
      const piece=document.createElement('span')
      piece.textContent=note
      return piece
    }))
    q('grid').hidden=!grid
    q('toggle').setAttribute('aria-pressed',String(grid))
  }
  function sceneText(){
    const shot=current()
    q('image').alt=local(shot.title)
    if(sample)return
    q('title').textContent=local(shot.title)
    $('span',q('watch')).textContent=txt('Xem phim','Watch')+' '+clock(shot.start)
    label(q('watch'),txt('Xem cảnh này trong phim gốc','Watch this shot in the original film')+' · '+clock(shot.start))
    q('direction').textContent=local(shot.camera)
    q('objects').replaceChildren(...shot.objects.map((item,i)=>new Option(item.id+'  ·  '+local(item.name),i)))
    $$('.board-strip button',board).forEach((b,i)=>{
      b.setAttribute('aria-pressed',String(i===scene))
      label(b,shots[i].id+' · '+local(shots[i].title))
    })
    showGrid()
  }
  function loadShot(i){
    scene=i
    q('image').src=src+current().id+'.jpg'
    sceneText()
    pickObject(0)
  }
  function translate(){
    label(slider,txt('Tiến độ trên đường đi','Path progress'))
    label(q('reset'),txt('Khôi phục toàn bộ cảnh này','Reset this shot'))
    if(!sample){
      label(q('objects'),txt('Chọn chi tiết trên ảnh','Choose a subject'))
      label(q('strip'),txt('Chọn cảnh','Select a shot'))
      label(q('toggle'),txt('Hiện hoặc ẩn lưới bố cục','Toggle composition grid'))
      label(q('expand'),txt('Mở rộng kịch bản','Enlarge storyboard'))
      label(q('save'),txt('Tải kịch bản của cả phim, gồm các chỉnh sửa','Download all shots, including your edits'))
    }
    sceneText()
    describe()
    playText()
    seek(fraction)
  }
  if(!sample){
    q('strip').onclick=e=>{
      const b=e.target.closest('[data-scene]')
      if(!b)return
      loadShot(Number(b.dataset.scene))
      b.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'})
    }
    const views=$$('button',q('views'))
    views.forEach((view,i)=>view.onclick=()=>{
      reviewing=i===1
      views.forEach(b=>b.setAttribute('aria-pressed',String(b===view)))
      refresh()
    })
    q('objects').onchange=e=>pickObject(Number(e.target.value))
    q('toggle').onclick=()=>{grid=!grid;showGrid()}
    q('draw').onclick=()=>edit(!sketch)
    q('save').onclick=()=>{
      const data=shots.map(shot=>{
        const objects=shot.objects.map(({id,name,action,pt,box})=>({id,name:local(name),action:local(action),pt,box}))
        const out={id:shot.id,title:local(shot.title),seconds:shot.seconds,objects}
        if(slug==='ta-xua')Object.assign(out,{start:shot.start,camera:local(shot.camera),grid:local(shot.grid)})
        return out
      })
      const link=document.createElement('a')
      link.download=slug+'-'+txt('chuyen-dong','motion')+'.json'
      link.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
      link.click()
      setTimeout(()=>URL.revokeObjectURL(link.href),2000)
    }
    const modal=document.createElement('dialog')
    modal.className='board-modal'
    modal.setAttribute('aria-labelledby','board-title')
    $('h2',board).id='board-title'
    const host=board.parentNode
    host.append(modal)
    function resize(open){
      if(open){
        host.style.minHeight=board.offsetHeight+'px'
        modal.append(board)
        modal.showModal()
      }else{
        modal.close()
        host.prepend(board)
        host.style.removeProperty('min-height')
      }
      q('expand').innerHTML=open?icon('close'):expand
      label(q('expand'),open?txt('Thu nhỏ','Collapse'):txt('Mở rộng kịch bản','Enlarge storyboard'))
      q('expand').focus({preventScroll:true})
    }
    q('expand').onclick=()=>resize(!modal.open)
    modal.oncancel=e=>{e.preventDefault();resize(false)}
    q('watch').onclick=()=>{
      stop()
      if(modal.open)resize(false)
      playAt(current().start)
    }
  }else{
    const wide=matchMedia('(min-width:931px)')
    const links=$('.story-links')
    function placeLinks(){
      if(wide.matches)$('.resources').prepend(links)
      else $('#storyboards').append(links)
    }
    wide.addEventListener('change',placeLinks)
    placeLinks()
    function reveal(){
      const details=$('#storyboards')
      details.open=true
      details.scrollIntoView({block:'start',behavior:'instant'})
    }
    $('.resources [href="#storyboards"]').onclick=()=>reveal()
    if(location.hash==='#storyboards')window.addEventListener('load',reveal,{once:true})
    addEventListener('hashchange',()=>{if(location.hash==='#storyboards')reveal()})
    $('#storyboards').addEventListener('toggle',e=>{if(!e.target.open)stop()})
    $$('.story-links a').forEach(a=>a.href=linkFilm(a.href.includes('ta-xua')?'ta-xua':'fansipan')+'#storyboard')
  }
  loadShot(scene)
  translate()
  document.addEventListener('locale',translate)
  window.addEventListener('pagehide',stop)
})()
