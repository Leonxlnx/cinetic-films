/* Pressure in native frame coordinates. This is the same analytical map
   used for the launch film. It can run without a DOM for motion tests. */
'use strict'

const paintField = (() => {
  const {min,max,exp,cos,sin,tanh,hypot} = Math
  function ease(t, a, b) {
    const p = max(0, min(1, (t-a)/(b-a)))
    return p*p*(3-2*p)
  }

  function place(u, v, t) {
    const age = max(.04,t)
    const U = 1920*u, V = 1080*v
    const d = U-960, h = V-608
    const source = 960 + tanh(d/267)*221
    const field = 1-exp(-.123*age)
    const flick = age*.051*exp(-.058*age)
    const soften = ease(age, 22, 79)
    const front = 1-exp(-age*(.145-.046*tanh(h/287)))
    const radius = hypot(d*.00113, h*.00181)
    const bias = ease(radius, .13, 1.1)
    const width = field*(1+.079*exp(-.042*(age-7)))*(1-.27*bias*exp(-.14*age))
    const height = front*(1+.179*exp(-.065*(age-4)))*(1-.35*bias*exp(-.1*age))
    let x = source + (U-source)*width
    let y = 608 + h*height
    x += flick*.019*h*cos(u*12+v*7)
    y += flick*min(1,radius)*(-17-41*sin(u*15-v*6))
    y += soften*(28+52*cos(u*13+v*4))*bias
    x += soften*d*.039*sin(u*8-v*4)*bias
    return [x,y]
  }

  function bind(canvas, heading, pigment) {
    const g = canvas.getContext('2d')
    let token = 0, pending
    const gridX = 24, gridY = 15
    const px = 1920/gridX, py = 1080/gridY

    // Two locally affine elements per grid cell. One extra texel of print
    // under each triangle prevents a visible seam when the pressure moves.
    function triangle(a, b, d, U, V, s) {
      const [x0,y0] = a, [x1,y1] = b, [x2,y2] = d
      const cx = (x0+x1+x2)/3, cy = (y0+y1+y2)/3
      const xScale = s/px, yScale = s/py
      g.save()
      g.beginPath()
      for (const [x,y] of [a,b,d]){
        const stretch = 1+1.35/max(6,hypot(x-cx,y-cy))
        g.lineTo(cx+(x-cx)*stretch,cy+(y-cy)*stretch)
      }
      g.closePath()
      g.clip()
      g.transform((x1-x0)*xScale,(y1-y0)*xScale,(x2-x0)*yScale,(y2-y0)*yScale,x0,y0)
      const w = min(0,s*px)-2, h = min(0,s*py)-2
      g.drawImage(pigment,U+w,V+h,px+4,py+4,w,h,px+4,py+4)
      g.restore()
    }
    function render(age) {
      let top = Array.from({length: gridX+1}, (_,i)=>place(i/gridX,0,age))
      for (let j=0; j<gridY; j++){
        const bottom = Array.from({length:gridX+1}, (_,i)=>place(i/gridX,(j+1)/gridY,age))
        for (let i=0; i<gridX; i++){
          triangle(top[i],top[i+1],bottom[i],i*px,j*py,1)
          triangle(bottom[i+1],bottom[i],top[i+1],(i+1)*px,(j+1)*py,-1)
        }
        top=bottom
      }
    }
    return function paintSplash(word) {
      if (!pigment.complete || !pigment.naturalWidth) return
      token += 1
      const id = token
      cancelAnimationFrame(pending)
      const bounds = word.getBoundingClientRect()
      const x = bounds.left + bounds.width/2
      const y = bounds.top + bounds.height/2
      const pixelRatio = min(2,window.devicePixelRatio || 1)
      const scale = parseFloat(getComputedStyle(word).fontSize)/196
      const start = performance.now()
      canvas.width = window.innerWidth*pixelRatio
      canvas.height = window.innerHeight*pixelRatio
      g.setTransform(pixelRatio,0,0,pixelRatio,0,0)
      g.translate(x,y)
      g.scale(scale,scale)
      g.translate(-960,-540)
      heading.classList.add('focus')
      function pressure(now){
        if (token!==id) return
        const age = (now-start)*.06
        g.clearRect(-250,-170,2420,1430)
        if (age>=78){
          heading.classList.remove('focus','ink')
          return
        }
        g.globalAlpha = 1-ease(age,53,78)
        heading.classList.toggle('ink',age>=3 && age<67)
        render(max(age,.15))
        pending=requestAnimationFrame(pressure)
      }
      pressure(start)
    }
  }
  return {place,bind}
})()
if (typeof module !== 'undefined') module.exports = paintField
