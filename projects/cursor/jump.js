/* Offline interactive proof. The same jump function supplies the samples for the film. */
'use strict'

async function jump(word) {
  await rise(word, 0, -184)
  await fall(word, -184, 0)
  if (word.id === 'jump') splash(word)
}

function move(word, from, to, frames, easing) {
  const keys = [from, to].map(y => ({transform: 'translateY(' + y + 'px)'}))
  return word.animate(keys, {duration: frames * 1000 / 60, easing}).finished
}

function rise(word, a, b) {
  const frames = Math.round(11 * Math.sqrt(Math.abs(b - a) / 88))
  return move(word, a, b, frames, 'cubic-bezier(.33333333,.66666667,.66666667,1)')
}

function fall(word, a, b) {
  const frames = Math.round(13 * Math.sqrt(Math.abs(b - a) / 88))
  return move(word, a, b, frames, 'cubic-bezier(.33333333,0,.66666667,.33333333)')
}

function splash(word) {
  if (typeof document === 'undefined') return word.onLanding()
  window.paintSplash(word)
}

if (typeof module !== 'undefined') module.exports = {jump}
