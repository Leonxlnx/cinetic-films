// The pointer position is measured against the visible track.
export function position(event) {
  const { left, width } = event.currentTarget.getBoundingClientRect()
  if (width <= 0) return 0
  const x = (event.clientX - left) / width
  return Math.max(0, Math.min(1, x))
}

export function bindWaveform(wave, player, preview) {
  let dragging = false
  let active = null

  function move(event) {
    if (dragging && event.pointerId !== active) return
    const x = position(event)
    preview(x)
    if (dragging) player.seek(x)
  }

  function start(event) {
    if (!event.isPrimary || event.button !== 0 || dragging) return
    dragging = true
    active = event.pointerId
    wave.setPointerCapture(active)
    player.begin()
    move(event)
  }

  function end(event) {
    if (event.pointerId !== active) return
    if (event.type === "pointerup") move(event)
    dragging = false
    active = null
    preview(null)
    player.end()
  }

  wave.addEventListener("pointerdown", start)
  wave.addEventListener("pointermove", move)
  wave.addEventListener("pointerup", end)
  wave.addEventListener("pointercancel", end)
  wave.addEventListener("lostpointercapture", end)
  wave.addEventListener("pointerleave", () => { if (!dragging) preview(null) })
}

