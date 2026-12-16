// No external resources. The single HTML edition embeds this renderer,
// the indexed model shaders, the typeface and its license.
(function () {
  'use strict';
  const byID = id => document.getElementById(id);
  const scene = byID('pond');
  const proof = byID('proof');
  const bloom = byID('phase');
  const readout = byID('status');
  const rotation = byID('turn');
  const help = byID('notes');
  const details = byID('field-notes');
  const frame = byID('specimen');
  const vars = window.botanical;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let angle = .16, lift = .0, previous = 0, t = 0, schedule = 0;
  let motionReduced = reduced.matches;
  let spinning = !motionReduced, dragging = false;
  let opening = +bloom.value/100, target = opening;
  let renderer = null, anchor = null, revision = 0;
  let mobile = false, format = {w: 0, h: 0};
  let density = 1, elapsed = [], firstFrame = true;
  rotation.disabled=true;
  function showState() {
    frame.style.setProperty('--pos', target*100 + '%');
    const value = Math.round(target*100);
    readout.textContent = value + '%';
    bloom.setAttribute('aria-valuetext', value === 0 ? 'Closed' : value === 100 ? 'Fully open' : value + '% open');
    rotation.setAttribute('aria-pressed', String(spinning));
    rotation.setAttribute('aria-label', spinning ? 'Pause rotation' : 'Start rotation');
    rotation.title = rotation.getAttribute('aria-label');
  }

  async function buildSpecimen(generation) {
    const gl = scene.getContext('webgl2', {alpha: false, antialias: false, depth: false,
      preserveDrawingBuffer: false, powerPreference: 'low-power'});
    if (!gl) return null;
    const hdr = gl.getExtension('EXT_color_buffer_float');
    if (!hdr) return null;
    const parallel = gl.getExtension('KHR_parallel_shader_compile');
    function compile(stage, source) {
      const obj = gl.createShader(stage);
      gl.shaderSource(obj, source);
      gl.compileShader(obj);
      return obj;
    }
    function link(vertex, fragment) {
      const program = gl.createProgram();
      const shaders = [
        compile(gl.VERTEX_SHADER, vars[vertex]),
        compile(gl.FRAGMENT_SHADER, vars[fragment])
      ];
      shaders.forEach(shader => gl.attachShader(program, shader));
      gl.linkProgram(program);
      return {program, shaders, uniforms:null};
    }
    const record = link('points', 'store');
    const plant = link('vertex', 'plant');
    const veil = link('quad', 'finish');
    const light = link('shadowVertex', 'shadow');
    const names = ['pose','lens','sheet','size','shift','reveal','sunTurn','organ',
      'grid','capture','depthAtlas','extinction','baseIndex','shapeSize','shapeAtlas'];

    // The alternate optical views and range remain available during startup.
    // Ask the driver about each result only after it has finished its work.
    const giveFrame = () => new Promise(resolve => requestAnimationFrame(resolve));
    for (const stage of [record,plant,veil,light]) {
      const program = stage.program;
      do {
        await giveFrame();
        if (generation !== revision || gl.isContextLost()) return null;
      } while (parallel && !gl.getProgramParameter(program, parallel.COMPLETION_STATUS_KHR));
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        const logs = stage.shaders.map(obj => gl.getShaderInfoLog(obj));
        throw Error([gl.getProgramInfoLog(program), ...logs].join('\n'));
      }
      stage.shaders.forEach(shader => {
        gl.detachShader(program, shader);
        gl.deleteShader(shader);
      });
      stage.uniforms = Object.fromEntries(names.map(k => [k, gl.getUniformLocation(program, k)]));
    }
    let points=0;
    const patches = vars.patches.map(([x, y, count]) => {
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      const elements = [];
      for (let b=0;b<y;b++) for (let a=0;a<x;a++) {
        const base=b*(x+1)+a;
        elements.push(base,base+1,base+1+x,base+1+x,base+1,base+2+x);
      }
      const buf = gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, buf);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(elements), gl.STATIC_DRAW);
      gl.bindVertexArray(null);
      const base=points;
      const vertices=(x+1)*(y+1);
      points+=vertices*count;
      return {vao, x, y, count, number: elements.length, vertices, base};
    });
    function texture() {
      const tex=gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D,tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      return tex;
    }
    // Each deformed position is evaluated once per frame in a compact
    // floating-point table. Both cameras read the very same surface.
    const columns=512,rows=Math.ceil(points/columns);
    gl.activeTexture(gl.TEXTURE3);
    const table=texture();
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,columns,rows,0,gl.RGBA,gl.FLOAT,null);
    const geometry=gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER,geometry);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,table,0);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)return null;
    const shadowSize=1024;
    gl.activeTexture(gl.TEXTURE0);
    const sun=gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER,sun);
    const shade=texture();
    gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,shadowSize,shadowSize,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shade,0);
    gl.drawBuffers([gl.NONE]);
    gl.readBuffer(gl.NONE);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) return null;
    gl.activeTexture(gl.TEXTURE1);
    const pic=texture();
    gl.activeTexture(gl.TEXTURE2);
    const depth=texture();
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    const color=gl.createFramebuffer();
    let w=-1,h=-1;
    function resize() {
      w=format.w;h=format.h;
      scene.width=w;scene.height=h;
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D,pic);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,w,h,0,gl.RGBA,gl.HALF_FLOAT,null);
      gl.bindFramebuffer(gl.FRAMEBUFFER,color);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,pic,0);
      gl.activeTexture(gl.TEXTURE2);
      gl.bindTexture(gl.TEXTURE_2D,depth);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,w,h,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
      if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error('Color buffer unavailable');
    }
    function set(program, data) {
      gl.useProgram(program.program);
      const loc=program.uniforms;
      Object.entries(data).forEach(([name, value]) => {
        if(loc[name]===null)return;
        if(value.length===4)gl.uniform4fv(loc[name],value);
        else if(value.length===2)gl.uniform2fv(loc[name],value);
        else gl.uniform1f(loc[name],value);
      });
    }
    function draw(proc) {
      patches.forEach(({vao,number,x,y,count,vertices,base},k) => {
        gl.bindVertexArray(vao);
        gl.uniform1i(proc.uniforms.organ,k);
        gl.uniform2i(proc.uniforms.grid,x,y);
        gl.uniform1i(proc.uniforms.baseIndex,base);
        if(proc===record)gl.drawArraysInstanced(gl.POINTS,0,vertices,count);
        else gl.drawElementsInstanced(gl.TRIANGLES,number,gl.UNSIGNED_SHORT,0,count);
      });
      gl.bindVertexArray(null);
    }
    let recorded='', tested=false;
    return camera => {
      if(w!==format.w||h!==format.h)resize();
      const model=camera.pose[0]+' '+camera.pose[3];
      const changed=model!==recorded;
      if(changed){
        gl.disable(gl.DEPTH_TEST);
        gl.bindFramebuffer(gl.FRAMEBUFFER,geometry);
        gl.viewport(0,0,columns,rows);
        set(record,camera);
        gl.uniform2i(record.uniforms.shapeSize,columns,rows);
        draw(record);
        recorded=model;
      }
      gl.enable(gl.DEPTH_TEST);
      if(changed){
        gl.bindFramebuffer(gl.FRAMEBUFFER,sun);
        gl.viewport(0,0,shadowSize,shadowSize);
        gl.clearDepth(1);
        gl.clear(gl.DEPTH_BUFFER_BIT);
        set(light,camera);
        gl.uniform1i(light.uniforms.shapeAtlas,3);
        draw(light);
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER,color);
      gl.viewport(0,0,w,h);
      gl.clearColor(0,0,0,0);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      set(plant,camera);
      gl.uniform1i(plant.uniforms.extinction,0);
      gl.uniform1i(plant.uniforms.shapeAtlas,3);
      draw(plant);
      gl.disable(gl.DEPTH_TEST);
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      set(veil,camera);
      gl.uniform1i(veil.uniforms.depthAtlas,2);
      gl.uniform1i(veil.uniforms.capture,1);
      gl.drawArrays(gl.TRIANGLES,0,3);
      if(!tested) {
        tested=true;
        const code=gl.getError();
        if(code!==gl.NO_ERROR)throw new Error('The first WebGL frame returned '+code);
      }
    };
  }
  function keepDrawing() {
    if (!schedule&&!document.hidden) schedule=requestAnimationFrame(view);
  }
  function fit() {
    const w=Math.max(1,frame.clientWidth),h=Math.max(1,frame.clientHeight);
    const dpr=density*Math.min(Math.max(window.devicePixelRatio||1,1.33),2,Math.sqrt(2350000/(w*h)));
    mobile=w/h<=1.;
    format={w:Math.max(1,Math.round(w*dpr)),h:Math.max(1,Math.round(h*dpr))};
    // Keep the square proof at the scale of the interactive camera.
    const side=Math.max(w+1,h*1.14,h*vars.extent/Math.max(1,1.26*h/w));
    proof.style.width=side+'px';proof.style.height=side+'px';
    proof.style.left=w*.5+'px';proof.style.top=h*(mobile ? .442 : .433)+'px';
    if(renderer||frame.dataset.renderer)keepDrawing();
  }
  function performanceBudget(ms) {
    if(!renderer||!spinning||dragging||details.open||ms<3||ms>210)return;
    elapsed.push(ms);
    if(elapsed.length<32)return;
    const cost=elapsed.sort((a,b)=>a-b)[16];
    elapsed=[];
    if(cost>31 && format.w*format.h>620000 && density>.62) {
      // Only after sustained load. Animation preserves its real timing.
      density=Math.max(.62,density*.81);
      fit();
    }
  }
  function followMotionPreference() {
    // Match the explicit rotation control and the drawing clock. A media
    // change can reach a running animation before its change event.
    const current = reduced.matches;
    if (current === motionReduced) return;
    motionReduced = current;
    spinning = !!renderer && !current;
    showState();
  }
  function updateOpening(dt) {
    const gap = target - opening;
    const atRest = Math.abs(gap) < 0.00015;
    if (atRest || motionReduced || !renderer) {
      opening = target;
      return;
    }
    const step = 1 - Math.exp(-13.8 * dt);
    opening += gap * step;
  }

  function openLotus() {
    setValue(100);
  }

  function cameraPose() {
    const width = format.w;
    const height = format.h;
    const bloom = opening * opening * (3 - 2 * opening);
    const field = 0.855 + 0.439 * bloom;
    const tilt = 0.375 + 0.408 * bloom + lift;
    const center = 0.367 - 0.199 * bloom;
    const fit = Math.max(1, 1.26 * height / width);

    return {
      pose: [opening, angle, tilt, t],
      lens: [field * fit, center, 5.8, width / height],
      sheet: [0, 0, width, height],
      size: [width, height],
      shift: [0, mobile ? 0.058 : 0.067, 0.098, 2.4],
      reveal: [1, 0, 0, 0],
      sunTurn: 0
    };
  }

  function view(now) {
    schedule=0;
    const ms=previous ? Math.max(0,now-previous) : 0;
    const dt=Math.min(.09,ms/1000);
    previous=now;
    performanceBudget(ms);
    if(document.hidden)return;
    followMotionPreference();
    updateOpening(dt);
    if(!motionReduced&&!details.open&&spinning&&!dragging)t+=dt;
    if(spinning&&!dragging&&!details.open) angle+=dt*.16;
    const data=cameraPose();
    if(renderer){
      try{
        renderer(data);
        if(firstFrame) {
          firstFrame=false;
          frame.classList.remove('startup','still');
          frame.dataset.renderer='webgl2';
          rotation.disabled=false;
          showState();
        }
      }catch(e){console.warn(e);fallback();}
    }else flatProof(opening);
    if(opening!==target || (renderer&&spinning&&!dragging&&!details.open))keepDrawing();
  }
  function flatProof(index) {
    if(!vars.stills||!vars.stills.length)return;
    const value=index*100;
    let i=0;
    for(let k=1;k<vars.levels.length;k++){
      if(Math.abs(vars.levels[k]-value)<Math.abs(vars.levels[i]-value))i=k;
    }
    const selected=String(vars.levels[i]);
    if(proof.dataset.frame===selected)return;
    proof.src=vars.stills[i];
    proof.dataset.frame=selected;
  }
  function setValue(next) {
    bloom.value=String(Math.max(0,Math.min(100,next)));
    target=+bloom.value/100;showState();keepDrawing();
  }
  bloom.addEventListener('input',()=>setValue(+bloom.value));
  byID('bud').onclick=()=>setValue(0);
  byID('open').onclick=openLotus;
  frame.addEventListener('wheel', ev=>{
    if(!ev.deltaY||details.open||ev.ctrlKey||ev.metaKey)return;
    ev.preventDefault();setValue(+bloom.value+Math.sign(ev.deltaY)*Math.max(1,Math.min(9,Math.abs(ev.deltaY)*.046)));
  },{passive:false});
  rotation.onclick=()=>{spinning=!spinning;showState();keepDrawing();};
  help.onclick=()=>details.showModal();
  details.onclick=ev=>{if(ev.target===details)details.close();};
  details.addEventListener('close',keepDrawing);
  scene.addEventListener('keydown', ev=>{
    if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(ev.key))return;
    ev.preventDefault();spinning=false;
    if(ev.key==='ArrowLeft')angle-=.1;
    if(ev.key==='ArrowRight')angle+=.1;
    if(ev.key==='ArrowDown')lift=Math.max(-.27,lift-.06);
    if(ev.key==='ArrowUp')lift=Math.min(.58,lift+.06);
    showState();keepDrawing();
  });
  scene.addEventListener('pointerdown', ev=>{
    if(!ev.isPrimary||ev.button!==0)return;
    dragging=true;
    anchor={x:ev.clientX,y:ev.clientY,a:angle,b:lift};
    scene.setPointerCapture(ev.pointerId);
  });
  scene.addEventListener('pointermove',ev=>{
    if(!dragging||!scene.hasPointerCapture(ev.pointerId))return;
    angle=anchor.a-(ev.clientX-anchor.x)*4/frame.clientWidth;
    lift=Math.max(-.27,Math.min(.58,anchor.b+(ev.clientY-anchor.y)*2/frame.clientHeight));
    keepDrawing();
  });
  scene.addEventListener('lostpointercapture',()=>{dragging=false;keepDrawing();});
  document.addEventListener('visibilitychange',()=>{
    previous=0;
    if(document.hidden&&schedule){cancelAnimationFrame(schedule);schedule=0;}
    else keepDrawing();
  });
  window.addEventListener('resize',fit);
  document.fonts.ready.then(fit);
  reduced.addEventListener('change',()=>{followMotionPreference();keepDrawing();});
  function fallback() {
    renderer=null;
    frame.classList.remove('startup');
    frame.classList.add('still');
    frame.dataset.renderer='stills';
    scene.tabIndex=-1;
    rotation.disabled=true;
    spinning=false;
    flatProof(opening);showState();
  }
  async function initialize() {
    const generation = ++revision;
    let candidate = null;
    try {
      candidate = await buildSpecimen(generation);
    } catch (error) {
      console.warn(error);
    }
    if (generation !== revision) return;
    renderer = candidate;
    if(renderer){
      scene.tabIndex=0;
      firstFrame=true;
      previous=0;elapsed=[];
      motionReduced=reduced.matches;
      spinning=!motionReduced;
    }else fallback();
    fit();showState();
  }
  scene.addEventListener('webglcontextlost',ev=>{
    ev.preventDefault();revision++;fallback();
  });
  scene.addEventListener('webglcontextrestored',initialize);
  fit();showState();
  // Give the embedded initial view one paint before compiling shaders.
  requestAnimationFrame(()=>requestAnimationFrame(initialize));
})();
