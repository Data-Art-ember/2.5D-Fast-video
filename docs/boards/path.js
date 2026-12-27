// Both storyboards use a 1280 × 720 drawing plane. Selection boxes are fractions of the still.
function motionPath(svg,{select,change,edit,stop}){
  const clamp=(x,max)=>Math.max(0,Math.min(max,x))
  const area=([l,t,r,b])=>(r-l)*(b-t)
  const colour='#ffda80'
  let chosen,objects,drag,sketch=false,cycle='',sample=false
  // Some tracked steps are only a few screen pixels. Magnify the trace,
  // keeping the handles and exported coordinates on the original image.
  function detail(points){
    if(points.length!==8||sample)return ''
    const xs=points.filter((_,i)=>i%2===0),ys=points.filter((_,i)=>i%2===1)
    const left=Math.min(...xs),top=Math.min(...ys)
    const w=Math.max(...xs)-left,h=Math.max(...ys)-top
    const scale=Math.min(16,Math.floor(176/w),Math.floor(89/h))
    if(scale<2||w+h===0)return ''
    const zoom=points.map((v,i)=>i%2===0?112+(v-left-w/2)*scale:84+(v-top-h/2)*scale)
    const [x,y]=zoom.slice(-2)
    return `<g class="board-detail" transform="translate(24 24)" pointer-events="none">
      <rect width="224" height="153" rx="14" fill="#121411dd"/>
      <text x="14" y="35" fill="#fff" font-size="27">×${scale}</text>
      <polyline fill="none" stroke="${colour}" stroke-linejoin="round" stroke-width="6" points="${zoom}"/>
      <circle cx="${x}" cy="${y}" r="10" fill="${colour}"/>
      <circle class="board-dot" r="12" fill="white" stroke="#352510" stroke-width="3"/>
    </g>`
  }
  let traces=[]
  function draw(){
    const coords=chosen.pt,n=coords.length
    const [l,t,r,b]=chosen.box
    const [x,y]=coords.slice(-2)
    const angle=n>2 ? Math.atan2(y-coords[n-3],x-coords[n-4])*180/Math.PI : 0
    const accent=n===2?'#baf4ed':colour
    const handle=n>2?
      `<g transform="translate(${x} ${y}) rotate(${angle})">
        <circle r="24" fill="${accent}" stroke="#241b13" stroke-width="4"/>
        <path d="M-9 -12 L14 0 -9 12 -4 0Z" fill="#241b13"/>
      </g>` : n?`<circle cx="${x}" cy="${y}" r="19" fill="${accent}" stroke="#102528" stroke-width="5"/>`:''
    svg.innerHTML=`${sample?'':`<rect x="${l*1280}" y="${t*720}" width="${(r-l)*1280}" height="${(b-t)*720}"
      fill="none" stroke="${accent}" stroke-width="3" stroke-dasharray="11 7"/>`}
      ${n>2?`<g stroke-linecap="round" stroke-linejoin="round" fill="none">
        <polyline stroke="#201806" stroke-opacity=".82" stroke-width="13" points="${coords}"/>
        <polyline stroke="${accent}" stroke-width="7" points="${coords}"/>
        <circle cx="${coords[0]}" cy="${coords[1]}" r="12" fill="#211b0e" stroke="${accent}" stroke-width="6"/>
      </g>`:''}
      ${n?`<g class="board-handle">${handle}<circle cx="${x}" cy="${y}" r="42" fill="transparent"/></g>`:''}
      ${n>2?'<circle class="board-dot" r="12" fill="white" stroke="#352510" stroke-width="4" pointer-events="none"/>':''}
      ${detail(coords)}`
    traces=[...svg.querySelectorAll('.board-dot')].map(dot=>{
      const line=dot.parentNode.querySelector('polyline')
      return {dot,line,length:line.getTotalLength()}
    })
    svg.classList.toggle('drawing',sketch)
    progress(0)
  }
  function progress(f){
    for(const {line,length,dot} of traces){
      const point=line.getPointAtLength(length*f)
      dot.setAttribute('cx',point.x)
      dot.setAttribute('cy',point.y)
    }
  }
  function coords(e){
    const r=svg.getBoundingClientRect()
    return [clamp(Math.round((e.clientX-r.left)*1280/r.width),1280),
            clamp(Math.round((e.clientY-r.top)*720/r.height),720)]
  }
  function pick(x,y){
    const hits=objects.filter(({box:[l,t,r,b]})=>l<=x/1280&&x/1280<=r&&t<=y/720&&y/720<=b)
      .sort((a,b)=>area(a.box)-area(b.box))
    if(!hits.length)return
    const ids=hits.map(a=>a.id).join(',')
    const index=ids===cycle?(hits.indexOf(chosen)+1)%hits.length:0
    cycle=ids
    select(objects.indexOf(hits[index]))
  }
  // Let a swipe scroll the page unless it starts a path edit.
  svg.addEventListener("touchstart",e=>{if(drag&&e.cancelable)e.preventDefault()},{passive:false})
  svg.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return
    const [x,y]=coords(e)
    const [endX,endY]=chosen.pt.slice(-2)
    const radius=Math.max(42,22*1280/svg.getBoundingClientRect().width)
    const handle=Math.hypot(x-endX,y-endY)<=radius
    if(!sketch&&!handle){
      if(!sample)pick(x,y)
      return
    }
    e.preventDefault()
    stop()
    svg.setPointerCapture(e.pointerId)
    drag={pointer:e.pointerId,x,y,before:chosen.pt.slice()}
  }
  svg.onpointermove=e=>{
    if(!drag||e.pointerId!==drag.pointer)return
    const [x,y]=coords(e)
    if(sketch)chosen.pt=[drag.x,drag.y,x,y]
    else chosen.pt.splice(-2,2,x,y)
    draw()
    change()
  }
  function release(e){
    if(!drag||e.pointerId!==drag.pointer)return
    if(e.type==='pointercancel')chosen.pt=drag.before
    if(sketch&&chosen.pt.length===4)edit(false)
    drag=null
    draw()
    change()
  }
  svg.onpointerup=svg.onpointercancel=svg.onlostpointercapture=release
  svg.onkeydown=e=>{
    if(e.key==='Escape'&&sketch){
      e.preventDefault()
      edit(false)
      return
    }
    if(e.key==='Enter'&&sketch){
      e.preventDefault()
      const [l,t,r,b]=chosen.box
      const x=Math.round((l+r)*640),y=Math.round((t+b)*360)
      chosen.pt=[x,y,x+(x<=1150?96:-96),y]
      edit(false)
      change()
      return
    }
    const offset={ArrowRight:[1,0],ArrowLeft:[-1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key]
    if(!offset||chosen.pt.length===0||sketch)return
    e.preventDefault()
    stop()
    const [x,y]=chosen.pt.slice(-2),step=e.shiftKey?20:4
    chosen.pt.splice(-2,2,clamp(x+offset[0]*step,1280),clamp(y+offset[1]*step,720))
    draw()
    change()
  }
  return {
    show(group,item,preview){
      if(objects!==group)cycle=''
      objects=group
      chosen=item
      drag=null
      sketch=false
      sample=preview
      draw()
    },
    drawNew(active){sketch=active;draw()},
    progress
  }
}
