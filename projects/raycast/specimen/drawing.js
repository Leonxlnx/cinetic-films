/* Adapt the same standing vector as the movie, using native garment units. */
const MISO_Z = 0.986;
const MISO_HEIGHT = 462;
const BASE_BACK = 369;
const real = n => String(Math.round(n * 1e5) / 1e5);
const unit = n => Math.max(0, Math.min(1, n));
const int = (value, a, b) => Math.min(b, Math.max(a, Math.round(Number(value) || a)));
const pos = p => p.map(real).join(' ');
const moveBy = x => 'translate(' + real(x) + ' 0)';
const three = p => p.slice(1).map(pos).join(' ');
const tone = (source, paint) => source.replace(/@([a-z]+)@/g, (original, key) => paint[key]);

function placed(width, gap, color) {
  const size = int(width, 676, 1584);
  const spacing = int(gap, 36, 88);
  const ink = MISO.palette[int(color, 0, MISO.palette.length - 1)];
  const shift = (size - 840) / MISO_Z;
  const length = BASE_BACK + shift;
  const origin = size * .5 - MISO_Z * (length * .5 + 14);
  const start = 20;
  const end = length - 26;

  // Preserve the actual curvature of the two cuffs. All intermediate
  // stripes are separate, cropped paths in the same design coordinates.
  function side(x, a = -79, b = 74) {
    const raw = (x - start) / (end - start);
    const v = unit(raw);
    const curve = 20 * raw * (1 - raw);
    const top = a + curve - v;
    const bottom = b - curve + 5 * v;
    return [[x, top], [x - 15, top + 41], [x - 14, bottom - 53], [x + 6, bottom]];
  }
  function stripe(x, width) {
    const p = side(x, -92, 91);
    const a = [p[0][0] + 2, p[0][1]];
    const b = [p[1][0] - 2, p[1][1] + 11];
    const c = [p[2][0] - 1, p[2][1] - 14];
    const d = [p[3][0] + 6, p[3][1]];
    const right = pt => [pt[0] + width, pt[1]];
    return 'M' + pos(a) + 'C' + three([a, b, c, d]) + 'L' + pos(right(d)) +
      'C' + three([d, right(c), right(b), right(a)]) + 'Z';
  }

  const left = side(start);
  const right = side(end);
  const mid = (start + end) / 2;
  const outline = 'M' + pos(left[0]) + 'Q' + real(mid) + ' -69 ' + pos(right[0]) +
    'C' + three(right) + 'Q' + real(mid) + ' 66 ' + pos(left[3]) +
    'C' + three(left.slice().reverse()) + 'Z';
  const rails = 'M' + pos(left[0]) + 'C' + three(left) +
    'M' + pos(right[0]) + 'C' + three(right);
  let stripes = '';
  let twins = '';
  for (let x = end - 41; x >= start - 22; x -= spacing) {
    stripes += stripe(x - 6.9, 13.8);
    if (ink.twins) twins += stripe(x - 15.9, 3.8);
  }
  const sweater =
    '<defs><linearGradient id="spun" x1="0" y1="-84" x2="0" y2="79" gradientUnits="userSpaceOnUse">' +
    '<stop offset="0" stop-color="#fff" stop-opacity=".085"/>' +
    '<stop offset=".14" stop-color="#fff" stop-opacity="0"/>' +
    '<stop offset=".67" stop-color="' + ink.deep + '" stop-opacity="0"/>' +
    '<stop offset="1" stop-color="' + ink.deep + '" stop-opacity=".21"/></linearGradient>' +
    '<clipPath id="jersey"><path d="' + outline + '"/></clipPath></defs>' +
    '<path fill="' + ink.base + '" d="' + outline + '"/>' +
    '<g clip-path="url(#jersey)">' +
    '<path fill="' + ink.stripe + '" d="' + stripes + '"/>' +
    (twins ? '<path fill="' + ink.accent + '" d="' + twins + '"/>' : '') +
    '<rect x="-24" y="-135" width="' + real(length + 64) + '" height="270" fill="url(#spun)"/>' +
    '<g fill="none" stroke="' + ink.deep + '" stroke-linecap="round">' +
    '<path stroke-width="34" stroke-opacity=".11" d="' + rails + '"/>' +
    '<path stroke-width="27" stroke-opacity=".09" d="' + rails + '"/></g></g>';
  return {
    size, spacing, ink, shift, length, origin, sweater,
    view: '0 0 ' + size + ' ' + MISO_HEIGHT,
    root: 'translate(' + real(origin) + ' 404) scale(' + MISO_Z + ')',
    front: moveBy(shift),
    center: real(length / 2 + 6),
    radius: real(.52 * length + 104),
    label: 'Miso in ' + ink.name + ', ' + size + ' px wide with ' + spacing + ' px stripe spacing'
  };
}

function misoVector(p) {
  return '<svg xmlns="http://www.w3.org/2000/svg" width="' + p.size + '" height="' + MISO_HEIGHT +
    '" viewBox="' + p.view + '" role="img" aria-labelledby="pictureTitle">' +
    '<title id="pictureTitle">' + p.label + '</title>' +
    '<desc>Miso the dachshund, drawn for Sunday Fetch in Wefto.</desc>' +
    '<g transform="' + p.root + '">' +
    '<ellipse id="ground" cx="' + p.center + '" cy="5" rx="' + p.radius +
    '" ry="10" fill="#663827" fill-opacity=".078"/>' +
    MISO.rear + '<g id="chest" transform="' + p.front + '">' + MISO.front + '</g>' +
    '<g transform="translate(0 -144)"><g id="pullover">' + p.sweater + '</g>' +
    '<g id="leftCuff">' + tone(MISO.backCuff, p.ink) + '</g>' +
    '<g id="rightCuff" transform="' + p.front + '">' + tone(MISO.foreCuff, p.ink) + '</g></g>' +
    '<g id="muzzle" transform="' + p.front + '">' + tone(MISO.face, p.ink) + '</g></g></svg>';
}
