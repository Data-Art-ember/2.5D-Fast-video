// The opposite bank of the Hoài. All distances are in world pixels.
module.exports = function river(p) {
  const {ctx:c, r, line, path, oval, poly} = p
  const W=3200, sun=918, ink='#71685b', sepia='#96816a'
  const pick=a=>a[Math.floor(r(0,a.length))]
  const fade=(a,fn)=>{ c.save();c.globalAlpha*=a;fn();c.restore() }
  const wash=(y,h,stops)=>{
    const g=c.createLinearGradient(0,y,0,y+h)
    stops.forEach((s,i)=>g.addColorStop(i/(stops.length-1),s))
    c.fillStyle=g;c.fillRect(0,y,W,h)
  }
  c.save()
  c.beginPath();c.rect(0,0,W,570);c.clip()
  wash(0,376,['#cfddd9','#e9e6d8','#f9ebd2','#ffe9bf'])
  const halo=c.createRadialGradient(sun,147,19,sun,147,322)
  halo.addColorStop(0,'rgba(255,239,185,0.95)')
  halo.addColorStop(1,'rgba(255,247,213,0)')
  c.fillStyle=halo;c.fillRect(0,0,W,375)
  oval(sun,147,38,38,'#fffbe5',null)
  fade(.28,()=>oval(sun+1,147,42,41,null,'#fff8db',2))
  // Each cloud bank has a transparent trailing edge and a pencilled underside.
  for(let k=0;k<24;k++){
    let x=r(-180,W), y=r(42,243), u=r(.45,1.65)
    c.save();c.translate(x,y);c.scale(k%3?u:-u,r(.45,1.2))
    fade(r(.26,.76),()=>{
      const h=12+Math.sin(37*k)*11,t=20+Math.cos(5*k)*16
      path(`M-81 3 Q-68 -1 -35 -2 Q-16 -10 -1 -9 Q11 -${h+3} 39 -${h} Q55 -${t+13} 84 -${t} Q103 -${t} 113 -12 Q134 -19 151 -6 Q165 -9 185 -2 L242 3 Q165 3 117 7 Q49 4 27 9 Z`,'#fffbea',null)
      path('M-62 3 Q-7 1 16 -6 Q41 1 73 -7 Q96 -3 127 -6 L170 4 L52 10 Z','rgba(237,208,178,.42)',null)
      for(let j=0;j<13;j++){
        let a=r(-60,187),b=r(1,14)
        line(a,b,a+r(12,86),b+r(-2,1),pick(['#fff9e8','#d4c4ae']),r(.3,1.4))
      }
    })
    c.restore()
  }
  // Broken ridgelines and parallel strokes follow the direction of the slopes.
  function ridge(base,height,period,fill,shade){
    const points=[], phase=r(0,7)
    let d=0
    for(let x=-10;x<W+16;x+=5){
      d=d*.84+r(-2.1,2.1)
      let t=x/period+phase
      const y=base-height*(Math.sin(t)+.31*Math.cos(t*2.7)+.16*Math.sin(t*7)+.11*Math.cos(t*9.3))+d
      points.push([x,y])
    }
    poly([...points,[W+15,362],[-10,362]],fill,null)
    fade(.42,()=>{
      for(let j=1;j<points.length;j++){
        let [x,y]=points[j]
        line(...points[j-1],x,y,shade,r(.3,1.1))
        if(j%4===0 && y<points[j-1][1]){
          let dy=r(7,26)
          poly([[x,y],[x-10,y+dy],[x-28,y+dy+9]],'rgba(255,245,215,.3)',null)
        }
        for(let n=0;n<2;n++){
          let h=r(2,26)
          line(x+n*2,y+r(1,4),x-h*.93+n*2,y+h,shade,.42)
        }
      }
    })
  }
  ridge(233,42,133,'#d8d9cf','#aaafa9')
  ridge(262,34,88,'#c4d0cb','#929f9d')
  ridge(292,29,66,'#a9beb9','#869994')
  wash(205,134,['rgba(255,246,220,0)','rgba(255,241,211,.58)'])
  const foliage=['#a3ac83','#91a18a','#babe8c','#829886','#7a9080']
  function tree(x,y,w){
    const top=y-w*1.9
    line(x,y,x+2,top,ink,1.9)
    for(let i=0;i<8;i++){
      let a=x+r(-w*.85,w*.85), b=top+r(-.25,.6)*w
      line(x,y-w*.46,a,b,ink,.63)
      const radius=w*r(.27,.68),color=pick(foliage)
      const crown=[]
      for(let j=0;j<23;j++){
        const t=j*2*Math.PI/23,l=radius*r(.79,1.17)
        crown.push([a+Math.sin(t)*l,b+Math.cos(t)*l*.8])
      }
      fade(.84,()=>poly(crown,color,'#879078',.4))
      for(let j=0;j<18;j++){
        const xx=a+r(-radius,radius),yy=b+r(-.7,.7)*radius
        line(xx,yy,xx+r(1,3),yy-r(1,4),yy>b?'#74826e':'#ced097',.72)
      }
    }
  }
  for(let x=0;x<W;x+=r(15,42))tree(x,r(307,344),r(14,40))
  for(let i=0;i<14;i++){
    let x=r(0,W),y=r(240,278)
    path('M'+x+' 334 q13 -49 5 '+(y-334),null,sepia,2.1)
    for(let j=0;j<10;j++){
      let dx=r(13,44)*(j%2?1:-1),h=r(-34,10)
      for(let k=0;k<14;k++){
        let t=k/14
        const a=x+5+dx*t,b=y+2*t*(1-t)*h+t*t*(h+18)
        line(a,b,a+dx*.12,b+r(3,12)*(1-t*.6),'#7a927c',.94)
      }
    }
  }
  const walls=['#e9c576','#ecc475','#f1d8a2','#e5b260','#edce87','#f1dcb5','#cdd3bc']
  const roofs=['#ab836d','#b88c71','#997d6c','#a5806c','#9c8072']
  const reflections=[]
  function roof(x,y,w,h){
    const color=pick(roofs)
    poly([[x-4,y],[x+6,y-h],[x+w-6,y-h+1],[x+w+5,y+1]],color,ink,.88)
    for(let i=1;i<h;i+=3)line(x+5-i/h*8,y-h+i,x+w-4+i/h*8,y-h+i+1,'#806956',.57)
    for(let i=0;i<w-12;i+=r(2,4)){
      let a=x+i+6,b=x-3+i*(w+6)/(w-12)
      line(a,y-h+1,b,y,pick(['#d7b295','#85695b','#d3a884']),.62)
    }
    path('M'+(x+1)+' '+(y-h-4)+' q1 5 7 4 l'+(w-16)+' 1 q7 1 8 -4',null,ink,1.65)
    line(x-4,y+1,x+w+5,y+2,ink,1.8)
    for(let j=0;j<w;j+=5)line(x+j,y+2,x+j+1,y+5,ink,1.2)
  }
  function facade(x,w){
    let tall=r(0,1)>.37,y=tall?r(283,302):r(314,329),color=pick(walls)
    let n=Math.max(3,Math.round(w/21)),bay=w/n
    reflections.push([x,w,color])
    poly([[x,y],[x+w,y],[x+w,361],[x,360]],color,sepia,.7)
    poly([[x,y],[x+w,y],[x+w,359],[x+w-6,359],[x+w-9,y+8],[x,y+11]],'rgba(123,87,52,.26)',null)
    for(let j=0;j<34;j++){
      let a=x+r(1,w),b=r(y+2,360)
      line(a,b,a-2,b+r(1,5),pick(['#f8dca0','#cca567']),.48)
    }
    roof(x,y,w,r(12,26))
    const eave=tall?y+28:y
    for(let i=0;i<n;i++){
      const a=x+(i+.5)*bay, shade=pick(['#6d7668','#666d62','#756354','#787a68'])
      if(tall){
        let b=y+8
        poly([[a-6,b],[a+6,b],[a+6,b+16],[a-6,b+16]],shade,ink,.65)
        for(let j=2;j<16;j+=2)line(a-5,b+j,a+5,b+j,'#ab9d80',.56)
        line(a,b,a,b+16,'#514e45',1.25)
        line(a-8,b+16,a+8,b+16,'#f9e4b2',1.5)
      }
      const b=eave+9,k=bay*.34
      poly([[a-k,b],[a+k,b],[a+k,358],[a-k,358]],shade,ink,.68)
      for(let j=-k;j<k;j+=3)line(a+j,b,a+j,359,'#92816a',.67)
      line(a-k,b+5,a+k,b+5,'#d0af82',1)
      line(a,b,a,359,ink,1.4)
      line(a-k-2,b-2,a-k-2,359,'#fbe3ad',1.45)
    }
    if(tall){
      roof(x,eave+5,w,7)
      if(r(0,1)>.48){
        line(x,y+18,x+w,y+18,ink,1.18)
        for(let j=2;j<w;j+=3)line(x+j,y+18,x+j,y+26,ink,.8)
      }
    }
    line(x,360,x+w,360,sepia,2)
  }
  for(let x=-35;x<W;){
    let w=r(49,104)
    facade(x,w);x+=w+r(0,6)
    if(r(0,1)>.72){tree(x+6,361,r(22,42));x+=22}
  }
  for(let x=10;x<W;x+=r(87,230))tree(x,361,r(13,32))
  wash(360,15,['#ecd9b9','#b9ae98','#959b8a'])
  for(let i=0;i<3;i++)for(let x=-4;x<W;){
    let w=r(11,30),y=363+i*4
    line(x,y,x+w,y+r(-1,1),sepia,.61)
    line(x,y,x+1,y+4,sepia,.65);x+=w
  }
  // Discontinuous marks preserve glimpses of plaster and deep shopfronts.
  wash(375,195,['#a0b5a7','#c2d1c5','#d8dcd0','#e7e2cf'])
  for(const [x,w,color] of reflections){
    fade(.37,()=>{
      for(let j=0;j<105;j++){
        let d=r(0,1)**2,y=375+d*85,a=x+r(-6,w)+r(-16,16)*d
        line(a,y,a+r(2,20),y+r(-.5,.5),pick([color,color,'#efcf90','#7a8b77','#f5dfb2']),r(.4,2.5))
      }
    })
  }
  for(let i=0;i<2300;i++){
    let x=r(-40,W),y=r(378,569),length=r(4,64)
    fade(r(.16,.61),()=>line(x,y,x+length,y+r(-1,1),pick(['#faf3d9','#fff4d9','#7d9e98','#91a8a0']),r(.35,1.5)))
  }
  for(let i=0;i<370;i++){
    let y=r(378,569),x=sun+(r(-1,1)+r(-1,1))*(y-232)*.35
    line(x,y,x+r(2,27),y+r(-.7,.7),'rgba(255,246,201,.74)',r(.4,2))
  }
  // Warm reflected light softens the far shore.
  wash(185,280,['rgba(255,238,202,0)','rgba(255,243,214,.20)','rgba(255,244,216,0)'])
  c.restore()
}
