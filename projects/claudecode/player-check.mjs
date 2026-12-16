// A private deterministic event and Web Audio API harness for the real player.
// The canvas records numeric arguments only. No pixels or video are produced.
import { readFile, writeFile } from "node:fs/promises"
import assert from "node:assert/strict"

const meta = JSON.parse(await readFile("./record.json", "utf8"))
const plan = JSON.parse(await readFile("../test/player-events.json", "utf8"))
const clip = await readFile("./sample.wav")
const close = (x, y, error = .00001) => assert.ok(Math.abs(x - y) < error, String(x) + " versus " + String(y))

class PCM {
  constructor(count, length, rate) {
    this.numberOfChannels = count
    this.sampleRate = rate
    this.length = length
    this.duration = length / rate
    this.channels = Array.from({ length: count }, () => new Float32Array(length))
  }
  getChannelData(i) { return this.channels[i] }
  copyToChannel(a, i) { this.channels[i].set(a) }
}

function pcm(array) {
  const b = Buffer.from(array)
  assert.equal(b.toString("ascii", 0, 4), "RIFF")
  assert.equal(b.toString("ascii", 8, 12), "WAVE")
  let channels, rate, bits
  for (let i = 12; i + 8 < b.length; ) {
    const tag = b.toString("ascii", i, i+4), count = b.readUInt32LE(i+4)
    if (tag === "fmt ") {
      assert.equal(b.readUInt16LE(i+8), 1)
      channels = b.readUInt16LE(i+10)
      rate = b.readUInt32LE(i+12)
      bits = b.readUInt16LE(i+22)
    } else if (tag === "data") {
      assert.equal(bits, 24)
      assert.equal(channels, 2)
      assert.equal(rate, meta.rate)
      const n = count / channels / 3
      assert.equal(n, meta.frames)
      const out = new PCM(channels, n, rate)
      for (let t = 0; t < n; t++)
        for (let c = 0; c < channels; c++)
          out.channels[c][t] = b.readIntLE(i + 8 + (t*channels + c)*3, 3) / 8388608
      return out
    }
    i += 8 + count + (count % 2)
  }
  throw Error("No sound in the private study")
}

let transport, original, reverse
const sources = []
class Audio {
  constructor() {
    transport = this
    this.currentTime = 0
    this.destination = {}
  }
  resume() { return Promise.resolve() }
  async decodeAudioData(data) { original = pcm(data); return original }
  createBuffer(...args) { reverse = new PCM(...args); return reverse }
  createBufferSource() {
    return {
      playbackRate: { value: 1 },
      connect(node) { return node },
      start(at, position, length) {
        assert(position >= 0 && position <= this.buffer.duration)
        assert(this.buffer === reverse || this.buffer === original)
        this.starts = { at, position, length, reversed: this.buffer === reverse, rate: this.playbackRate.value }
        sources.push(this.starts)
      },
      stop(at) { this.starts.stop = at }
    }
  }
  createGain() {
    return {
      connect(node) { return node },
      gain: { setValueAtTime() {}, linearRampToValueAtTime() {}, cancelScheduledValues() {}, setTargetAtTime() {} }
    }
  }
}

class Widget extends EventTarget {
  constructor() {
    super()
    this.style = {}
    this.attributes = {}
    this.classes = new Set()
    this.classList = { toggle: (k, state) => state ? this.classes.add(k) : this.classes.delete(k) }
  }
  setAttribute(k,v) { this.attributes[k] = v }
  getAttribute(k) { return this.attributes[k] }
  event(type,args) {
    const event = Object.assign(new Event(type, { cancelable: true }), args)
    this.dispatchEvent(event)
    return event
  }
}
class NumericCanvas {
  clearRect() { this.rects = []; this.signed = []; this.pin = [] }
  setTransform(a,b,c,d,e,f) { close(a,1); close(d,1) }
  fillRect(...p) { this.rects.push(p) }
  roundRect(...p) { this.signed.push(p) }
  beginPath() {}
  closePath() {}
  moveTo(x,y) { this.pin = [[x,y]] }
  lineTo(x,y) { this.pin.push([x,y]) }
  fill() {}
}
const ids = ["song", "artist", "duration", "toggle", "back", "repeat", "wave", "time", "hover"]
const nodes = Object.fromEntries(ids.map(k => [k, new Widget()]))
const ctx = new NumericCanvas()
const wave = nodes.wave
wave.clientWidth = 1600
wave.clientHeight = 496
wave.getContext = kind => { assert.equal(kind, "2d"); return ctx }
wave.getBoundingClientRect = () => ({ left:160, width:1600 })
wave.setPointerCapture = id => { wave.captured = id }
let present = null
Object.assign(globalThis, {
  fetch: async name => {
    if (name === "./sample.wav") return { arrayBuffer: async () => clip.buffer.slice(clip.byteOffset, clip.byteOffset + clip.byteLength) }
    if (name === "./record.json") return { json: async () => meta }
    throw Error("Unexpected request")
  },
  document: { getElementById: k => nodes[k] },
  ResizeObserver: class { observe() {} },
  AudioContext: Audio,
  requestAnimationFrame: action => { present = action },
  devicePixelRatio: 1
})

