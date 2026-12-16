/* Build two programs from one short, real edit. Execute each against a timing recorder. */
const fs = require('node:fs')
const assert = require('node:assert')
const vm = require('node:vm')
const root = __dirname + '/'
const after = fs.readFileSync(root+'jump.js', 'utf8').replace(/^\uFEFF/, '')
const trigger = "  if (word.id === 'jump') splash(word)"
const withoutPaint = after.split(/\r?\n/).filter(s => s.trimEnd()!==trigger).join('\n')
const lower = withoutPaint.replaceAll('-184','-88')
function load(src) {
  const mod={exports:{}}
  vm.runInNewContext(src, { module:mod })
  return mod.exports
}
async function run(program,id) {
  let records = [], touches = []
  let t = 0
  await program.jump({
    id,
    animate: (keys,options) => {
      const [a,b]=keys.map(k=>+k.transform.match(/-?\d+/)[0])
      const n = Math.round(options.duration*.06)
      records.push({start:t,frames:n,from:a,to:b,easing:options.easing})
      t+=n
      return {finished:Promise.resolve()}
    },
    onLanding:()=>touches.push(t)
  })
  assert.strictEqual(records[0].to,records[1].from)
  assert.strictEqual(records[0].from,0)
  assert.strictEqual(records[1].to,0)
  return {records,touches,frames:t}
}
async function main() {
  const first=await run(load(lower),'jump')
  const taller=await run(load(withoutPaint),'jump')
  const last=await run(load(after),'jump')
  const other=await run(load(after),'cursor')
  assert.strictEqual(first.frames,24)
  assert.strictEqual(taller.frames,35)
  assert.strictEqual(last.frames,35)
  assert.strictEqual(last.touches.length,1)
  assert.strictEqual(last.touches[0],last.frames)
  assert.strictEqual(first.touches.length+taller.touches.length+other.touches.length,0)
  const code=[lower,withoutPaint,after].map(s=>s.split(/\r?\n/).slice(3,9))
  const liquid=require('./surface.js')
  const sampled=[]
  for(const age of [.18,1,3.8,13,22,44.5,78]){
    for(const [u,v] of [[.08,.12],[.2,.73],[.5,.5],[.61,.38],[.81,.28],[.93,.84]]){
      const xy=liquid.place(u,v,age)
      assert.ok(xy.every(Number.isFinite))
      sampled.push([u,v,age,...xy])
    }
  }
  fs.writeFileSync(root+'assets/surface-tests.json',JSON.stringify(sampled))
  const result={first,taller,last,other,code}
  fs.writeFileSync(root+'assets/choreography.json',JSON.stringify(result,null,2))
  console.log(first,taller,last)
}
main().catch(e=>{ console.error(e); process.exitCode=1 })
