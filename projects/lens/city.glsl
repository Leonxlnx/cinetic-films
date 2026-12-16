// Depth-oriented projection of the approach to Asakusa.
in vec2 st;
out vec4 fragColor;
uniform sampler2D city;
uniform sampler2D lettering;
uniform sampler2D hint;
uniform float clock;
uniform vec2 jitter;
uniform vec2 outputSize;
vec3 plate(vec2 p,float lod){
 vec3 raw=textureLod(city,p,lod).rgb;
 raw=pow(raw,vec3(2.31,2.25,2.23));
 float lum=dot(raw,vec3(.2126,.7152,.0722));
 vec3 base=raw*vec3(.215,.376,.539);
 float wash=smoothstep(.15,.83,lum);
 vec3 result=mix(base,raw*vec3(1.9,.84,.231),wash);
 result+=vec3(.0,.004,.014)+vec3(.032,.132,.187)*pow(max(0.,lum),.56)*(1.-wash*.81);
 result+=pow(smoothstep(.35,1.,lum),3.)*vec3(1.47,.913,.665);
 return result;
}
vec2 drops(vec2 p,float size){
 vec2 cell=p*size;
 vec2 id=floor(cell);
 float seed=hash(id);
 vec2 d=fract(cell)-.5-(rand2(id*.737)-.5)*.23;
 float r=length(d);
 float age=fract(seed*6.+clock*(1.34+.42*seed));
 float h=r-age*.47;
 float swing=smoothstep(.0,.08,age)*(1.-age)*(1.-smoothstep(.325,.415,r));
 float rip=sin(h*113.)*exp(-abs(h)*21.);
 return d/max(.003,r)*rip*swing;
}
vec4 letter(vec2 coord,float progress,float fade,float lod){
 vec3 data=textureLod(lettering,coord,lod).rgb;
 vec2 aa=smoothstep(vec2(.0),vec2(.01),.5-abs(coord-.5));
 float mask=data.r*aa.x*aa.y;
 float born=data.g/max(.001,data.r);
 float alpha=smoothstep(-.032,.032,progress-born);
 float hot=exp(-sq((born-progress+.002)*25.));
 vec3 core=vec3(1.,.254,.075)*(1.2+1.6*data.b);
 core+=vec3(.98,.85,.67)*(.52+.92*smoothstep(.1,.67,data.b));
 core+=hot*vec3(2.8,1.68,.64);
 return vec4(core,mask*alpha*fade);
}
void main(){
 float t=clock;
 vec2 screen=st-jitter*.5;
 // The last o is a window onto the first lantern. Both the occluding
 // lettering and the pleats retain their edges as the camera passes.
 float rush=pow(smoothstep(3.066,3.8,t),1.85);
 float turn=.13*sin(rush*3.141592);
 float zoom=exp2(5.94*rush);
 vec2 counter=vec2(.639,.284);
 vec2 shift=mix(vec2(.5),counter,smoothstep(.0,.68,rush));
 vec2 p=shift+spin((screen-.5)*vec2(1.7778,1.),turn)/vec2(1.7778,1.)/zoom;
 vec2 vanish=vec2(.479,.543);
 float depth=max(0.,max((p.y-.533)*2.1,abs(p.x-.485)*1.18-.092));
 float drive=smoothstep(-.22,3.8,t);
 float z=.95-.11*drive-.054*drive*depth;
 vec2 q=vec2(.473,.507)+(p-vanish)*vec2(.965,.805)*z;
 q.x+=depth*mix(.019,-.032,drive);
 q.y+=depth*mix(-.013,.018,drive);
 float wet=smoothstep(.583,.686,q.y);
 vec2 rays=(q-vec2(.47,.557));
 vec2 road=vec2(rays.x,-.14)/max(.025,rays.y);
 vec2 wake=vec2(0.);
 if(wet>.01){
    wake=drops(road,3.15)+drops(road+vec2(.342,.3),1.85);
    q+=wake*vec2(.0023,.0082)*wet;
 }
 float level=max(.02,log2(float(textureSize(city,0).x)/outputSize.x)-.24);
 vec3 rgb=plate(q,level);
 // Cool vapor rising from the street, warm fixtures at either edge.
 vec2 r=vec2((p.x-.48)*1.18,p.y-.56);
 rgb+=vec3(.014,.046,.078)*exp2(-dot(r,r)*11.);
 rgb*=1.-.38*smoothstep(.28,.92,length(r));
 float chin=1.-smoothstep(.19,.57,p.y);
 rgb*=1.-chin*.51;
 // Hand lettering and its distorted light on the pavement.
 float writing=smoothstep(1.356,2.582,t)*1.071;
 vec2 size=vec2(.515,.515*648./1360.*1.77778)*mix(.91,1.028,drive);
 vec2 center=vec2(.486,.291);
 vec2 gleam=(q-vec2(.618,.317))/vec2(.058,.041);
 rgb*=1.-.895*exp(-dot(gleam,gleam))*smoothstep(1.09,1.82,t);
 vec2 w=p;
 float bounce=wet*step(.6,p.y);
 if(bounce>.0){
    float slope=1.08+max(0.,p.y-.6)*.73;
    float rough=noise(road*vec2(33.,96.)+t*.57)-.5;
    w.y=1.153-p.y+rough*.058+wake.y*.119;
    w.x=.49+(p.x-.49)/slope+rough*.021+wake.x*.027;
 }
 vec2 uv=spin((w-center)/size,-.033)+.5;
 float m=clamp(level+.04-log2(zoom),0.,2.);
 vec4 ink=letter(uv,writing,1.,m+bounce*2.7);
 vec4 glow=letter(uv,writing,1.,m+4.+bounce*1.4);
 if(bounce>.0){
    vec3 shine=(ink.rgb*ink.a*.49+glow.rgb*glow.a*.55)*bounce;
    float roadWet=smoothstep(.019,.28,rgb.r+.1*rgb.b);
    rgb+=shine*vec3(.98,.29,.135)*(.034+.31*roadWet);
 }else{
    if(t>=2.36){
       vec2 eye=(counter-shift)*zoom;
       vec2 lookup=(screen-.5)-spin(eye*vec2(1.7778,1.),-turn)/vec2(1.7778,1.);
       lookup=.5+.485*tanh(lookup*mix(6.,1.4,rush));
       lookup=mix(lookup,screen,smoothstep(.542,.984,rush));
       vec2 a=(p-counter)*vec2(1.7778,1.);
       vec2 j=spin(a,.636)/vec2(.0397,.0718);
       float size=length(j);
       float seed=smoothstep(2.42,3.16,t);
       float opening=mix(.26,.88,smoothstep(2.68,3.441,t));
       float dark=1.-smoothstep(opening*.24,opening,size);
       float strength=mix(.013,1.,seed);
       float sides=smoothstep(.58,.94,rush);
       float hold=mix(dark,1.,sides)*seed;
       vec3 core=texture(hint,lookup).rgb*vec3(1.,.92,.76+.24*rush);
       vec3 edges=vec3(.62,.313,.138)*exp(-17.*size*size)*seed;
       rgb=mix(rgb+edges,core*strength,hold);
    }
    glow.a*=1.-smoothstep(.77,1.,rush);
    ink.a*=1.-smoothstep(.945,1.,rush);
    rgb*=1.-glow.a*.51;
    rgb+=glow.rgb*glow.a*vec3(.064,.014,.006);
    rgb=mix(rgb,ink.rgb,ink.a);
 }
 fragColor=vec4(rgb,0.);
}
