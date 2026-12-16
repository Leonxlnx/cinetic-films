/* Optional projection test for the editorial inserts. Run after the type
   manifest. This is a geometric envelope, including edges hidden by nearer
   layers. Compare the selected frames with the native images before changing
   motion. No external modules, network calls or render APIs are needed. */
import fs from 'node:fs'
const root=new URL('../',import.meta.url)
const read=file=>fs.readFileSync(new URL(file,root),'utf8').replaceAll('\r','')
const titleBoxes=JSON.parse(read('cache/type.json')).boxes
const camera=read('camera.py')
const triples=name=>Array.from(camera.split(name+'=(')[1].split(/\)\s*def /)[0].matchAll(/\((-?[\d.]+),\s*([\d.]+),\s*([\d.]+)/g),m=>m.slice(1).map(Number))
const timing=triples('TIMING')
const dense=triples('DENSE')
function taps(f){
 let beat=(f/60-.041)*85/60,slot=timing.findLast(([start])=>start<=beat)
 let interval=dense.find(([l,r])=>f>=l&&f<r)
 const s=u=>u*u*(3-2*u), ramp=(f,a,b)=>s(Math.min(1,Math.max(0,(f-a)/(b-a))))
 const shutter=slot[2]+(.982-slot[2])*ramp(f,138,148)*ramp(f,175,160)
 return [slot[1], Math.max(slot[1],interval?.[2]??0),shutter]
}
const kit=()=>{
const {abs,min,max,sin,cos,PI:pi,sqrt,hypot,floor,exp,log}=Math
let fps=60,F=b=>Math.round((.041+b*60/85)*fps),T=f=>(f/fps-.041)*85/60,clamp=x=>max(0,min(1,x)),ease=(t,a,b)=>{let x=clamp((t-a)/(b-a));return x*x*x*(10+x*(6*x-15))},soft=(t,a,b)=>{let x=clamp((t-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,x)=>a+(b-a)*x,pulse=(t,c,s)=>exp(-Math.pow((t-c)/s,2)),rot=([x,y],a)=>[x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)],plus=([x,y],[a,b])=>[x+a,y+b],mul=([x,y],a)=>[x*a,y*a],lerp=([x,y],[a,b],u)=>[mix(x,a,u),mix(y,b,u)]
let lines=(path,steps=32)=>{
 let points=[]
 for(let i=1;i<path.length;i++)for(let j=0;j<steps;j++)points.push(lerp(path[i-1],path[i],j/(steps-1)))
 return points
}
let rect=(w,h,r)=>{
 let points=[]
 for(let i=0;i<4;i++){let sx=(i===0||i===3)?1:-1,sy=i<2?1:-1
 for(let j=0;j<=12;j++){let a=pi*.5*(i+j/12);points.push([sx*(w-r)+r*cos(a),sy*(h-r)+r*sin(a)])}
 let beg=points.at(-1),end=i===3?points[0]:(i===0||i===2?[-beg[0],beg[1]]:[beg[0],-beg[1]])
 for(let j=1;j<28;j++)points.push(lerp(beg,end,j/28))
 }
 return points
}
let stats=(app,a,b)=>{
 let out=[]
 for(let f=F(a);f<=F(b);f++){
  let [n,denser,width]=taps(f)
  let t=T(f),s=app(t),prev=app(T(f-.5*width)),next=app(T(f+.5*width)),mx=0,peak=[]
  for(let i=1;i<s.length-1;i++){
   let point=s[i],near=s[i-1],far=s[i+1]
   if(!point||!near||!far||!prev[i]||!next[i]||abs(point[0])>962||abs(point[1])>542)continue
   let dx=far[0]-near[0],dy=far[1]-near[1],size=hypot(dx,dy)
   if(size<1e-6)continue
   let vx=next[i][0]-prev[i][0],vy=next[i][1]-prev[i][1],normal=abs(vx*dy-vy*dx)/size;
   if(normal>mx){mx=normal;peak=point}
  }
  out.push({f,t:+t.toFixed(3),distance:+mx.toFixed(3),old:+(mx/n).toFixed(2),revised:+(mx/denser).toFixed(2),peak:peak.map(Math.round)})
 }
 return out
}
let root=t=>{
 let a=ease(t,22.46,24.81),z=mix(6.97,2.09,a),on=ease(t,22.058,22.537),arc=ease(t,22.423,23.682)
 let cx=mix(0,max(25,min(279,867/z-118)),soft(t,22.13,22.871)),r=10+73*sin(pi*arc),w=111.664*on+619*arc*arc,h=37*soft(on,0,.13)+341*arc*arc
 return rect(w,h,min(h,r)).map(p=>mul(plus(p,[158*arc-111.664*(1-on)-cx,0]),z))
}
let iris=t=>{
 let click=ease(t,27.428,28.126),sweep=ease(t,27.93,29.845),x=mix(506.7,617.6,ease(t,27.44,27.944))
 x=mix(x,629.4,ease(t,27.936,28.15));x=mix(x,748.6,sweep)
 let z=mix(6.97,36,click);z=mix(z,8.85,ease(t,28.05,29.546))
 let fade=ease(t,27.69,28.185),ret=abs((x-612.696)*z),radius=mix(1.37*z,hypot(960+ret,540)+7*z+52,fade)
 let pts=[];
 for(let i=0;i<=256;i++){
 let a=i/256*pi*2,n=[cos(a),sin(a)],c=[[4.3,5.7],[-5,0],[4.3,-5.7]].sort((u,v)=>n[0]*(v[0]-u[0])+n[1]*(v[1]-u[1]))[0]
 pts.push(plus(mul([612.696-x+c[0],c[1]],z),mul(n,radius)))
 }
 return pts
}
let gate=t=>{
 let out=[]
 for(let k=0;k<3;k++){
  let d=k*.072,z=4.26,o=ease(t,9.64+d,10.64+d),f=ease(t,10.36+d,11.27+d),roll=o*pi*.5;
  let p=lerp(plus([mix(-508,0,o),0],rot([208*(k-1)*(1+.84*o),0],roll)),[(30.-198.5)*z,(239.+42.*k-218.)*z],f);
  let u=mix(mix(88,217,o),7.1*z,f),v=mix(mix(294,1520,o),10*z,f),r=mix(mix(72,0,o),.4*z,f)
  out.push(null,...rect(u,v,r).map(q=>plus(p,rot(q,roll))))
 }
 return out
}
let launch=t=>{
 let c=ease(t,17.,18.43),e=ease(t,18.22,19.27),f=ease(t,18.,19.17)
 let z=mix(mix(7.716,2.1,c),4.27,e),x=mix(mix(1063.5,1207,c),1445,f),y=mix(mix(520.,518.,c),553.5,f)
 let a=mul([1025.486-x,520-y],z),b=mul([1281-x,560-y],z)
 return {a,b,z,za:z*15.3*1.35*.25,zb:z*20.5*.25}
}
let aperture=t=>{
 let on=ease(t,16.731,17.503),off=ease(t,18.121,19.273),turn=pi*(on-off),{a,b,z,za,zb}=launch(t)
 let shift=lerp(lerp(a,[0,0],on),b,off),scaleX=mix(mix(za,962,on),zb,off),scale=mix(mix(za,867,on),zb,off);
 let angle=.88*sin(1.38*turn+.4)*sin(turn),h=i=>[i-1.5,.155*(1.-2*(i%2))]
 let upper=[0,1,2,3].map(i=>plus(h(i),[0,-1.39])),lower=[3,2,1,0].map(i=>plus(h(i),[0,1.39]))
 return lines([...upper,...lower,upper[0]]).map(v=>plus(shift,rot([v[0]*scaleX,v[1]*scale],angle)))
}
let fold=(t,n=0)=>{
 let {a,b,z,za,zb}=launch(t),flight=clamp((t-16.76)/2.62),turn=pi*flight,d=n*.196,on=ease(t,16.734+d,17.81+d),off=ease(t,17.998+d,19.18+d)
 let h=clamp(on-off),theta=turn-n*.305,tilt=h*(.84*sin(theta*2)+.07*cos(theta*5)),depth=h*(.21+.865*cos(theta*3)),spin=h*(1.106*cos(theta+.31)+n*.73),reach=367.+sin(theta*3.)*63.
 let scale=mix(mix(za,zb,off),reach,h**1.66)*(1.-n*.26*h),pivot=plus(lerp(lerp(a,[52,-36],on),b,off),mul([444*sin(4.7*theta),-728*cos(3*theta+.47)],n*h))
 let node=(i,sgn)=>{let high=i%2-.5,x=i-1.5,z=high*depth+x*tilt,y=-high*.312+z*.66,w=1/max(.56,1.-z*.081*h);return plus(pivot,rot(mul([x,y+sgn*1.39],scale*w),spin))}
 let top=[0,1,2,3].map(i=>node(i,-1)),bottom=[0,1,2,3].map(i=>node(i,1))
 let points=lines(top);
 for(let i=0;i<4;i++)points.push(null,...lines([top[i],bottom[i]]))
 points.push(null,...lines(bottom))
 return points
}
let boxes=titleBoxes
let exit=t=>{
 let a=ease(t,54.294,55.32),b=ease(t,54.28,55.29),z=.964*1.052*.949,pts=[]
 for(let i of [0,1,4,5]){
 let hand=i<2?1:-1, [x,y,w,h]=boxes[i].map(u=>u/1.615)
 pts.push(null,...lines([[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]]).map(([X,Y])=>{
 let A=hand*b*.103*z,B=hand*b*b*.68*z,U=z*(X-hand*b*1092),V=z*(Y/(1+.26*a)-hand*b*296)
 let ox=(U-V*A)/(1+A*B),oy=V+B*ox;return [ox,oy]
 }))
 }
 return pts
}
return {stats,root,iris,gate,aperture,fold,exit,launch,F,T,mix,rot,plus,mul,rect,ease,pulse,clamp,lerp,lines}
}
const shutters=(t,z)=>{
let {ease,mix,rot,plus,mul,clamp,lerp,lines}=z,{sin,cos,sqrt,max,min,abs,PI}=Math;
let align=ease(t,45.277,46.585),spin=ease(t,44.121,45.149),coil=ease(t,44.105,45.9),orbit=spin*(1-align),zoom=1+.82*ease(t,45.16,46.423);
let pts=[]
for(let j of [0,1]){
 let sign=j*2-1,k=j?4.83:5.56,center=mix(j?151:-264,0,spin),span=mix(k*(j?130:91),1340,spin)
 for(let i=0;i<31;i++){
 let P=(u,v)=>{
  let w=.5,d=.5;
  for(let n=0;n<3;n++){
   let x=2*(i+.5+u*w)/31-1,y=clamp((t-(.216-.023*sign)*x*sign-44.028-j*.169)/.693);d=y*y*(3-2*y);
   w=(.5-.042*d)*max(abs(cos(d*PI)),.026)
  }
  let x=center+span*(2*(i+.5+u*w)/31-1),angle=x*(.00334-.00211*align)-2.84+coil*5.79
  let spine=mix(j?186:-218,sign*sin(angle)*177,spin)*(1-align)
  let h=mix(mix(k*54,(202+align*176)*(.105+.893*sqrt(cos(angle)**2+.014)),spin),374,align)
  let y=spine+v*h*.89;
  let focus=1/(1-orbit*(x*.0004337-y*.000158));
  return d<.50?null:rot(mul([x,y],zoom*focus),-.452*orbit)
 }
 for(let side of [-1,1]){
  pts.push(null)
  for(let k=0;k<=8;k++)pts.push(P(side,-.95+k*.2375))
  pts.push(null)
  for(let k=0;k<=6;k++)pts.push(P(-.78+k*.26,side))
 }
 }
}
return pts
}
// The outer letters travel farther as the layers turn. Project the four
// corners and eight interior points of each of the six glyph boxes through
// their full affine transform. This is a geometric envelope, not a measure
// of the contrast of partly occluded lines. See the 2043 exposure detail.
const leaf=(f,i,dir)=>{
let {sin,cos,min,max,exp,log}=Math
let t=(f/60-.041)*85/60,clamp=x=>max(0,min(1,x)),soft=(a,b,t)=>{let x=clamp((t-a)/(b-a));return x*x*(3-2*x)},ease=(a,b,t)=>{let x=clamp((t-a)/(b-a));return x*x*x*(10+x*(6*x-15))},pulse=(c,w)=>exp(-Math.pow((t-c)/w,2)),mix=(x,y,k)=>x+(y-x)*k
let start=ease(47.635,48.575,t),stop=ease(51.247,53.991,t),place=soft(47.704,48.206,t)*soft(54.055,53.634,t)
let spread=(start-stop)*(.85+.062*sin(4.36*t)+.113*pulse(48.58,.34))
let lens=exp(mix(log(24),log(.964),ease(46.64,48.091,t)))*(1-.058*pulse(48.033,.207)+.052*start)*(1-.051*soft(51.75,54.2,t))
let anchor=1-ease(47.265,47.958,t),beta=sin((t-47.83)*3.11)*.047*place
let twist=1.03+.292*sin(2.31*t+.3),roll=.72+.242*cos(2.121*t)
let u=i/27,offset=.013+.0027*sin(6.51*t),depth=spread*(u*(.68+u*.36)+offset)
let turn=depth*depth*twist*dir,growth=1+depth*roll*.4,ct=growth*cos(turn),st=growth*sin(turn),cb=lens*cos(beta),sb=lens*sin(beta)
let X=depth*dir*440,Y=depth*dir*(594+sin(depth*4)*102),B=depth*depth*roll,skew=.02*soft(0,.14,spread)
let weight=Math.pow(1-u,.55)*(.22+.78*(sin(7*u-spread*3+.84*sin(4.62*t))*.28+.73))*place
let F=(x,y)=>{
 let a=x-B*.31*y,b=y-B*.67*a;
 let c=(a+X)*ct-(b+Y)*st,d=(a+X)*st+(b+Y)*ct-skew*c;
 c-=anchor*126;d+=anchor*24
 return [c*cb-d*sb,c*sb+d*cb]
}
return {F,weight,depth,spread,lens}
}
const leafSamples=(lo=2022,hi=2296)=>{
let lim=leaf,boxes=titleBoxes,out=[]
let ps=[];for(let box of boxes){let [x,y,w,h]=box.map(v=>v/1.615);for(let a of [0,.333,.666,1])for(let b of [0,.5,1])ps.push([x+a*w,y+b*h])}
for(let f=lo;f<=hi;f++){
 let [,n,w]=taps(f)
 let mx=0,wm=0,visible=0,peak={},main={}
 for(let z=0;z<54;z++){
  let i=z%27,j=z<27?-1:1,mid=lim(f,i,j),p=lim(f-w*.5,i,j).F,r=lim(f+w*.5,i,j).F
  if(mid.weight<.03)continue
  for(let k=0;k<ps.length;k++){
   let x=ps[k][0],y=ps[k][1],[a,b]=mid.F(x,y)
   if(Math.abs(a)>970||Math.abs(b)>550)continue
   let [u,v]=p(x,y),[g,h]=r(x,y),speed=Math.hypot(g-u,h-v),gap=speed/n
   if(gap>mx){mx=gap;peak={i,j,k,x:Math.round(a),y:Math.round(b),weight:+mid.weight.toFixed(2)}}
   if(gap*mid.weight>wm){wm=gap*mid.weight;main={i,j,k,x:Math.round(a),y:Math.round(b),weight:+mid.weight.toFixed(2)}}
   if(mid.weight>.23)visible=Math.max(visible,gap)
  }
 }
 out.push({f,n,mx:+mx.toFixed(3),wm:+wm.toFixed(3),visible:+visible.toFixed(3),peak,main})
}
return out}
const k=kit()
let rows={}
for(let [name,a,b] of [
 ['root',22.08,23.62],['iris',27.68,28.19],
 ['gate',9.64,11.36],['aperture',16.738,19.272],
 ['fold',16.729,19.272],['exit',54.29,55.31]
])rows[name]=k.stats(k[name],a,b)
for(let n of [.3,.7,1])rows['fold '+n]=k.stats(t=>k.fold(t,n),16.729,19.272)
rows.shutters=k.stats(t=>shutters(t,k),44.13,46.59)
for(const [name,pts] of Object.entries(rows)){
 let ordered=pts.slice().sort((a,b)=>b.old-a.old),peak=ordered[0]
 console.log(name,peak.f,peak.distance,'pixels',peak.old,'to',peak.revised)
}
rows.leaves=leafSamples()
let peak=rows.leaves.slice().sort((a,b)=>b.visible-a.visible)[0]
console.log('Layers over .23 weight',peak.f,peak.visible,'pixels per sample')
fs.writeFileSync(new URL('cache/contours.json',root),JSON.stringify(rows,null,2))

