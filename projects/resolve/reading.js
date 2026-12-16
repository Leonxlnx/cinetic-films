/* This program only reads the historical extract embedded above. */
(() => {
  'use strict'
  const byId = name => document.getElementById(name)
  const archive = JSON.parse(byId('archive').textContent)
  const rows = archive.episodes
  const compare = byId('compare')
  const profile = byId('profile')
  const figure = byId('figure')
  const ctx = figure.getContext('2d')
  if (!ctx || !rows || !rows.length) return
  const ink='#242623', slate='#2d5157', burnt='#b94f2f', lava='#d85b31', ash='#666a62'
  const colors = ['#9d321f','#b03c26','#db4b25','#ed6830','#f08840','#ffb358','#ffd697']
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)')
  const cap = v => Math.max(0,Math.min(1,v))
  const lerp = (a,b,t) => a+(b-a)*t
  const smooth = v => v*v*(3-2*v)
  let current = rows.findIndex(d => d.episode === 35)
  if (current < 0) current=0
  let height = rows[current].height
  let from = height
  let comparison = compare.checked ? 1 : 0
  let previousState = comparison
  let startTime = 0, tick = 0, handle = 0
  let clock = 0
  const entries = []

  function geometry(records) {
    return records.map(([k,d,pts,bias]) => {
      const path = new Path2D()
      pts.forEach(([x,y],i) => i ? path.lineTo(x,y) : path.moveTo(x,y))
      if (!d) path.closePath()
      return {k,d,path,bias}
    })
  }
  const lattice = geometry(archive.iron)
  const terrain = geometry(archive.ledge)
  function panel(items,x,base,unit,show=1) {
    ctx.save()
    ctx.translate(x,base)
    ctx.scale(unit,-unit)
    ctx.lineJoin='round'
    ctx.lineCap='butt'
    for (const shape of items) {
      const {k,d,path,bias}=shape
      ctx.globalAlpha=show*(items===terrain ? bias : 1)
      if (d) {
        ctx.lineWidth=d
        ctx.strokeStyle=k
        ctx.stroke(path)
      } else {
        ctx.fillStyle=k
        ctx.fill(path)
      }
    }
    ctx.restore()
  }

  /* Repeatable jets and angled spatter. Only the vertical maximum encodes data. */
  let state=5798532
  function rand() {state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296}
  function bell() {return (rand()+rand()+rand()+rand()-2)*1.726}
  const particles = []
  for (let i=0;i<3050;i++) {
    const concentrated = i<980
    const lane=rand()*2-1
    const angle=concentrated ? .018+lane*.056+bell()*.019 : .033+bell()*.13
    const high=concentrated ? 1-rand()*.085-.205*lane*lane :
      Math.max(.15,Math.pow(rand(),.31)-.73*Math.max(0,Math.abs(angle)-.106))
    const row=Math.min(5,Math.floor(Math.pow(rand(),.82)*5.35))
    const width=concentrated ? (rand()<.52 ? 3 : 2) : (rand()<.39 ? 2 : (rand()<.52 ? 1 : 0))
    particles.push({angle,high,row,width,concentrated,origin:rand(),phase:rand()*Math.PI*2,
      dx:(rand()-.5)*.068,drag:.02+rand()*.1})
  }
  function fountain(x,base,h,unit,time) {
    if (h<=.05) return
    const w=479*Math.pow(h/479,.79)
    ctx.save()
    ctx.translate(x,base)
    ctx.scale(unit,-unit)
    ctx.beginPath()
    ctx.rect(-230,0,460,h)
    ctx.clip()
    ctx.lineCap='round'
    ctx.lineJoin='round'
    // Measured peak of the continuous body. Detached particles do not set it.
    for (let layer=0;layer<3;layer++) {
      const high=[1,.992,.957][layer]
      ctx.beginPath()
      for (let side=0;side<2;side++) {
        for (let i=0;i<=106;i++) {
          const t=lerp(.325,high,side?1-i/106:i/106)
          const u=t-.21*time
          const end=Math.pow(cap((high-t)*9.1),.71)
          const center=t*(.005+.031*Math.sin(3*t+1.3*time))+.004*Math.sin(u*83)*end
          const noise=.005*Math.cos(21*t-2.45*time+layer)+.006*Math.sin(u*91+side)+.003*Math.cos(u*185)
          const size=(.035-layer*.0081+noise)*end*cap((t-.325)/.19)+.002
          const pos=w*(center+(side?-size:size))
          if (!i && !side) ctx.moveTo(pos,t*h)
          else ctx.lineTo(pos,t*h)
        }
      }
      ctx.fillStyle=colors[layer+1]
      ctx.closePath()
      ctx.fill()
    }
    for (let j=0;j<6;j++) {
      const fraction=[.79,.723,.772,.675,.578,.435][j]+.039*Math.sin(1.7*time+j)
      ctx.beginPath()
      for (let side=0;side<2;side++) {
        for (let i=0;i<=120;i++) {
          const t=side ? 1-i/120 : i/120
          const v=side ? -1 : 1
          const u=t-.28*time
          const wave=.018*Math.sin(3*t-.6)-.043*t*t+.009*Math.sin(12*t-1.6*time)
          const noise=.008*Math.sin(u*48+j*2)+.005*Math.sin(u*123+v*j)+.004*Math.sin(u*191-v*3.1)
          const thick=.023+.048*Math.sin(t*Math.PI*.77)+.013*Math.sin(t*21+time*1.3+j)
          const jet=wave+.005*Math.cos(u*32+j)+noise*.51+v*Math.pow(cap((1-t)*3.9),.84)*(thick+noise)*(.94-j*.121)
          if (side===0 && i===0) ctx.moveTo(jet*w,t*h*fraction)
          else ctx.lineTo(jet*w,t*h*fraction)
        }
      }
      ctx.closePath()
      ctx.fillStyle=colors[j]
      ctx.fill()
    }
    const spray=Array.from({length:24},()=>new Path2D())
    for (const p of particles) {
      const life=(p.origin+time/((p.concentrated?3.91:4.7)*Math.sqrt(p.high)))%1
      const y=4*life*(1-life)*p.high
      const u=life*2
      let x1
      if (p.concentrated) {
        x1=((p.angle-.036*life)*life*2.7+.0105*Math.sin(p.phase+5*y)+.034*Math.sin(3*y+time*1.23))*w
      } else {
        x1=(p.dx+p.angle*.65*u+(.024-p.drag*.51)*u*u+.003*Math.cos(p.phase+life*7))*w
      }
      if (y<.014 || Math.abs(x1)>228) continue
      const path=spray[p.row*4+p.width]
      const vy=(1-2*life)*Math.sqrt(p.high)
      path.moveTo(x1,y*h)
      path.lineTo(x1-p.angle*5,y*h-.012*h*vy*(p.width+1))
    }
    for (let i=0;i<spray.length;i++) {
      ctx.strokeStyle=colors[Math.floor(i/4)]
      ctx.globalAlpha=.91
      ctx.lineWidth=[1.11,1.81,3.35,5.08][i%4]*Math.pow(w/479,.48)
      ctx.stroke(spray[i])
    }
    ctx.restore()
  }
  function rule(x0,y0,x1,y1,k=ink,width=1,opacity=1,dash=[]) {
    ctx.save()
    ctx.lineWidth=width
    ctx.strokeStyle=k
    ctx.globalAlpha=opacity
    ctx.setLineDash(dash)
    ctx.beginPath()
    ctx.moveTo(x0,y0)
    ctx.lineTo(x1,y1)
    ctx.stroke()
    ctx.restore()
  }
  function label(text,x,y,size,color,opacity=1,weight=460) {
    ctx.save()
    ctx.font=weight+' '+size+'px Figtree,Arial,sans-serif'
    ctx.fillStyle=color
    ctx.textAlign='center'
    ctx.textBaseline='middle'
    ctx.globalAlpha=opacity
    ctx.fillText(text,x,y)
    ctx.restore()
  }
  function dot(x,y,r,color,opacity=1) {
    ctx.save()
    ctx.beginPath()
    ctx.globalAlpha=opacity
    ctx.fillStyle=color
    ctx.arc(x,y,r,0,Math.PI*2)
    ctx.fill()
    ctx.restore()
  }

  function render(time) {
    const w=figure.clientWidth, h=figure.clientHeight
    if (w<1 || h<1) return
    const ratio=Math.min(2.5,Math.max(1.2,window.devicePixelRatio || 1))
    const wp=Math.round(w*ratio), hp=Math.round(h*ratio)
    if (figure.width!==wp || figure.height!==hp) {
      figure.width=wp
      figure.height=hp
    }
    ctx.setTransform(wp/w,0,0,hp/h,0,0)
    ctx.clearRect(0,0,w,h)
    const narrow=w<752
    const base=h-(narrow ? 45 : 54)
    const unit=Math.max(.16,Math.min((base-(narrow?58:32))/479,w/(narrow ? 801 : 1099)))
    const xHot=lerp(w*.5,w*(narrow ? .29 : .314),comparison)
    const xCold=w*(narrow ? .751 : .699)
    const hot=base-unit*height
    const cool=base-unit*330
    const active=rows[current]
    const tint=1-Math.min(1,Math.abs(height-active.height)/9)
    const center=w*(narrow ? .564 : .518)
    const labelSize=narrow ? (w<330 ? 15 : 17) : 22
    const numeric=narrow ? (w<330 ? 20 : 23) : Math.min(33,w*.0325)
    rule(w*.047,base,w*.953,base,ink,1,.75)
    if (comparison>0) {
      panel(lattice,xCold,base,unit,comparison)
      label('Eiffel Tower',xCold,base+(narrow?23:31),labelSize,ink,comparison)
      if (narrow) {
        label('330 m',xCold,cool-21,numeric,slate,comparison)
      } else {
        label('330 m',xCold+w*.119,cool,numeric,slate,comparison)
        rule(xCold+12,cool,xCold+w*.119-numeric*1.83,cool,slate,.91,comparison*.81,[3,4])
      }
      if (comparison>.83) {
        const alpha=cap((comparison-.83)/.17)*tint
        rule(xHot+38*unit,hot,center-5,hot,burnt,1,alpha*.76,[3,4])
        rule(center+5,cool,xCold-12*unit,cool,slate,1,alpha*.76,[3,4])
        rule(center,hot,center,cool,burnt,1,alpha*.8)
        rule(center-5,cool,center+5,cool,slate,1.2,alpha)
        dot(center,hot,2.7,lava,alpha)
        for(let j=25;j<Math.abs(active.height-330);j+=25) {
          const y=cool-unit*j*Math.sign(active.height-330)
          rule(center-2,y,center+(j%50===0?4:2),y,burnt,.8,alpha*.68)
        }
      }
    }
    fountain(xHot,base,height,unit,time)
    panel(terrain,xHot,base,unit)
    label('Lava fountain',xHot,base+(narrow?23:31),labelSize,ink)
    if (narrow) {
      label(active.height+' m',xHot,hot-23,numeric,burnt,tint)
    } else {
      label(active.height+' m',xHot-w*.151,hot,numeric,burnt,tint)
      rule(xHot-w*.151+numeric*1.85,hot,xHot-42*unit,hot,burnt,.89,tint*.83,[3,4])
    }
  }

  function advance(now) {
    handle=0
    const dt=Math.max(0,now-startTime)
    const p=reduced.matches ? 1 : cap(dt/580)
    height=lerp(from,rows[current].height,smooth(p))
    comparison=lerp(previousState,compare.checked?1:0,smooth(p))
    if (now-tick>30 || p===1 && dt<640 || reduced.matches) {
      clock+=Math.min(.075,Math.max(0,(now-tick)/1000))
      tick=now
      render(clock)
    }
    if (dt<2450 && !reduced.matches && !document.hidden) handle=requestAnimationFrame(advance)
  }
  function motion() {
    if (handle) cancelAnimationFrame(handle)
    startTime=performance.now()
    from=height
    previousState=comparison
    handle=requestAnimationFrame(advance)
  }
  function setIndex(index,focus=false,animate=true) {
    index=Math.max(0,Math.min(rows.length-1,index))
    const old=current
    current=index
    const d=rows[index]
    const diff=d.height-330
    let message='About '+d.height+' m above the vent'
    if (compare.checked) message=diff===0 ? 'About the same height' :
      'About '+Math.abs(diff)+' m '+(diff>0 ? 'higher' : 'lower')
    byId('heading').textContent=message
    byId('dates').textContent=d.dates
    byId('number').textContent='Episode '+d.episode
    figure.setAttribute('aria-label','Kīlauea’s lava fountain reached about '+d.height+
      ' metres above the vent.'+(compare.checked ? ' The Eiffel Tower is 330 metres tall, including its antenna.' : ''))
    for (const i of [old,index]) {
      const chosen=index===i
      entries[i].setAttribute('aria-pressed',String(chosen))
      entries[i].tabIndex=chosen ? 0 : -1
      byId('ep'+rows[i].episode).classList.toggle('active',chosen)
    }
    byId('prior').disabled=index===0
    byId('next').disabled=index===rows.length-1
    if (focus) entries[index].focus({preventScroll:true})
    if (animate && !reduced.matches) motion()
    else {
      if(handle) cancelAnimationFrame(handle)
      handle=0
      height=d.height
      comparison=compare.checked?1:0
      render(clock)
    }
  }
  rows.forEach((d,i)=>{
    const button=document.createElement('button')
    button.type='button'
    button.setAttribute('aria-pressed','false')
    button.tabIndex=-1
    button.title='Episode '+d.episode+' · '+d.dates+' · about '+d.height+' m'
    button.setAttribute('aria-label',button.title)
    button.style.setProperty('--peak',(100*d.height/479).toFixed(4)+'%')
    button.appendChild(document.createElement('i'))

    if ([4,10,15,20,25,30,35,39].includes(d.episode)) {
      const number=document.createElement('span')
      number.textContent=String(d.episode)
      number.setAttribute('aria-hidden','true')
      button.appendChild(number)
      if ([15,25,35].includes(d.episode)) button.className='minor'
    }
    button.addEventListener('click',()=>setIndex(i,false,current!==i))
    entries.push(button)
    profile.appendChild(button)
  })
  profile.addEventListener('keydown',evt=>{
    const to={ArrowLeft:current-1,ArrowDown:current-1,ArrowRight:current+1,ArrowUp:current+1,
      PageDown:current-5,PageUp:current+5,Home:0,End:rows.length-1}[evt.key]
    if (to===undefined) return
    evt.preventDefault()
    setIndex(to,true)
  })
  let drag=null
  profile.addEventListener('pointerdown',evt=>{
    if (evt.button!==0) return
    drag={x:evt.clientX,pid:evt.pointerId,moved:false}
  })
  profile.addEventListener('pointermove',evt=>{
    if (!drag || drag.pid!==evt.pointerId) return
    if (!drag.moved && Math.abs(evt.clientX-drag.x)<6) return
    if (!drag.moved) profile.setPointerCapture(evt.pointerId)
    drag.moved=true
    const box=profile.getBoundingClientRect()
    const pos=Math.floor(rows.length*(evt.clientX-box.left)/box.width)
    if (pos!==current) setIndex(pos,false,false)
  })
  function endDrag() {drag=null}
  for (const event of ['pointerup','pointercancel','lostpointercapture']) window.addEventListener(event,endDrag)
  byId('prior').addEventListener('click',()=>setIndex(current-1))
  byId('next').addEventListener('click',()=>setIndex(current+1))
  compare.addEventListener('change',()=>setIndex(current))
  window.addEventListener('resize',()=>render(clock))
  document.addEventListener('visibilitychange',()=>{
    if (document.hidden && handle) cancelAnimationFrame(handle)
    if (!document.hidden) setIndex(current,false,false)
  })
  if (reduced.addEventListener) reduced.addEventListener('change',()=>setIndex(current,false,false))
  byId('sources').open=false
  document.documentElement.classList.remove('no-js')
  setIndex(current,false,false)
  if (document.fonts) document.fonts.ready.then(()=>render(clock))
  motion()
})()


