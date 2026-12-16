/* Offline interaction test. No browser, rasterizer, server or account. */
const assert=require('node:assert')
const vm=require('node:vm')
const fs=require('node:fs')
const file=n=>fs.readFileSync(__dirname+'/'+n,'utf8').replace(/^\uFEFF/,'')
class TokenList extends Set{
  add(...tokens){tokens.forEach(t=>super.add(t))}
  remove(...tokens){tokens.forEach(t=>this.delete(t))}
  toggle(t,b){if (b)this.add(t); else this.delete(t)}
  contains(t){return this.has(t)}
}
const draw=[]
const calls=[]
let scheduler=null
const context=new Proxy({},{
  get(_t,op){
    return function(...args){
      if(op==='drawImage')draw.push([...args.slice(1)])
      for(const v of args)if(typeof v==='number')assert.ok(Number.isFinite(v))
    }
  }
})
class Node {
  constructor(tag){
    this.tag=tag;this.textContent='';this.nodes=[];this.handlers={};this.classList=new TokenList()
  }
  get childElementCount(){return this.nodes.filter(n=>n instanceof Node).length}
  replaceChildren(){this.nodes=[]}
  appendChild(t){this.nodes.push(t);return t}
  append(t){this.nodes.push(t)}
  addEventListener(k,fn){this.handlers[k]=fn}
  animate(poses,opts){
    calls.push([this.textContent,poses,opts])
    if (scheduler) return scheduler.animate(this,poses,opts)
    return {finished:Promise.resolve()}
  }
  getBoundingClientRect(){return {left:842,width:214,height:118,top:483}}
  getContext(){return context}
}
const markup=file('index.html')
const h1=new Node('h1'),canvas=new Node('canvas')
h1.textContent=markup.match(/<h1>(.*)<\/h1>/)[1]
let callback,sequence=0
const env=vm.createContext({
  window:{devicePixelRatio:1.55,innerWidth:1920,innerHeight:1080},
  document:{querySelector:t=>t==='h1'?h1:canvas,createElement:t=>new Node(t)},
  Image:class Image{constructor(){this.complete=true;this.naturalWidth=1920}},
  performance:{now(){return 0}},
  requestAnimationFrame(fn){callback=fn; return ++sequence},
  cancelAnimationFrame(){callback=null},
  getComputedStyle(){return {fontSize:'98.67px'}}
})
for(const src of ['jump.js','surface.js'])vm.runInContext(file(src),env)
vm.runInContext(markup.match(/<script>([\s\S]+?)<\/script>/)[1],env)
async function test(){
  const nodes=h1.nodes.filter(t=>t instanceof Node)
  assert.equal(nodes.length,7)
  const jump=nodes[3]
  await nodes[1].handlers.pointerenter()
  assert.equal(calls.length,2)
  assert.equal(callback,undefined)
  await Promise.all([jump.handlers.pointerenter(),jump.handlers.pointerdown()])
  assert.equal(calls.length,4)
  assert.equal(calls[2][1][1].transform,'translateY(-184px)')
  assert.equal(calls[3][1][0].transform,'translateY(-184px)')
  assert.equal(calls[3][1][1].transform,'translateY(0px)')
  assert.equal(h1.classList.contains('focus'),true)
  for(const t of [85,375,708])callback(t)
  assert.equal(h1.classList.contains('ink'),true)
  callback(1550)
  assert.equal(h1.classList.size,0)
  assert.equal(draw.length,24*15*2*4)
  assert.ok(draw.every(d=>d[2]>0 && d[3]>0))
  console.log('The real inline script handled a normal entry, a selected-word entry and one simultaneous down event.')
  console.log(calls.length,'movement calls,',draw.length,'finite surface elements checked. No rasterization.')
}
// Replay measured pointer entries through the actual inline handlers. The
// asynchronous promises share a virtual 60 Hz clock, so a second word may
// begin its rise while its predecessor is still on the way down.
class Scheduler {
  constructor(){this.queue=[];this.time=0;this.motion=[];this.landings=[]}
  at(f,run){this.queue.push({f,run})}
  animate(word,poses,opts){
    const from=parseInt(poses[0].transform.match(/-?\d+/)[0],10)
    const to=parseInt(poses[1].transform.match(/-?\d+/)[0],10)
    const frames=Math.round(opts.duration*.06)
    const start=this.time
    this.motion.push({word:word.textContent,start,frames,from,to,easing:opts.easing})
    const finished=new Promise(resolve=>this.at(start+frames,resolve))
    return {finished}
  }
  async play(){
    while(this.queue.length){
      this.queue.sort((a,b)=>a.f-b.f)
      const task=this.queue.shift()
      assert(task.f>=this.time)
      this.time=task.f
      task.run()
      // Let the finished animation resolve the await chain before advancing.
      await new Promise(resolve=>setImmediate(resolve))
    }
  }
}
function rehearsal(source,clock){
  const line=new Node('h1')
  line.textContent=markup.match(/<h1>(.*)<\/h1>/)[1]
  const local=vm.createContext({
    window:{},
    document:{
      querySelector:t=>t==='h1'?line:canvas,
      createElement:t=>new Node(t)
    },
    Image:class Image{},
    paintField:{bind:()=>word=>clock.landings.push({word:word.textContent,frame:clock.time})}
  })
  vm.runInContext(source,local)
  vm.runInContext(markup.match(/<script>([\s\S]+?)<\/script>/)[1],local)
  return line.nodes.filter(t=>t instanceof Node)
}
async function replay(){
  const path=JSON.parse(file('proofs/clearance.json'))
  const recorded=JSON.parse(file('assets/choreography.json'))
  const complete=file('jump.js')
  const noPaint=complete.split(/\r?\n/).filter(s=>!s.includes("if (word.id === 'jump')")).join('\n')
  const low=noPaint.replaceAll('-184','-88')
  const demos=[
    ['first',low,path.first_pass.entries],
    ['taller',noPaint,path.high_pass.entries],
    ['last',complete,[[3,'jump',1999,0]]]
  ]
  const proofs={}
  for(const [key,program,enter] of demos){
    const clock=scheduler=new Scheduler()
    const elements=rehearsal(program,clock)
    const work=[]
    const expected=[]
    for(const [target,word,f,delta] of enter){
      assert(Math.abs(delta)<.012)
      const t=Math.round(f)
      clock.at(t,()=>{work.push(elements[target].handlers.pointerenter())})
      for(const row of recorded[key].records){
        expected.push({word,...row,start:row.start+t})
      }
    }
    await clock.play()
    await Promise.all(work)
    scheduler=null
    assert.deepStrictEqual(clock.motion,expected.sort((a,b)=>a.start-b.start))
    const events=key==='last'?[{word:'jump',frame:2034}]:[]
    assert.deepStrictEqual(clock.landings,events)
    proofs[key]={motion:clock.motion,landings:clock.landings}
    console.log(key,clock.motion.length,'scheduled calls and',clock.landings.length,'on-landing effects')
  }
  assert.equal(proofs.first.motion.length,14)
  assert.equal(proofs.taller.motion.length,2)
  assert.equal(proofs.last.motion.length,2)
  fs.writeFileSync(__dirname+'/proofs/replay.json',JSON.stringify(proofs,null,2))
}
test().then(async()=>{
  if(process.argv.includes('--replay'))await replay()
}).catch(e=>{console.error(e);process.exitCode=1})
