const {brush,at}=require('./brush.cjs')
const {clamp,cue,breeze}=require('./clock.cjs')
const {hood}=require('../src/hoodie.cjs')
const portrait=require('../src/portrait.cjs')
const {sin,cos,exp}=Math
const ink='#382518',gold='#dca659',lit='#ffe3a4',shade='#8b4923'
function jacket(ctx,q){
 const {wind,t,rhythm,lean}=q
 const sail=breeze(t,q.x/1344,.17)
 const flutter=sin(9.3*t+.93*sin(t*3.1))*(.53+sail)
 const back=3.4*sin(rhythm-1.2)+3.5*sin(t*5.6)+16*sail+2.8*flutter
 const hem=1.7*cos(rhythm-.63)-6.8*sail+2.55*flutter
 const p=brush(ctx,5852,(x,y)=>{
   const u=clamp((y-356)/71),k=clamp((686-x)/72),z=clamp((y-423)/20)
   const ripples=sin(8.5*t+.077*x-.035*y)*(1.2+2.7*sail)
   return [x-back*u*k+u*sin(t*7.2-y*.079)*2.6+z*k*ripples,
     y+u*(.15+k)*hem-z*k*(ripples+2*sin(rhythm-x*.06))]
 })
 const {shape,wash,clip,patch,ink:s,hatch,line,r}=p
 const shirt='M654 300 C640 313 629 319 627 339 L633 361 Q637 379 628 389 Q619 403 614 414 Q611 422 617 436 Q612 448 619 451 Q638 459 654 456 C673 454 686 449 701.6 458.4 L703.5 445 C721 433 711 425 712.5 408 Q714 391 720 379 Q730 350 718 318 L710 304Z'
 shape(shirt,gold,1.89,.98,ink)
 clip(shirt,()=>{
   for(let i=0;i<98;i++)patch(r(618,720),r(320,456),r(2,12),r(1,7),r(.029,.094),r()>.5?'#a75c27':'#ffefce',r(-1.3,.2))
   wash('M622 322 Q670 292 717 324 L722 368 Q707 341 683 359 L668 363 L686 325 Q645 332 628 349Z',lit,.57,1.5)
   patch(681,374,31,41,.32,lit,.3)
   wash('M623 327 Q644 308 671 311 Q692 323 710 327 L717 313 L674 288 L634 303Z',shade,.45,1.3)
   wash('M632 340 Q663 348 673 350 L655 359 L672 392 L655 379 L657 398 L644 384 Q633 409 645 428 Q655 441 671 435 L699 443 L663 450 L625 444 L601 414Z','#a5622e',.62,1.7)
   wash('M638 349 Q647 358 656 350 L648 361 L656 389 L644 374 Q646 385 608 431 L621 390Z','#834825',.46,1.3)
   wash('M666 425 Q682 417 686 398 C681 430 691 424 705 435 Q684 430 667 441Z','#995228',.54,1.3)
   wash('M702 384 L722 346 Q714 381 712 406 L704 433 L690 408 L706 413 L709 378Z','#a15c27',.42,1.42)
   wash('M642 390 L640 418 Q650 439 657 438 Q646 427 660 399 Q648 422 675 430 L698 435 L713 420 L702 446 L658 439 Q619 439 621 418Z',lit,.55,1.78)
   patch(658,407,13,18,.34,lit)
   wash('M613 416 Q642 408 658 398 Q633 418 616 422 Q625 420 645 420 Q627 425 616 429Z',shade,.12+.23*sail,1.35)
   s('M617 421 Q634 417 648 409 M616 429 Q628 426 635 427',.95,.14+.5*sail,'#73401d')
   for(const [x,y,a,b,ang] of [[640,389,14,31,-.94],[627,424,14,19,-.81],[656,361,13,9,-.49],[633,444,14,7,-1.26],[705,439,11,9,.23],[709,385,6,22,-.75],[682,418,8,15,-.84],[696,323,13,8,-.98]])hatch(x,y,a,b,ang,2.3,.38,.94,'#743712')
   for(let i=0;i<29;i++)line(618+i*3,435+5*sin(i*.115),616+3*i,453+r(-2,2),r(.68,1.48),r(.15,.6),'#683516',.23)
 })
 s('M618 434 Q643 446 678 440 Q690 437 701 445 M669 441 Q683 437 695 444 M632 382 L632 399 M680 400 Q675 416 665 421 L667 439 M687 398 Q703 403 710 403 M718 327 Q722 351 723 356',1.16,.83,ink)
 s('M634 362 Q649 363 669 357 M647 362 Q650 376 661 394 M648 362 Q660 365 668 370 M664 351 L674 334 M685 388 L711 361 M686 400 Q680 420 670 426 M662 425 L663 433',1.04,.61,ink)
 s('M694 388 Q710 374 715 367 M669 429 L670 438',1.17,.8,'#fff1d5')
 const hoodBrush=brush(ctx,921,(x,y)=>{
    const l=clamp((697-x)/57)
    return [x-l*(3*wind+sin(rhythm)),y+l*(2.7*sin(rhythm-.9)-4*wind)]
 })
 const cord=brush(ctx,814,(x,y)=>{
    const h=clamp((y-318)/32),d=x<708?1:0
    return [x+h*(-3-13*sail+6.7*sin(rhythm-1.6*h+d)),y+h*(cos(rhythm-h)*4.3-7*sail)]
 })
 p.fill('M642 304 Q654 301 675 292 L706 311 L707 322 Q660 308 642 316Z','#ca8b3b')
 hood(hoodBrush,cord)
}
function head(ctx,q){
 const {t,wind,rhythm}=q
 const hair=brush(ctx,2813,(x,y)=>{
   const u=clamp((701-x)/80),lock=clamp((y-224)/68)
   const v=u**1.36,k=sin(rhythm-2*u-1.35*lock)
   const gust=breeze(t,q.x/1344,.12+lock*.07)
   const dx=v*(-2.7-10*gust+3.7*k-1.7*cos(t*9.2+y*.094))
   const dy=v*(8.6*k-11*gust+2.61*sin(y*.124+t*6.71)+2.8*sin(t*12-.1*x))
   const fringe=clamp((x-723)/34)*clamp((y-211)/32)
   return [x+dx+fringe*(1.29*k-1.84*wind),y+dy+fringe*2*sin(rhythm-.77)]
 })
 let blink=0
 for(const b of [1.875,4.98,8.66])blink+=exp(-(((t-b)/.053)**2))
 const lifted=cue(t,4.3,5.32)*(1-cue(t,6.3,7.66))
 if(q.blink!==undefined)blink=q.blink
 const angle=q.nod??.013*sin(rhythm-1.58)-.09*lifted+.027*sin(2.12*t+.34)-.53*q.lean
 const p=brush(ctx,3277)
 p.pose(0,1.64*cos(rhythm-.2),0,()=>at(p,[698,291],angle,()=>portrait(p,hair,blink)))
}
module.exports={jacket,head}
