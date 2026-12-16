/* Instrument the private Aster example. Local Node-only test with no browser API.
 * Capture WebGL input state for isolated desktop and mobile poses without
 * running a requestAnimationFrame loop or exporting a moving sequence. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const results={poses:[],checks:[],arrays:{},shaders:{}};
for (const leaf of ['original','hover','index']) {
  const html=fs.readFileSync(path.join(__dirname,'example',leaf+'.html'),'utf8');
  const js=html.split('<script>').pop().split('</script>')[0];
  const body=js.slice(js.indexOf('const SHADERS'));
  assert.ok(body.startsWith('const SHADERS'));
  for(const kind of ['mouse','touch','keyboard','reduced']) {
    const wide= kind!=='touch';
    const width=wide?841:390;
    const height=wide?788:790;
    const motion=kind!=='reduced';
    let selected, bound, timer=null, now=725, shaderID=0, programID=0;
    let draws=[],status='',ready=false;
    const noop=()=>{};
    const state={};
    const gl=new Proxy({
      ARRAY_BUFFER:1,ELEMENT_ARRAY_BUFFER:2,UNSIGNED_SHORT:3,TRIANGLES:4,FRAMEBUFFER_COMPLETE:5,
      createShader(){return ++shaderID;},
      createProgram(){return ++programID;},
      createBuffer(){return {};},
      createVertexArray(){return {};},
      createFramebuffer(){return {};},
      createRenderbuffer(){return {};},
      createTexture(){return {};},
      getShaderParameter(){return true;},getProgramParameter(){return true;},
      shaderSource(shader,source){results.shaders[shader]=source;},
      checkFramebufferStatus(){return 5;},
      bufferData(target,values){results.arrays[target]=Array.from(values);},
      getUniformLocation(obj,key){return key;},
      useProgram(program) { selected=program; },
      bindFramebuffer(_,fbo) {bound=fbo;},
      drawElementsInstanced(mode,count,type,offset,copies){
        assert.equal(mode,4);assert.equal(count,results.arrays[2].length);
        assert.equal(type,3);assert.equal(offset,0);assert.equal(copies,12);
        assert.equal(Boolean(bound),selected===1);draws.push(selected);
      },
      drawArrays(mode,first,count) {
        assert.equal(mode,4);assert.equal(first,0);assert.equal(count,3);
        assert.equal(Boolean(bound),false);draws.push(selected);
      },
      uniformMatrix3fv(k,t,v){assert.equal(t,false);state[k]=Array.from(v);},
      uniform1f(k,x){state[k]=x;},uniform1i(k,x){state[k]=x;},
      uniform2fv(k,v){assert.equal(v.length,2);state[k]=v;},
      uniform4fv(k,v){assert.equal(v.length,4);state[k]=v;}
    },{get(t,k){return t[k]??noop;}});
    const canvas={getContext(k){assert.equal(k,'webgl2');return gl;}};
    const button={
      style:{},
      setAttribute(k,v) {assert.equal(k,'aria-pressed');status=v;},
      matches(k){return k===':focus-visible' && kind==='keyboard';}
    };
    const screen={style:{setProperty(k,v){assert.equal(k,'--level');screen.level=+v;}}};
    function matchMedia(query) {
      return {matches:query.includes('reduced-motion')?!motion:query.includes(wide?': hover':': none')};
    }
    const environment={
      document:{querySelector(k){return k==='canvas'?canvas:button;},documentElement:screen},
      matchMedia, innerWidth:width, innerHeight:height, devicePixelRatio:1,
      addEventListener:noop, requestAnimationFrame(fn){assert.ok(!timer);timer=fn;return 63;},
      performance:{now(){return now;}}
    };
    environment.window=environment;
    vm.runInNewContext(body,environment,{timeout:3500});
    function step(time,position,store=false) {
      now=time;
      if (timer) {let fn=timer;timer=null;draws=[];fn(time);assert.deepEqual(draws,[1,3,2]);}
      const level=state.act[0];
      assert.ok(Math.abs(level-position)<.00001);
      assert.ok(Math.abs(screen.level-(wide?0:position))<.00001);
      if (store) results.poses.push({leaf,kind,t:time,width,height,state:JSON.parse(JSON.stringify(state)),status});
      ready=true;
    }
    step(now,0,leaf==='original' && kind==='mouse');
    now+=320;
    if (kind==='touch') button.onclick?.();
    if (kind==='keyboard') button.onfocus?.();
    if (kind==='mouse' || kind==='reduced') {
      button.onpointerenter?.();
      button.onpointermove?.({clientX:.56*width,clientY:.583*height});
    }
    const opens=kind==='touch'?leaf==='index':leaf!=='original';
    if (kind==='touch' && opens) assert.equal(status,'true');
    const t=.5;
    const k=opens?(motion?1-(1-t)**4*(1+4*t):1):0;
    step(now+272.5,k,false);
    step(now+307,opens?1:0, (kind==='mouse' && leaf==='hover') || (kind==='touch' && leaf==='index'));
    if (!motion) assert.ok(!timer);
    now+=290;
    if (kind==='touch') button.onclick?.();
    else if (kind==='keyboard') button.onblur?.();
    else button.onpointerleave?.();
    step(now+492,0,leaf==='index' && kind==='touch');
    if (kind==='touch' && opens) assert.equal(status,'false');
    results.checks.push({leaf,kind,ready,opens});
  }
}
process.stdout.write(JSON.stringify(results));
