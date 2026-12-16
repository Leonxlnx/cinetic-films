/* Test the actual document script against DOM stubs. No browser windows or file writes. */
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const page = fs.readFileSync(process.argv[2], 'utf8');
const embedded = /<script>([\s\S]*?)<\/script>/.exec(page)[1];
const callbacks = new Map();
const elements = new Map();
const unroll = () => {
  const calls = [...callbacks.values()];
  callbacks.clear();
  calls.forEach(f => f());
};
const newNode = id => {
  const events = {};
  return {
    id, events,
    style: {setProperty(k,v) {this[k]=v;}},
    addEventListener(name,fn) {events[name]=fn;},
    setAttribute(k,v) {this[k]=String(v);},
    getBoundingClientRect() {return {width:parseFloat(this.style.width)};},
    setPointerCapture(k) {this.pointer=k;},
    dataset: {}, remove(){},
    emit(name,e) {events[name](e);}
  };
};
const get = id => {
  if (!elements.has(id)) elements.set(id,newNode(id));
  return elements.get(id);
};
const range = (name,a,b,d) => Object.assign(get(name),{min:a,max:b,value:String(d)});
get('tools').elements = {dye:{value:'0'}};
get('tools').reset = () => {
  range('width',676,1584,840);
  range('spacing',36,88,48);
  get('tools').elements.dye.value='0';
};
get('tools').reset();
Object.assign(get('stage'),{clientWidth:1584,clientHeight:664});
get('art').firstElementChild=newNode('svg');
const left=newNode('left');
const right=newNode('right');
left.dataset.side='-1';
right.dataset.side='1';
let seq=0, exported, fileName, revocations=0;
const context=vm.createContext({
  requestAnimationFrame(fn) {callbacks.set(++seq,fn); return seq;},
  cancelAnimationFrame(n) {callbacks.delete(n);},
  window:{addEventListener(){}},
  Blob,
  URL:{
    createObjectURL(blob) {exported=blob; return 'blob:local';},
    revokeObjectURL(url) {assert.equal(url,'blob:local'); revocations++;}
  },
  document:{
    getElementById:get,
    querySelectorAll(name){assert.equal(name,'.grip');return [left,right];},
    body:{append(){}},
    createElement(tag){
      assert.equal(tag,'a');
      const el=newNode('link');
      el.click=function(){fileName=this.download;};
      return el;
    }
  },
  setTimeout(fn){fn();}
});
vm.runInContext(embedded,context);
const set = (id,val) => {
  get(id).value = String(val);
  get('tools').emit('input');
  unroll();
};
const drag = (el,start,finish) => {
  const event={clientX:start,isPrimary:true,pointerId:42,button:0,preventDefault(){}};
  el.emit('pointerdown',event);
  el.emit('pointermove',{...event,clientX:finish});
  unroll();
  el.emit('pointerup',event);
};
const check = async () => {
  assert.equal(get('widthOut').textContent,'840 px');
  assert.equal(get('art').innerHTML.includes('<clipPath id="jersey">'),true);
  assert.equal(get('paintOut').textContent,'Poppy');
  drag(right,320,450);
  assert.equal(get('widthOut').textContent,'1100 px');
  drag(left,40,120);
  assert.equal(get('widthOut').textContent,'940 px');
  drag(left,110,900);
  assert.equal(get('widthOut').textContent,'676 px');
  drag(right,0,1300);
  assert.equal(get('widthOut').textContent,'1584 px');
  set('width',1121);
  set('spacing',53);
  get('tools').elements.dye.value='2';
  get('tools').emit('input');
  unroll();
  assert.equal(get('spacingOut').textContent,'53 px');
  assert.equal(get('paintOut').textContent,'Moss');
  assert.equal(get('ground').rx,String(Math.round((.52*(369+281/.986)+104)*1e5)/1e5));
  assert.equal(get('art').firstElementChild.viewBox,'0 0 1121 462');
  assert.match(get('muzzle').innerHTML,/#1E7558/);
  assert.equal(fileName,undefined);
  assert.equal(revocations,0);
  get('save').emit('click');
  assert.equal(fileName,'Miso-Moss-1121-53.svg');
  assert.equal(revocations,1);
  assert.match(await exported.text(),/Miso in Moss, 1121 px wide with 53 px stripe spacing/);
  get('restart').emit('click');
  assert.equal(get('widthOut').textContent,'840 px');
  assert.equal(get('spacingOut').textContent,'48 px');
  assert.equal(get('paintOut').textContent,'Poppy');
  for (const [w,h] of [[320,410],[358,144],[724,94],[1440,640]]) {
    Object.assign(get('stage'),{clientWidth:w,clientHeight:h});
    const sheet = get('sheet');
    let previous = -1;
    for (const size of [676,840,972,1230,1510,1584]) {
      set('width',size);
      const pixels = parseFloat(sheet.style.width);
      assert.ok(pixels>previous && pixels<=w+.01);
      assert.ok(parseFloat(sheet.style.height)<=h+.01);
      previous=pixels;
    }
    set('width',840);
    const old = parseFloat(sheet.style.width);
    drag(right,100,113);
    assert.ok(Math.abs((parseFloat(sheet.style.width)-old)/2-13)<.52);
    drag(left,113,126);
    assert.ok(Math.abs(parseFloat(sheet.style.width)-old)<1);
  }
  console.log('Grips, stops, width, spacing, linked paint, SVG, reset and four responsive sizes passed.');
};
check().catch(error=>{console.error(error);process.exitCode=1;});
