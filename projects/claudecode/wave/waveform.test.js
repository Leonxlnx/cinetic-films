import { test } from "node:test"
import assert from "node:assert/strict"
import { bindWaveform } from "./waveform.js"

function drag(clientX) {
  const events = {}
  const wave = {
    addEventListener(name, fn) { events[name] = fn },
    getBoundingClientRect() { return { left: 80, width: 720 } },
    setPointerCapture(id) { assert.equal(id, 1) }
  }
  let phase = "hover"
  let value = null
  let preview = null
  bindWaveform(wave, {
    begin() { phase = "scrub" },
    seek(x) { assert.equal(phase, "scrub"); value = x },
    end() { phase = "rest" }
  }, x => { preview = x })

  function fire(type, x, id = 1) {
    events[type]({ type, currentTarget: wave, pointerId: id, button: 0,
      clientX: x, isPrimary: id === 1 })
  }
  fire("pointermove", 440)
  assert.equal(preview, .5)
  assert.equal(value, null)
  fire("pointerdown", 260)
  assert.equal(value, .25)
  fire("pointermove", 700, 2)
  assert.equal(value, .25)
  fire("pointermove", clientX)
  const fraction = value
  fire("pointerup", clientX)
  assert.equal(phase, "rest")
  assert.equal(preview, null)
  assert.equal(fraction, value)
  return fraction
}

test("Stops at the start", () => assert.equal(drag(44), 0))
test("Seeks halfway", () => assert.equal(drag(440), .5))
test("Stops at the end", () => assert.equal(drag(836), 1))

