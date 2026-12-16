/* Independent offline smoke tests. No browser, profile or network. */
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const [file, w, gap, color] = process.argv.slice(2);
const documentText = fs.readFileSync(file, 'utf8');
const embedded = /<script>([\s\S]*?)<\/script>/.exec(documentText)[1];
const source = embedded.slice(0, embedded.indexOf('/* Offline controls.'));
const sandbox = vm.createContext({});
new vm.Script(embedded);
vm.runInContext(source + '\nthis.make = placed; this.vector=misoVector;', sandbox);
for (const size of [676, 677, 754, 840, 1031, 1200, 1525, 1584]) {
  for (const pitch of [36, 39, 48, 64, 71, 88]) {
    const p = sandbox.make(size, pitch, 0);
    assert.equal(p.size, size);
    assert.equal(p.spacing, pitch);
    assert.ok(Math.abs(p.origin - 224.279) < .001);
    assert.ok(Math.abs((p.length - 369) * .986 + 840 - size) < .00001);
    assert.ok(!p.sweater.includes('NaN'));
    const bars = /fill="#FFEFD7" d="([^"]+)"/.exec(p.sweater)[1];
    const starts = [...bars.matchAll(/M([.0-9-]+) /g)].map(a => Number(a[1]));
    for (let i = 1; i < starts.length; i++) assert.ok(Math.abs(starts[i - 1] - starts[i] - pitch) < .0001);
  }
  for (const ink of [0, 1, 2, 3, 4]) {
    const sample = sandbox.vector(sandbox.make(size, 48, ink));
    assert.ok(!/NaN|undefined|@[a-z]+@|<script|<image|\bhref=/.test(sample));
    const ids = [...sample.matchAll(/\bid="([^"]+)"/g)].map(v => v[1]);
    assert.equal(ids.length, new Set(ids).size);
    for(const entry of sample.matchAll(/url\(#([^)]+)\)/g)) assert.ok(ids.includes(entry[1]));
  }
}
process.stdout.write(sandbox.vector(sandbox.make(w, gap, color)));
