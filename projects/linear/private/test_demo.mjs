/* Check the actual replay under Node without launching a browser or touching the desktop. */
import assert from "node:assert/strict";
import fs from "node:fs/promises";
import { replay } from "../demo/replay.js";
import { line2 } from "../demo/route.js";
const trip = replay(line2);
assert.equal(trip.sample(0).stop, "West End");
assert.equal(trip.sample(3550).stop, "Harbor");
assert.equal(trip.sample(6840).stop, null);
assert.equal(trip.sample(6934).stop, "Pier 8");
const icons = new Map();
const element = id => {
  if (!icons.has(id)) icons.set(id, { id, setAttribute: function(k,v) {this[k]=v} });
  return icons.get(id);
};
element("train").children = [element("rear"), element("coach"), element("lead")];
globalThis.document = {getElementById: element};
globalThis.matchMedia = () => ({ matches:false });
globalThis.fetch = async path => ({ json: async () => JSON.parse(await fs.readFile(new URL("../demo/"+path,import.meta.url))) });
let step;
globalThis.requestAnimationFrame = f => {step = f};
await import("../demo/run.js");
assert.equal(element("base").href, "./local.png");
for(const asset of ["rear.png","coach.png","lead.png","local.png","direct.png"]) {
  const b = await fs.readFile(new URL("../demo/"+asset,import.meta.url));
  assert.equal(b.toString("hex",0,8),"89504e470d0a1a0a");
}
const zero=performance.now();
for(let i=0;i<580;i++) {
  step(zero+i*1000/60);
  for(const name of ["lead","coach","rear"]) {
    assert.ok(/^translate\([-.\d]+ [-.\d]+\) rotate\([-.\d]+\)/.test(element(name).transform),element(name).transform);
  }
  if(i===237) {
    const [x,y]=element("coach").transform.split(")")[0].slice(10).split(" ").map(Number);
    assert.ok(Math.abs(x)<.65 && Math.abs(y-35)<.1,"not stationary at Harbor");
  }
}
process.stdout.write("Measured the replay through the three stops and loop in a headless DOM harness.\n");
