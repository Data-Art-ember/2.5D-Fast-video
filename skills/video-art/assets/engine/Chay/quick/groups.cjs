// The pencil brush uses save / clip(path) / paint / restore. Shade on one reusable
// transparent tile, then apply the moving contour once to the entire group.
const {createCanvas,Path2D}=require('@napi-rs/canvas')
module.exports=function grouped(main){
  let layer,tile,current=main,depth=0,x,y,w,h
  function clip(path){
    if(current!==main)return current.clip(path)
    const m=main.getTransform()
    const [left,top,right,bottom]=new Path2D(path).transform(m).getBounds()
    x=Math.floor(left)-2
    y=Math.floor(top)-2
    w=Math.ceil(right)-x+2
    h=Math.ceil(bottom)-y+2
    if(!tile || w>tile.width || h>tile.height){
      tile=createCanvas(Math.max(tile?.width||0,Math.ceil(w/128)*128),
                        Math.max(tile?.height||0,Math.ceil(h/128)*128))
      layer=tile.getContext('2d')
    }
    main.clip(path)
    layer.resetTransform()
    layer.clearRect(0,0,w,h)
    layer.setTransform(m.a,m.b,m.c,m.d,m.e-x,m.f-y)
    layer.lineCap=main.lineCap
    layer.lineJoin=main.lineJoin
    layer.globalAlpha=main.globalAlpha
    current=layer
    depth=0
  }
  function save(){
    if(current!==main)depth++
    current.save()
  }
  function restore(){
    if(current!==main && !depth){
      current=main
      main.resetTransform()
      main.globalAlpha=1
      main.drawImage(tile,0,0,w,h,x,y,w,h)
    }else if(current!==main)depth--
    current.restore()
  }
  // Route calls at paint time, including pose() calls bound before entering a clip.
  return new Proxy({clip,save,restore},{
    get(target,name){
      if(Object.hasOwn(target,name))return target[name]
      if(typeof current[name]!=='function')return current[name]
      return target[name]=(...args)=>current[name](...args)
    },
    set(target,key,value){current[key]=value;return true}
  })
}