await import("./wave/player.js")
assert.equal(original.length, reverse.length)
for (let c=0; c<2; c++) {
  for (let t=0; t<original.length; t++)
    assert.equal(reverse.channels[c][t], original.channels[c][original.length-1-t])
}
assert.equal(nodes.song.textContent, meta.title)
assert.equal(nodes.artist.textContent, meta.artist)
assert.equal(nodes.duration.textContent, "00:09.67")
const pointer = (kind,x,id=1) => wave.event(kind,{ clientX:x, isPrimary:id===1, pointerId:id, button:0 })
const notes=[]
function verify(row) {
  present()
  const pin = ctx.rects.at(-1)[0]+2
  const seconds = pin * original.duration / 1600
  const percent = +wave.getAttribute("aria-valuenow") * original.duration / 100
  close(seconds,row.seconds,1/original.sampleRate)
  close(percent,seconds,.5001*original.duration/10000)
  close(pin, row.seconds / original.duration * 1600, .003)
  close(ctx.pin[0][0],pin-12)
  close(ctx.pin[3][0],pin)
  assert.equal(ctx.signed.length,meta.peaks.length)
  const dragging = ["grip","drag"].includes(row.gesture)
  assert.equal(wave.classes.has("dragging"),dragging)
  for (let i=0; i<meta.peaks.length; i++) {
    const px=(i+.5)*1600/meta.peaks.length
    const response=dragging ? 1+.08*2**(-(((px-pin)/91)**2)) : 1
    const [above,below]=meta.peaks[i]
    const [x,y,w,h,r]=ctx.signed[i]
    close(px,x+w/2)
    close(w,3.6)
    close(w/2,r)
    const [ex,ey,ew,eh]=ctx.rects[161+i]
    const e=.54*meta.tone[i][0]*h/(above+below)
    close(ex,x)
    close(ew,w)
    close(ey,Math.max(y,264-e))
    close(ey+eh,Math.min(y+h,264+e))
    close(y,264-above*201*response)
    close(h,201*(above+below)*response)
  }
  const hover = !nodes.hover.hidden
  if (row.label) assert.equal(nodes.time.textContent,row.label)
  if (row.gesture==="release") assert.equal(hover,true)
  if (hover) assert.equal(nodes.hover.textContent,row.hover)
  notes.push({ frame:row.frame, gesture:row.gesture, position:pin, seconds, expected:row.seconds, percent,
               time:nodes.time.textContent, hover:hover?nodes.hover.textContent:null, control:nodes.toggle.title })
}
for (const row of plan) {
  transport.currentTime=row.at
  if (row.gesture==="launch") nodes.toggle.onclick()
  if (row.gesture==="hover" || row.gesture==="drag") pointer("pointermove",row.x)
  if (row.gesture==="grip") {
    pointer("pointerdown",row.x)
    assert.equal(wave.captured,1)
  }
  if (row.gesture==="release") {
    pointer("pointerup",row.x)
    // Release clears the preview. Continuing movement immediately restores
    // the same location before the next paint in the shot.
    present()
    assert.equal(nodes.hover.hidden,true)
    pointer("pointermove",row.x)
  }
  verify(row)
}
const catches=notes.filter(x => x.time==="00:04.83" && x.hover==="00:04.83")
assert.equal(catches.length,2)
assert.equal(nodes.toggle.title,"Pause")
assert.equal(sources.at(-1).reversed,false)
assert.equal(sources.at(-1).rate,1)
const reversed=sources.filter(x=>x.reversed)
assert(reversed.length>=5)
assert(reversed.some(x=>x.rate>4))
assert(reversed.every(x=>x.rate<=7 && x.length>0))

// Supplemental interactions are independent of the three named tests in the ad.
const action = key => {
  const event=wave.event("keydown",{key})
  assert(event.defaultPrevented)
  present()
}
nodes.toggle.onclick()
action("Home")
assert.equal(nodes.time.textContent,"00:00.00")
action("ArrowLeft")
assert.equal(nodes.time.textContent,"00:00.00")
action("ArrowRight")
assert.equal(nodes.time.textContent,"00:00.10")
action("End")
assert.equal(nodes.time.textContent,"00:09.67")
nodes.back.onclick()
present()
assert.equal(nodes.time.textContent,"00:00.00")
pointer("pointerdown",320)
pointer("pointermove",1200,2)
pointer("pointercancel",800)
pointer("lostpointercapture",810)
present()
assert.equal(nodes.time.textContent,"00:00.96")
assert.equal(nodes.toggle.title,"Play")
assert.equal(nodes.hover.hidden,true)
nodes.repeat.onclick()
assert.equal(nodes.repeat.getAttribute("aria-pressed"),"true")
nodes.toggle.onclick()
transport.currentTime+=original.duration
present()
assert.equal(nodes.toggle.title,"Pause")
assert.equal(nodes.time.textContent,"00:00.00")
const receipt={ channels: original.numberOfChannels, frames:original.length, sample_rate: original.sampleRate,
                simulated_events:notes, pickups:catches, backward_grains:reversed.length,
                maximum_delta_ms:Math.max(...notes.map(x=>Math.abs(x.expected-x.seconds)))*1000 }
console.log("Passed",notes.length,"player states and",reversed.length,"reverse grains")
console.log(catches)
console.log("Largest measured clock error in milliseconds",receipt.maximum_delta_ms)
await writeFile("../test/event-receipt.json",JSON.stringify(receipt,null,2)+"\n")

