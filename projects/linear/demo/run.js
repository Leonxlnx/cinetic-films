import { line2 } from "./route.js";
import { replay } from "./replay.js";

const get = id => document.getElementById(id);
const trip = replay(line2);
const status = trip.via ? "local" : "direct";
get("base").setAttribute("href", "./" + status + ".png");
if (!trip.via) {
  get("rim").setAttribute("fill", "#526278");
  get("rim").setAttribute("r", "8.3");
  get("stop").setAttribute("fill", "#8b98aa");
  get("stop").setAttribute("r", "5.9");
  get("name").setAttribute("fill", "#b3c1d2");
}
const chart = await (await fetch("./distances.json")).json();
const { path, stations } = chart[status];
const wheels = [...get("train").children];
const blend = (a,b,t) => a+(b-a)*t;
function onTrack(d) {
  const p = Math.max(0, Math.min(path.length-1.0001, d));
  const i = Math.floor(p);
  return [blend(path[i][0],path[i+1][0],p-i), blend(path[i][1],path[i+1][1],p-i)];
}
function draw(elapsed) {
  const t = elapsed % trip.duration;
  const step = trip.sample(t);
  const d = blend(stations[line2[step.i]], stations[line2[step.next]], step.phase);
  wheels.forEach((car,i) => {
    const [x0,y0] = onTrack(d+(i-1.5)*23.65);
    const [x1,y1] = onTrack(d+(i-.5)*23.65);
    const angle = Math.atan2(y1-y0,x1-x0)*180/Math.PI;
    car.setAttribute("transform", "translate("+(x0+x1)/2+" "+(y0+y1)/2+") rotate("+angle+")");
  });
  get("train").setAttribute("opacity", step.opacity ?? Math.min(1,t/220));
  const p = step.stop === "Harbor" ? Math.min(1,step.approach/1050) : 1;
  get("halo").setAttribute("r", 15 + 51*p);
  get("halo").setAttribute("opacity", (.97-p)*(.97-p));
}
const epoch = performance.now();
function frame(now) {
  draw(now - epoch);
  requestAnimationFrame(frame);
}
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) requestAnimationFrame(frame);
else draw(3710);
