/* Offline controls. Only the explicit Save SVG button creates a download. */
const get = id => document.getElementById(id);
const art = get('art');
const stage = get('stage');
const sheet = get('sheet');
const tools = get('tools');
const widthInput = get('width');
const gapInput = get('spacing');
const badge = get('paintOut');
let current;
let pointer = null;
let scheduled = 0;
let gripSlope = 1;

function showNumber(control, target) {
  const value = Number(control.value);
  const fraction = unit((value - control.min) / (control.max - control.min));
  const text = value + ' px';
  control.style.setProperty('--fill', (fraction * 100).toFixed(2) + '%');
  control.setAttribute('aria-valuetext', text);
  get(target).textContent = text;
}

function fit() {
  const w = stage.clientWidth;
  const h = stage.clientHeight;
  if (!w || !h) return;
  const narrow = Number(widthInput.min);
  const wide = Number(widthInput.max);
  const base = Math.min(1.25, w / wide, h / MISO_HEIGHT);
  // Keep the grips moving with the pointer on small displays. Reserve a
  // little extra size for the shorter drawings when there is headroom.
  const space = (h / (MISO_HEIGHT * base) - 1) * narrow / (wide - narrow);
  const reserve = Math.min(.38 * unit((850 - w) / 460), unit(space));
  gripSlope = base * (1 - reserve);
  const scale = base * (1 + reserve * (wide - current.size) / current.size);
  sheet.style.width = (scale * current.size) + 'px';
  sheet.style.height = (scale * MISO_HEIGHT) + 'px';
}

function syncDrawing() {
  scheduled = 0;
  const p = placed(widthInput.value, gapInput.value, tools.elements.dye.value);
  if (!current) {
    art.innerHTML = misoVector(p);
  } else {
    const svg = art.firstElementChild;
    if (p.size !== current.size) {
      svg.setAttribute('width', p.size);
      svg.setAttribute('viewBox', p.view);
      get('ground').setAttribute('cx', p.center);
      get('ground').setAttribute('rx', p.radius);
      for (const id of ['chest', 'muzzle', 'rightCuff']) get(id).setAttribute('transform', p.front);
    }
    get('pullover').innerHTML = p.sweater;
    if (current.ink !== p.ink) {
      get('muzzle').innerHTML = tone(MISO.face, p.ink);
      get('leftCuff').innerHTML = tone(MISO.backCuff, p.ink);
      get('rightCuff').innerHTML = tone(MISO.foreCuff, p.ink);
    }
    get('pictureTitle').textContent = p.label;
  }
  current = p;
  showNumber(widthInput, 'widthOut');
  showNumber(gapInput, 'spacingOut');
  badge.textContent = p.ink.name;
  fit();
}
function updateSoon() {
  if (!scheduled) scheduled = requestAnimationFrame(syncDrawing);
}
function refreshNow() {
  if (scheduled) cancelAnimationFrame(scheduled);
  syncDrawing();
}

tools.addEventListener('input', updateSoon);
tools.addEventListener('submit', event => event.preventDefault());
get('restart').addEventListener('click', () => {
  tools.reset();
  refreshNow();
});
get('save').addEventListener('click', () => {
  refreshNow();
  const file = new Blob([misoVector(current)], {type:'image/svg+xml;charset=utf-8'});
  const address = URL.createObjectURL(file);
  const link = document.createElement('a');
  link.href = address;
  link.download = 'Miso-' + current.ink.name + '-' + current.size + '-' + current.spacing + '.svg';
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(address), 10000);
});

for (const grip of document.querySelectorAll('.grip')) {
  grip.addEventListener('pointerdown', event => {
    if (pointer || event.button !== 0 || !event.isPrimary) return;
    event.preventDefault();
    if (scheduled) refreshNow();
    pointer = {
      x: event.clientX, id: event.pointerId, width: Number(widthInput.value),
      scale: gripSlope, side: Number(grip.dataset.side)
    };
    grip.setPointerCapture(event.pointerId);
    grip.dataset.held = 'true';
  });
  grip.addEventListener('pointermove', event => {
    if (!pointer || event.pointerId !== pointer.id) return;
    const change = 2 * pointer.side * (event.clientX - pointer.x) / pointer.scale;
    widthInput.value = String(int(pointer.width + change, 676, 1584));
    updateSoon();
  });
  const release = event => {
    if (!pointer || event.pointerId !== pointer.id) return;
    pointer = null;
    delete grip.dataset.held;
    refreshNow();
  };
  grip.addEventListener('pointercancel', release);
  grip.addEventListener('lostpointercapture', release);
  grip.addEventListener('pointerup', release);
}

syncDrawing();
if (typeof ResizeObserver === 'function') new ResizeObserver(fit).observe(stage);
else window.addEventListener('resize', fit, {passive:true});
