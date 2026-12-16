/* Offline tests for the emitted artifact controller. No browser, accounts or network. */
'use strict'
const fs=require('node:fs')
const vm=require('node:vm')
const path=require('node:path')
const assert=require('node:assert/strict')
const file=fs.readFileSync(path.join(__dirname,'How-High.html'),'utf8')
const source=file.match(/<script>\s*([\s\S]*?)<\/script>/)[1]
const archive=file.match(/<script type="application\/json" id="archive">([\s\S]*?)<\/script>/)[1]
const csv=Buffer.from(file.match(/data:text\/csv;base64,([A-Za-z0-9+\/=]+)/)[1],'base64').toString('utf8')
assert.equal(csv.trim().split('\n').length,37)
const sourceRows=JSON.parse(archive).episodes
assert.equal(sourceRows.length,36)
for(const [i,row] of sourceRows.entries()){
  const cols=csv.trim().split('\n')[i+1].split(',')
  assert.equal(row.episode,Number(cols[0]))
  assert.equal(row.height,Number(cols[3]))
  assert.match(row.dates,/2025$/)
}
const commands=[]
function coords(...a) {
  for(const n of a) if (typeof n==='number') assert(Number.isFinite(n),'Non-finite canvas coordinate')
}
class Path2D {
  moveTo(...p){coords(...p)}
  lineTo(...p){coords(...p)}
  closePath(){}
}
const canvas={
  fillText(text,x,y){coords(x,y);commands.push({text,x,y})},
  clearRect(){commands.length=0},setTransform:coords,beginPath(){},closePath(){},
  arc:coords,lineTo:coords,moveTo:coords,rect:coords,clip(){},translate:coords,
  scale:coords,save(){},restore(){},fill(){},stroke(){},setLineDash(){}
}
function element(id){
  const events={}
  const attrs={}
  return {id,events,attrs,children:[],style:{setProperty(){}},checked:true,
          classList:{toggle(){},remove(){}},clientWidth:1070,clientHeight:505,
          getContext(){return canvas},setAttribute(k,v){attrs[k]=v},
          appendChild(el){this.children.push(el)},focus(){this.focused=true},
          getBoundingClientRect(){return {left:0,width:900}},
          setPointerCapture(){},addEventListener(key,fn){events[key]=fn}}
}
const ids={}
for(const m of file.matchAll(/\sid="([^"]+)"/g))ids[m[1]]=element(m[1])
ids.archive.textContent=archive
const media={matches:true,addEventListener(){}}
const doc={documentElement:element('html'),getElementById(k){assert(ids[k], k);return ids[k]},
  createElement:element,addEventListener(){}}
const wnd=element('window')
wnd.matchMedia=()=>media
wnd.devicePixelRatio=2
const ctx={Path2D,document:doc,window:wnd,performance:{now:()=>1},
  requestAnimationFrame(fn){fn(120);return 1},cancelAnimationFrame(){}}
vm.runInNewContext(source,ctx,{filename:'How-High.html'})
const entries=ids.profile.children
assert.equal(entries.length,36)
function selected(i){
 assert.equal(ids.number.textContent,'Episode '+(i+4))
 assert.equal(entries.filter(el=>el.attrs['aria-pressed']==='true').length,1)
 assert.equal(entries[i].attrs['aria-pressed'],'true')
 assert.equal(entries.filter(el=>el.tabIndex===0).length,1)
 const d=sourceRows[i]
 for(const cmd of commands) {
   assert(cmd.x>=0 && cmd.x<=ids.figure.clientWidth,'label outside view')
   assert(cmd.y>=0 && cmd.y<=ids.figure.clientHeight,'label outside view')
 }
 assert(commands.some(x=>x.text===d.height+' m'))
 if(ids.compare.checked) {
   assert(commands.some(x=>x.text==='330 m'))
   assert.equal(ids.heading.textContent,'About '+Math.abs(d.height-330)+' m '+(d.height>330?'higher':'lower'))
 } else {
   assert(!commands.some(x=>x.text==='330 m'))
   assert.equal(ids.heading.textContent,'About '+d.height+' m above the vent')
 }
}
selected(31)
for(const [w,h] of [[288,280],[374,366],[521,365],[755,441],[1140,506]]) {
 ids.figure.clientWidth=w;ids.figure.clientHeight=h
 for(const on of [true,false]) {
   ids.compare.checked=on
   ids.compare.events.change()
   for(let i=0;i<36;i++){entries[i].events.click();selected(i)}
 }
}
function key(key){ids.profile.events.keydown({key,preventDefault(){}})}
key('Home');selected(0);assert(ids.prior.disabled)
key('ArrowRight');selected(1)
ids.next.events.click();selected(2)
ids.prior.events.click();selected(1)
key('End');selected(35);assert(ids.next.disabled)
key('PageDown');selected(30)
ids.profile.events.pointerdown({button:0,clientX:240,pointerId:100})
ids.profile.events.pointermove({clientX:782,pointerId:100});selected(31)
wnd.events.pointerup()
ids.profile.events.pointermove({clientX:51,pointerId:100});selected(31)
console.log('Controller checks passed. All 36 records, both states and five viewports. Keys, buttons and drag agree.')


