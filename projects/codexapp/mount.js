/* Aster. Standalone illustration, no server or requests. */
function mountSymbol(button) {
  const canvas = document.querySelector('canvas');
  const gl = canvas.getContext('webgl2', {alpha:false, antialias:true, depth:true});
  if (!gl) {
    document.documentElement.classList.add('still');
    button.disabled = true;
    return {open:()=>{}, close:()=>{}, follow:()=>{}, toggle:()=>false};
  }
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  function shader(type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      throw new Error(gl.getShaderInfoLog(shader));
    }
    return shader;
  }
  function program(vertex, fragment) {
    const obj = gl.createProgram();
    const vert = shader(gl.VERTEX_SHADER, vertex);
    const frag = shader(gl.FRAGMENT_SHADER, fragment);
    gl.attachShader(obj, vert); gl.attachShader(obj, frag);
    gl.bindAttribLocation(obj, 0, 'grid');
    gl.linkProgram(obj);
    if (!gl.getProgramParameter(obj, gl.LINK_STATUS)) {
      throw new Error(gl.getProgramInfoLog(obj));
    }
    gl.deleteShader(vert); gl.deleteShader(frag);
    return obj;
  }
  function array(data, target) {
    const out = gl.createBuffer();
    gl.bindBuffer(target, out);
    gl.bufferData(target, data, gl.STATIC_DRAW);
    return out;
  }
  const lookup = new Map();
  function use(shader, properties) {
    gl.useProgram(shader);
    if (!lookup.has(shader)) lookup.set(shader, {});
    const locations = lookup.get(shader);
    for (const [k,v] of Object.entries(properties)) {
      if (!(k in locations)) locations[k]=gl.getUniformLocation(shader,k);
      const loc = locations[k];
      if (!loc) continue;
      if (k === 'turn') gl.uniformMatrix3fv(loc,false,v);
      else if (['model','finish','castOnly','castMap'].includes(k)) gl.uniform1i(loc,v);
      else if (typeof v === 'number') gl.uniform1f(loc,v);
      else if (v.length === 4) gl.uniform4fv(loc,v);
      else if (v.length === 2) gl.uniform2fv(loc,v);
    }
  }
  const cast = program(SHADERS.vertex, SHADERS.cast);
  const mark = program(SHADERS.vertex, SHADERS.shade);
  const field = program(SHADERS.screen, SHADERS.field);
  const geom = gl.createVertexArray();
  gl.bindVertexArray(geom);
  const x = 68, y = 38;
  const points=[], tris=[];
  for (let j=0; j<=y; j++) for (let i=0; i<=x; i++) {
    points.push(i/x,j/y);
    const a=j*(x+1)+i;
    if (i<x && j<y) tris.push(a,a+x+1,a+1,a+x+1,a+x+2,a+1);
  }
  array(new Float32Array(points),gl.ARRAY_BUFFER);
  array(new Uint16Array(tris),gl.ELEMENT_ARRAY_BUFFER);
  gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  gl.enableVertexAttribArray(0);
  gl.bindVertexArray(null);

  const buffer=gl.createFramebuffer();
  const depth=gl.createRenderbuffer();
  const map=gl.createTexture();
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D,map);
  gl.texStorage2D(gl.TEXTURE_2D,10,gl.RGBA8,768,768);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.bindFramebuffer(gl.FRAMEBUFFER,buffer);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,map,0);
  gl.bindRenderbuffer(gl.RENDERBUFFER,depth);
  gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,768,768);
  gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depth);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw new Error('Depth target unavailable');
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);

  let width, height, radius;
  let amount=0, to=0, from=0, pivot=0, tick=0, start=0, night=0;
  let aimX=0, aimY=0, force=0, last=0;
  let u=0, v=0;
  function fit() {
    width=innerWidth; height=innerHeight;
    const density=Math.min(devicePixelRatio||1,2.4,Math.sqrt(3340000/(width*height)));
    canvas.width=Math.max(1,Math.round(width*density));
    canvas.height=Math.max(1,Math.round(height*density));
    radius=Math.min((282/841)*width,.357*height,336);
    button.style.width=radius*(472/282)+'px';
    button.style.height=radius*(436/282)+'px';
    request();
  }
  function matrix(rx,ry,rz) {
    const r=Math.PI/180;
    const i=Math.cos(rx*r), j=Math.cos(ry*r), k=Math.cos(rz*r);
    const l=Math.sin(rx*r), m=Math.sin(ry*r), n=Math.sin(rz*r);
    return [k*j,n*j,-m, k*m*l-n*i,n*m*l+k*i,j*l, k*m*i+n*l,n*m*i-k*l,j*i];
  }
  function draw(time) {
    tick=0;
    if (window.location && ['#type','#color'].includes(window.location.hash)) return;
    const t=Math.max(0,Math.min(1,(time-start)/(to?545:460)));
    const a=motion.matches ? 1 : 1-Math.pow(1-t,4)*(1+4*t);
    const dt=Math.max(.001,Math.min(.045,(time-last)/1000));
    last=time;
    amount=from+(to-from)*a;
    const decay=motion.matches?0:Math.exp(-dt*13);
    u=aimX+(u-aimX)*decay;
    v=aimY+(v-aimY)*decay;
    const k=amount;
    const secs=(time-pivot)/1000;
    const stroke=Math.sin(Math.PI*t)*Number(!motion.matches && (to || from>0));
    const params={
      size:[canvas.width,canvas.height],viewport:[width,height],time:motion.matches?0:secs,
      pos:[width*.5,height*.5+7,radius,6],crop:[-2,-2,width+2,height+2],jitter:[0,0],
      opts:[-.31+.46*k+.14*v,.253,to?-.65+2.35*t:-2,night*k],
      act:[k,.25*k,0,stroke],feel:[.53*k,0,u,v],castMap:0,
      model:8, finish:4, turn:matrix((-14-23*v)*k,(-11+25*u)*k,8-19*k+5*(u-.246)*k)
    };
    document.documentElement.style.setProperty('--level',String(night*k));
    gl.bindFramebuffer(gl.FRAMEBUFFER,buffer);
    gl.viewport(0,0,768,768);
    gl.enable(gl.DEPTH_TEST);
    gl.clearColor(0,0,0,0);gl.clearDepth(1);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.bindVertexArray(geom);
    use(cast,{...params,castOnly:1});
    gl.drawElementsInstanced(gl.TRIANGLES,tris.length,gl.UNSIGNED_SHORT,0,12);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.bindTexture(gl.TEXTURE_2D,map);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.disable(gl.DEPTH_TEST);
    gl.bindVertexArray(null);
    use(field,params);
    gl.drawArrays(gl.TRIANGLES,0,3);
    gl.bindVertexArray(geom);
    gl.enable(gl.DEPTH_TEST);
    use(mark,{...params,castOnly:0});
    gl.drawElementsInstanced(gl.TRIANGLES,tris.length,gl.UNSIGNED_SHORT,0,12);
    gl.bindVertexArray(null);
    if (!motion.matches && (to===1 || t<1 || Math.abs(aimX-u)+Math.abs(aimY-v)>.001)) request();
  }
  function request(){ if(!tick)tick=requestAnimationFrame(draw); }
  function target(next, mode) {
    if (to===next) return;
    if (next) {night=mode; pivot=performance.now();}
    from=amount;
    to=next;
    start=performance.now();
    request();
  }
  fit();
  addEventListener('resize', fit);
  addEventListener('hashchange', request);
  return {
    open(){target(1,0);},
    close(){aimX=aimY=0; target(0,night);},
    toggle(){target(1-to,1); return !!to;},
    follow(e){
      if (motion.matches) return;
      aimX=(e.clientX-width*.5)/radius;
      aimY=(e.clientY-height*.5-7)/radius;
      request();
    }
  };
}
