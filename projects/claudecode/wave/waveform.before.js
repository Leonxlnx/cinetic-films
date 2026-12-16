// The pointer position is measured against the visible track.
export function position(event) {
  const { left, width } = event.currentTarget.getBoundingClientRect()
  if (width <= 0) return 0
  const x = (event.clientX - left) / width
  return Math.max(0, Math.min(1, x))
}

export function bindWaveform(wave, player, preview) {
  function move(event) {
    const x = position(event)
    preview(x)
  }

  wave.addEventListener("pointermove", move)
  wave.addEventListener("pointerleave", () => preview(null))
}

