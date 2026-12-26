(()=>{
if(window.__shelfSwipe)return
window.__shelfSwipe=true
const rows=/*SHELF_ROWS*/[]
const root='/investment-notes/'
const swipeCue=document.createElement('div')
swipeCue.id='shelf-swipe-cue'
swipeCue.textContent='← 松开看下一篇'
swipeCue.hidden=true
const css=document.createElement('style')
css.id='shelf-swipe-css'
css.textContent=`
html:has(#shelf-arrows){overscroll-behavior-x:contain}
#quartz-body>.center:has(#shelf-arrows){touch-action:pan-y pinch-zoom}
#shelf-arrows{display:flex;align-items:center;justify-content:space-between;margin:2rem 0 1rem;gap:12px}
#shelf-arrows a{padding:10px 0;font-size:17px}
#shelf-swipe-hint{display:none}
@media(any-pointer:coarse){#shelf-swipe-hint{display:block;font-size:15px;color:var(--darkgray);margin:12px 0}}
#shelf-swipe-cue{position:fixed;bottom:calc(30px + env(safe-area-inset-bottom,0px));left:50%;transform:translateX(-50%);z-index:9999;pointer-events:none;white-space:nowrap;border-radius:28px;padding:9px 20px;color:#fffdf5;background:#193e37;box-shadow:0 4px 18px #10272229}
`
let swipe=null
function cancelSwipe(){
 swipe=null
 swipeCue.hidden=true
}
function canSwipe(){
 return !window.getSelection()?.toString() &&
  (window.visualViewport?.scale??1)<=1.05
}
function track(t){
 const dx=swipe.x-t.clientX,dy=Math.abs(swipe.y-t.clientY)
 if(!swipe.locked){
  if(Math.max(Math.abs(dx),dy)<7)return
  if(dx<0||dy>dx||Math.abs(scrollY-swipe.top)>12)return cancelSwipe()
  swipe.locked=true
 }
 swipe.ready=dx>=Math.max(50,Math.min(82,innerWidth*.14)) && dx>1.35*dy
 swipeCue.hidden=!swipe.ready
}
document.addEventListener('touchstart',event=>{
 cancelSwipe()
 if(event.touches.length!==1||!canSwipe())return
 const next=document.querySelector('#shelf-arrows [rel="next"]')
 if(!event.target.closest('#quartz-body > .center')||event.target.closest('.popover,.lightbox,.modal'))return
 if(!next)return
 const t=event.touches[0]
 if(t.clientX<14||t.clientX>innerWidth-14)return
 if(event.target.closest('header,footer,nav,button,input,select,textarea,video,audio,iframe,[contenteditable]'))return
 for(let el=event.target;el&&el!==document.body;el=el.parentElement){
  if(el.scrollWidth>el.clientWidth+2&&/auto|scroll/.test(getComputedStyle(el).overflowX))return
 }
 swipe={id:t.identifier,x:t.clientX,y:t.clientY,top:scrollY,next:next.href}
},{passive:true})
document.addEventListener('touchmove',event=>{
 if(!swipe)return
 const t=event.touches[0]
 if(event.touches.length!==1||t.identifier!==swipe.id||!canSwipe())return cancelSwipe()
 track(t)
 if(swipe?.locked&&event.cancelable)event.preventDefault()
},{passive:false})
document.addEventListener('touchcancel',cancelSwipe,{passive:true})
document.addEventListener('touchend',event=>{
 if(!swipe)return
 const t=event.changedTouches[0]
 if(!t||event.touches.length||t.identifier!==swipe.id||!canSwipe())return cancelSwipe()
 track(t)
 const next=swipe?.ready&&swipe.next
 cancelSwipe()
 if(next){
  if(event.cancelable)event.preventDefault()
  location.assign(next)
 }
},{passive:false})


let activePage=''
function install(){
 const key=location.pathname+location.search
 if(activePage===key&&swipeCue.isConnected&&document.getElementById('shelf-arrows'))return
 activePage=key
 cancelSwipe()
 document.querySelectorAll('#shelf-arrows,#shelf-swipe-hint,#shelf-swipe-cue,#shelf-swipe-css').forEach(el=>el.remove())
 const article=document.querySelector('#quartz-body > .center > article')
 if(!article||!location.pathname.startsWith(root))return
 const slug=decodeURIComponent(location.pathname.slice(root.length)).replace(/\.html$/,'')
 const current=rows.find(row=>decodeURIComponent(row[0])===slug)
 if(!current)return
 const topic=new URLSearchParams(location.search).get('subject')
 const scoped=topic&&current[1]==='杂文'&&current[2]===topic
 const order=rows.filter(row=>row[1]===current[1]&&(!scoped||row[2]===topic))
 const index=order.indexOf(current)
 const nav=document.createElement('nav')
 nav.id='shelf-arrows'
 nav.setAttribute('aria-label','同栏目文章')
 function add(row,rel,text){
  if(!row){nav.append(document.createElement('span'));return}
  const a=document.createElement('a'),url=new URL(root+row[0],location.origin)
  if(scoped)url.searchParams.set('subject',topic)
  a.rel=rel;a.textContent=text;a.href=url.href;a.setAttribute('data-router-ignore','')
  nav.append(a)
 }
 add(order[index-1],'prev','‹ 上一篇')
 add(order[index+1],'next','下一篇 ›')
 article.after(nav)
 if(index+1<order.length){
  const hint=document.createElement('div')
  hint.id='shelf-swipe-hint';hint.textContent='正文向左滑动，松开看下一篇'
  article.before(hint)
 }
 document.head.append(css)
 document.body.append(swipeCue)
}
document.addEventListener('nav',install)
window.addEventListener('pageshow',install)
install()
})()

