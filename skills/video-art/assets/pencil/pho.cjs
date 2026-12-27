// Side elevation, in the same coordinates as the moving street.
module.exports = function street(p) {
  const {ctx:c}=p
  const r=(a,b)=>p.r(a,b), pick=a=>a[Math.floor(r(0,a.length))]
  const ink='#63584b', sepia='#8b735a', light='#f9eccd', shade='#65554244'
  const timber='#856d55', green='#74877a', deep='#57665f', dust='#efe2c8'
  const line=(x,y,u,v,k=ink,w=.8)=>p.line(x,y,u,v,k,w)
  const poly=(a,f,k=ink,w=.9)=>p.poly(a,f,k,w)
  const oval=(x,y,w,h,f,k=ink,t=.7)=>p.oval(x,y,w,h,f,k,t)
  const path=(a,f,k=ink,w=.9)=>p.path(a,f,k,w)
  function rect(x,y,w,h,f,k=ink,t=.9){
    poly([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,k,t)
  }
  function hatch(x,y,w,h,d=4,k=shade){
    for(let i=1;i<w+h;i+=r(d*.75,d*1.3)){
      const a=Math.max(0,i-h),b=Math.min(w,i)
      line(x+a,y+i-a,x+b,y+i-b,k,r(.35,.92))
    }
  }
  function bloom(x,y,w,h,f,n=9){
    const pts=[]
    for(let i=0;i<n;i++){
      const a=i*2*Math.PI/n
      pts.push([x+w*Math.cos(a)*r(.64,1.2),y+h*Math.sin(a)*r(.64,1.2)])
    }
    poly(pts,f,null)
  }
  function stucco(x,y,w,h,f){
    rect(x,y,w,h,f)
    for(let i=0;i<w*.65;i++){
      const a=r(x+6,x+w-6),b=r(y+12,y+h-12)
      bloom(a,b,r(2,20),r(3,17),pick(['#fff8db27','#936d4020','#fff8da42','#ac75421c']))
      if(i%6===0)hatch(a,b,10,6,2.6,'#86613c57')
    }
    for(let i=0;i<8;i++){
      const a=r(x,x+w-24),b=r(y+50,y+h-60)
      path(`M${a} ${b}l4 9 -2 4 8 4 -3 11 9 13 m-9 -13 l-7 4`,null,'#7856356b',.6)
    }
    rect(x,y+h-34,w,34,'#a69c86')
    for(let i=x+6;i<x+w;i+=r(31,66)){
      line(i,y+h-33,i-1,y+h,sepia)
      hatch(i,y+h-14,20,13,3.1)
    }
    line(x,y+h-31,x+w,y+h-31,light)
  }
  function roof(x,y,w,h){
    const rows=Math.round(h/12), dy=h/rows
    rect(x,y+h,w,19,'#76604d')
    for(let a=x+11;a<x+w;a+=35){
      rect(a-5,y+h,10,25,'#a38a68')
      rect(a-7,y+h+6,14,5,'#bfaa86')
      hatch(a-5,y+h+13,10,10,2.2,ink)
    }
    rect(x-3,y+h-4,w+6,7,'#674e40')
    for(let i=0;i<rows;i++){
      const b=y+i*dy, left=x+17*(1-i/rows),span=w-2*(left-x)
      const n=Math.round(w/19),dx=span/n
      for(let j=0;j<n;j++){
        const a=left+j*dx,t=b+dy+r(-1,1)
        const f=pick(['#b28c73','#b99175','#ba9d83','#c8a386','#a47b66','#bf9476'])
        path(`M${a} ${b-3}h${dx} L${a+dx+.5} ${t} q${-dx/2} 5 ${-dx-1} 0Z`,f,'#70574b',.68)
        line(a+1,b,a+.3,t,light,.6)
        line(a+3,b,a+2,t,'#64423894',1.5)
        if(r(0,1)<.46)hatch(a+5,t-6,9,6,2.4,'#6a42388a')
        if(i===rows-1)oval(a,t,4.5,4,'#b99579',ink)
      }
    }
    rect(x+12,y-5,w-24,7,'#a38368')
    line(x+14,y-4,x+w-15,y-4,light)
    for(const a of [x+12,x+w-12]){
      rect(a-5,y-11,10,h+14,'#967b67')
      line(a-2,y-10,a-2,y+h,light)
      rect(a-7,y-13,14,5,'#bd9f79')
    }
  }
  function shutter(x,y,w,h,f){
    rect(x,y,w,h,f)
    for(const [a,b] of [[y+6,h*.63],[y+h*.63+12,h*.37-18]]){
      rect(x+5,a,w-10,b,null,ink)
      line(x+7,a+2,x+7,a+b,light,.6)
      for(let j=a+5;j<a+b-1;j+=6){
        line(x+8,j,x+w-7,j-.5,'#4e574db5',1.3)
        line(x+8,j+1,x+w-7,j+.5,'#f0edcdaa',.85)
      }
    }
    for(let j=0;j<20;j++){
      const u=r(x+3,x+w-3),v=r(y+3,y+h-14)
      line(u,v,u+r(-1,1),v+r(3,13),pick([shade,'#fbebbc8e']),r(.4,1.1))
    }
    for(const v of [y+14,y+h-24])rect(x,v,9,4,ink)
  }
  function opening(x,y,w,h,f,kind){
    rect(x-9,y-8,w+18,h+14,'#c8ae87')
    rect(x-5,y-4,w+10,h+10,timber)
    rect(x,y,w,h,'#685e50')
    const high=y+32,base=y+h
    for(let a=x+12;a<x+w-11;a+=22){
      poly([[a,y+3],[a+10,y+14],[a,y+25],[a-10,y+14]],null,'#c4af86',1.6)
      oval(a,y+14,3,3,'#ddca9b')
    }
    rect(x,high-5,w,5,f)
    if(kind==='cafe'){
      rect(x+5,high+6,w-10,h-40,'#807764')
      hatch(x+5,high+6,w-10,55,3,ink)
      for(let i=0;i<2;i++){
        const b=high+39+i*34
        rect(x+9,b,w-18,4,timber)
        for(let a=x+16;a<x+w-15;a+=r(14,23)){
          const tall=r(9,19),col=pick([dust,'#a58a68',green])
          rect(a-5,b-tall,10,tall,col)
          rect(a-2,b-tall-6,4,6,col)
          line(a-3,b-tall+2,a-3,b-2,light)
        }
      }
      for(let a=x;a<x+w-1;a+=16)rect(a,base-66,Math.min(16,x+w-a),66,timber)
      rect(x-7,base-72,w+14,8,'#b99770')
      line(x-6,base-71,x+w+6,base-71,light)
    }else{
      const n=kind==='door'?4:3
      for(let i=0;i<n;i++){
        const a=x+i*w/n,s=w/n
        if(kind==='door'&&i===2){hatch(a,high,s,h-32,4,ink);continue}
        if(kind==='window'){shutter(a,high,s,h-32,f);continue}
        rect(a,high,s,h-32,f)
        rect(a+5,high+7,s-10,h-122,'#68706a')
        for(let u=a+10;u<a+s-6;u+=7)line(u,high+8,u,base-84,'#bfaf8b',1.5)
        for(let j=0;j<2;j++){
          rect(a+6,base-75+j*35,s-12,28,null)
          rect(a+9,base-72+j*35,s-18,22,null,'#d2c298')
        }
        oval(a+s-7,base-92,2.5,3,'#ccab6b')
      }
    }
    rect(x-11,base,w+22,7,'#c6b8a2')
    hatch(x-10,base+7,w+20,10,3)
  }
  function awning(x,y,w,f){
    const n=Math.round(w/21)
    for(let i=0;i<n;i++){
      const a=x+i*w/n,d=w/n,u=a+(i/n-.5)*32,b=y+57+Math.sin(i*.86)*1.7
      const col=i%2?'#deccab':f
      poly([[a,y],[a+d,y],[u+d+2,b],[u,b]],col)
      line(a+3,y+2,u+3,b-2,'#fcf6d875')
      path(`M${u} ${b} h${d+2}v9 q${-d/2} 12 ${-d-2} 0Z`,col)
      hatch(u,b,d,7,3)
    }
    line(x-4,y,x+w+4,y,ink,2.4)
  }
  function leaf(x,y,dx,dy,k){
    const a=x+dx/2,b=y+dy/2
    path(`M${x} ${y}Q${a-dy*.23} ${b+dx*.23} ${x+dx} ${y+dy} Q${a+dy*.29} ${b-dx*.29} ${x} ${y}`,k,'#5656419e',.45)
    line(x,y,x+dx*.75,y+dy*.75,'#eddab493',.52)
  }
  function vine(x,y,s){
    const branches=[]
    for(let i=0;i<9;i++){
      const a=x+r(-66,204)*s,b=y+r(-32,63),v=x+r(-41,28)
      path(`M${x+r(-6,6)} 512 Q${v} 335 ${v} ${y+53} Q${v} ${y-24} ${a} ${b}`,null,timber,r(1.5,4))
      branches.push([a,b],[v,y+42])
    }
    for(const [a,b] of branches){
      bloom(a,b,39,31,'#8283576b')
      for(let i=0;i<46;i++)leaf(a+r(-41,41),b+r(-27,27),r(-18,18),r(-15,18),pick(['#a1a078','#858860','#686e50','#b2ad7a']))
      for(let i=0;i<5;i++){
        const u=a+r(-42,42),v=b+r(-31,20)
        for(let j=0;j<14;j++){
          const q=u+r(-13,13),t=v+r(-8,15)
          bloom(q,t,5,5,pick(['#b06462','#d78c7b','#d39790','#a45b67','#ddaa95']),5)
          line(q,t,q+3,t-3,'#7e384476',.6)
        }
        oval(u,v,1,1,light,null)
      }
    }
  }
  function jar(x,y,s){
    for(let i=0;i<15;i++){
      const a=x+r(-43,43)*s,b=y-r(45,115)*s
      line(x,y-30*s,a,b,deep)
      leaf(a,b,(a-x)*.57,r(-40,18)*s,pick(['#868963','#a2a271','#66705a']))
    }
    c.save();c.translate(x,y);c.scale(s,s)
    path('M-18 -38 C-30 -22 -21 -7 -14 0 H14 Q30 -18 18 -38Z',pick(['#b87e60','#beb498','#8e9b89']))
    rect(-21,-41,42,6,'#c19f79')
    hatch(-16,-31,12,24,2.7)
    line(-21,-25,21,-25,light)
    line(-21,-23,21,-23,ink)
    c.restore()
  }
  const row=[
    [-80,520,76,'#dec38c',green],[440,582,41,'#dbb477',timber],
    [1022,430,110,'#e7c892',deep],[1452,630,63,'#d9b584',green],
    [2082,568,96,'#e0b46c',timber],[2650,521,48,'#ddc497',deep],
    [3171,735,84,'#dfb775',green]
  ]
  row.forEach(([x,w,y,col,f],i)=>{
    const b=y+103,m=x+w/2
    stucco(x,b,w,529-b,col)
    rect(x,b,w,44,shade,null)
    hatch(x,b,w,30,3.3)
    const aw=i%3!==0
    const top=aw?Math.max(b+54,240):b+53
    const dw=w*.34,sw=w*.21
    opening(m-dw/2,top,dw,518-top,f,'door')
    for(const a of [x+w*.055,x+w*.735]){
      opening(a,top+8,sw,428-top,i%2?green:f,aw&&a<m?'cafe':'window')
    }
    if(aw)awning(x+29,top-39,w-58,i%2?'#657367':'#885f51')
    else{
      rect(m-dw*.58,top-19,dw*1.16,10,timber)
      for(const a of [x+14,x+w-29])rect(a,b,15,522-b,f)
    }
    roof(x-4,y,w+8,103)
    jar(x+w*.24,r(521,533),r(.58,.84))
    jar(x+w*.81,531,r(.8,1.12))
    jar(x+w*.87,533,.54)
  })
  for(const [x,y,s] of [[399,117,-1],[1084,186,1],[2015,131,-1],[2718,177,1],[3640,145,-1]]){
    vine(x,y,s)
    jar(x,534,1.12)
  }
}
