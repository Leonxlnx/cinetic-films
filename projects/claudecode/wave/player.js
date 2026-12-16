import { bindWaveform } from "./waveform.js"
const $ = id => document.getElementById(id)
const audio = new AudioContext()
const recording = await (await fetch("./sample.wav")).arrayBuffer()
const tape = await audio.decodeAudioData(recording)
const meta = await (await fetch("./record.json")).json()
const reversed = audio.createBuffer(tape.numberOfChannels, tape.length, tape.sampleRate)
for (let c = 0; c < tape.numberOfChannels; c++) {
  reversed.copyToChannel(tape.getChannelData(c).slice().reverse(), c)
}
const duration = tape.duration
const clamp = (x, a, b) => Math.min(b, Math.max(a, x))
const pair = n => String(n).padStart(2, "0")
function stamp(t) {
  const centis = Math.floor(t * 100 + 1e-5)
  return pair(Math.floor(centis / 6000)) + ":" + pair(Math.floor(centis / 100) % 60) + "." + pair(centis % 100)
}
$("song").textContent = meta.title
$("artist").textContent = meta.artist
$("duration").textContent = stamp(duration)
let time = duration * 3 / meta.beats, preview = null, isPlaying = false, loop = false
let origin = 0, clock = 0, live = null, resume = false, dragging = false, last = null

function sound(buffer, start, rate, length, volume) {
  const source = audio.createBufferSource()
  const bus = audio.createGain()
  source.buffer = buffer
  source.playbackRate.value = rate
  source.connect(bus).connect(audio.destination)
  const a = audio.currentTime
  bus.gain.setValueAtTime(0, a)
  bus.gain.linearRampToValueAtTime(volume, a + .002)
  if (length) {
    bus.gain.linearRampToValueAtTime(0, a + length)
    source.start(a, start, length * rate)
  } else {
    source.start(a, start)
  }
  return () => {
    bus.gain.cancelScheduledValues(audio.currentTime)
    bus.gain.setTargetAtTime(0, audio.currentTime, .003)
    source.stop(audio.currentTime + .016)
  }
}

function pause() {
  update()
  isPlaying = false
  if (live) live()
  live = null
}
function play() {
  audio.resume()
  if (time >= duration) time = 0
  if (live) live()
  clock = audio.currentTime
  origin = time
  isPlaying = true
  live = sound(tape, time, 1, 0, .8)
}
function update() {
  if (!isPlaying) return
  time = Math.min(duration, origin + audio.currentTime - clock)
  if (time >= duration) {
    isPlaying = false
    live = null
    if (loop) play()
  }
}
function jump(t) {
  time = clamp(t, 0, duration)
  if (isPlaying) play()
}
$("toggle").onclick = () => isPlaying ? pause() : play()
$("back").onclick = () => jump(0)
$("repeat").onclick = () => {
  loop = !loop
  $("repeat").setAttribute("aria-pressed", String(loop))
}
const wave = $("wave")
wave.addEventListener("keydown", event => {
  const target = { ArrowLeft: time - .1, ArrowRight: time + .1, Home: 0, End: duration }[event.key]
  if (typeof target === "number") {
    event.preventDefault()
    jump(target)
  }
})
bindWaveform(wave, {
  begin() {
    audio.resume()
    resume = isPlaying
    pause()
    last = null
    dragging = true
  },
  seek(x) {
    const next = x * duration, now = audio.currentTime
    time = next
    if (last == null) last = { at: now, x: next }
    const dt = now - last.at
    if (dt < .012) return
    const velocity = (next - last.x) / dt
    if (Math.abs(velocity) > .05) {
      const rate = clamp(Math.abs(velocity), .32, 7)
      const reverse = velocity < 0
      sound(reverse ? reversed : tape, reverse ? duration - next : next, rate, .047, .28)
    }
    last = { at: now, x: next }
  },
  end() {
    dragging = false
    if (resume && time < duration) play()
  }
}, x => { preview = x })

// Use the very same signed peaks as the art in the launch cut.
const ctx = wave.getContext("2d")
function resize() {
  wave.width = Math.round(wave.clientWidth * devicePixelRatio)
  wave.height = Math.round(wave.clientHeight * devicePixelRatio)
}
new ResizeObserver(resize).observe(wave)
resize()
function frame() {
  update()
  $("time").textContent = stamp(time)
  $("toggle").classList.toggle("playing", isPlaying)
  $("toggle").title = isPlaying ? "Pause" : "Play"
  $("toggle").setAttribute("aria-label", $("toggle").title)
  const p = time / duration
  const hover = $("hover")
  hover.hidden = preview === null
  if (preview !== null) {
    hover.style.left = (clamp(preview, .06, .94) * 100) + "%"
    hover.textContent = stamp(preview * duration)
  }
  wave.setAttribute("aria-valuenow", (100 * p).toFixed(2))
  wave.setAttribute("aria-valuetext", stamp(time))
  wave.classList.toggle("dragging", dragging)
  const W = 1600, H = 496, mid = 264
  ctx.setTransform(wave.width / W, 0, 0, wave.height / H, 0, 0)
  ctx.clearRect(0, 0, W, H)
  ctx.fillStyle = "#b0aba0"
  for (let i = 0; i <= 160; i++) {
    const h = i % 10 === 0 ? 18 : (i % 5 === 0 ? 12 : 7)
    ctx.fillRect(i * 10 - .9, 18 - h, 1.8, h)
  }
  for (let i = 0; i < meta.peaks.length; i++) {
    const x = (i + .5) * W / meta.peaks.length
    let [above, below] = meta.peaks[i]
    const response = dragging ? 1 + .08 * 2 ** (-(((x - p * W) / 91) ** 2)) : 1
    above *= response
    below *= response
    const w = .72 * W / meta.peaks.length
    ctx.fillStyle = x < p * W ? "#df6845" : "#343330"
    ctx.beginPath()
    ctx.roundRect(x - w/2, mid - 201 * above, w, 201 * (above + below), w * .5)
    ctx.fill()
    // Show energy inside the positive and negative peak measurements.
    const rms = .54 * meta.tone[i][0] * response
    const top = Math.min(above, rms), bottom = Math.min(below, rms)
    ctx.fillStyle = x < p * W ? "#c0593b" : "#232321"
    ctx.fillRect(x - w/2, mid - 201 * top, w, 201 * (top + bottom))
  }
  if (preview != null && !dragging) {
    ctx.fillStyle = "#201f1e50"
    ctx.fillRect(W * preview - 1.4, 19, 2.8, H - 19)
  }
  const x = W * p
  ctx.fillStyle = "#d7562c"
  ctx.fillRect(x - 2, 0, 4, H)
  ctx.beginPath()
  ctx.moveTo(x - 12, 0)
  ctx.lineTo(x + 12, 0)
  ctx.lineTo(x + 12, 15)
  ctx.lineTo(x, 26)
  ctx.lineTo(x - 12, 15)
  ctx.closePath()
  ctx.fill()
  requestAnimationFrame(frame)
}
frame()

