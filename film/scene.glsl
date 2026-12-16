#version 430
in vec2 uv;
out vec4 outColor;
// Set once on any invalid first-pass pixel, before it can spread into the lens pyramid.
layout(std430,binding=0) buffer Diagnostics { uint badPixel; };
uniform vec2 res;
uniform sampler2D dayMap,nightMap,vaporMap;
uniform float time;
uniform vec3 ground;
uniform vec4 globe; // screen x,y,projected radius,distance in earth radii
uniform vec3 axis; // view lon, view lat, roll
uniform vec4 sun; // azimuth, angle to view, city strength, sun flare
uniform vec4 build; // assembly, faulty daylight, wireframe, starfield
uniform vec4 crop;
uniform float corner;
uniform vec4 knob;
uniform vec4 pose;
const float pi=3.14159265359;
const float rad=pi/180.;
const vec3 ink=vec3(.014,.02,.048);
float hash(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float sq(float f){return f*f;}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float rect(vec2 p,vec2 size,float r){
 vec2 q=abs(p)-size+r;
 return min(0.,max(q.x,q.y))+length(max(q,0.))-r;
}
float stars(vec2 p,float scale,float seed){
 vec2 pt=p/scale;
 vec2 id=floor(pt);
 float v=hash(id+seed);
 vec2 center=vec2(hash(id+73.),hash(id-18.))*.86-.43;
 vec2 q=(fract(pt)-.5-center)*scale;
 float zz=pow(v,13.);
 float g=dot(q,q);
 return (.08+.7*zz)*step(.67,v)*(.96*exp(-g/(.3+.67*zz))+.035*zz*exp(-g*.044));
}
vec3 sky(vec2 p){
 vec2 a=rot(-.003*time)*(p-vec2(960,540))+vec2(7.5*time,1000.);
 float s=stars(a,35.,21.)+.6*stars(a,19.,61.)+.25*stars(a,10.,11.);
 return ink+vec3(.59,.76,1.)*s*build.w+vec3(.006,.009,.019)*smoothstep(-.4,.62,p.x/1920.);
}
vec3 env(vec3 n){
 n.xy=rot(axis.z*rad)*n.xy;
 n.yz=rot(-axis.y*rad)*n.yz;
 n.zx=rot(axis.x*rad)*n.zx;
 return n;
}
vec2 coord(vec3 n){
 return vec2(atan(n.x,n.z)*(.5/pi)+.5,.5-asin(clamp(n.y,-1.,1.))/pi);
}
vec3 city(vec2 m,float lod){
 vec3 a=textureLod(nightMap,m,lod).rgb;
 float l=max(0.,a.r-.065-.29*max(0.,a.b-a.r));
 return l*vec3(2.28,1.22,.44)+max(0.,l-.42)*vec3(.1,.33,.79);
}
float lineGrid(vec2 st,vec2 times,float width){
 vec2 d=max(fwidth(st*times),vec2(.0001));
 vec2 k=abs(fract(st*times+.5)-.5)/d;
 return max((1.-smoothstep(width-.46,width+.54,k.x))*(1.-smoothstep(.2,.6,d.x)),
            (1.-smoothstep(width-.46,width+.54,k.y))*(1.-smoothstep(.2,.6,d.y)));
}
vec3 planet(vec2 p){
 vec2 v=(p-globe.xy)*vec2(1.,-1.)/globe.z;
 float r=length(v),d=globe.w, h=sqrt(max(d*d-1.,.001));
 vec3 dir=normalize(vec3(v,-h));
 vec3 o=vec3(0,0,d);
 float t=-d*dir.z;
 vec3 n=normalize(o+dir*(t-sqrt(max(0.,t*t+1.-d*d))));
 vec3 w=env(n);
 vec2 m=coord(w);
 vec3 sunDir=vec3(cos(rad*sun.x)*sin(rad*sun.y),sin(rad*sun.x)*sin(rad*sun.y),cos(rad*sun.y));
 float lum=dot(n,sunDir);
 // A one-ulp overshoot near the view axis poisons fractional powers and the entire bloom pyramid.
 float facing=clamp(dot(n,-dir),0.,1.);
 float edge=1.-facing;
 float twilight=smoothstep(-.18,.24,lum);
 float range=(1.-r)*globe.z;
 float aa=1920./res.x;
 float vis=smoothstep(-.6*aa,.6*aa,range);
 float ld=length(vec2(dFdx(m.y),dFdy(m.y)));
 float lod=max(0.,log2(max(.0000001,ld)*6700.)-.53);
 float rim=smoothstep(-.24,.39,lum);
 float li=clamp(.05+.95*rim,0.,1.);
 vec3 skyCol=sky(p);
 float q=abs(range)/clamp(globe.z,210.,2000.);
 float halo=exp(-q*112.)*.81+exp(-q*25.)*.29+exp(-q*6.)*.11;
 vec3 blue=vec3(.065,.4,1.);
 vec3 haze=halo*mix(vec3(.021,.069,.17),blue*1.52,li);
 skyCol+=haze;
 // A 3D geodesic modelling view. A moving great circle exposes the photographic material.
 float reveal=build.x;
 float sweep=dot(n,normalize(vec3(.85,.46,.05)))-(reveal*2.35-1.18);
 float mesh=build.z*(1.-smoothstep(-.12,.03,-sweep));
 vec3 geo=vec3(.014,.045,.134);
 if(build.z>0.){
    vec2 grid=vec2(m.x,m.y*.5);
    float major=lineGrid(grid,vec2(24),.83);
    float minor=lineGrid(grid,vec2(120),.45);
    float pts=pow(max(0.,cos(grid.x*2.*pi*48.)*cos(grid.y*2.*pi*48.)),24.);
    vec2 back=coord(env(normalize(o+dir*(t+sqrt(max(0.,t*t+1.-d*d))))));
    float rear=lineGrid(back,vec2(24,12),.55);
    float field=smoothstep(-.05,.14,sweep);
    geo+=vec3(.19,.57,1.25)*(.64*major+.28*minor+.19*rear+.44*pts+.59*pow(edge,3.))
        *(.62+.38*smoothstep(-.5,.5,n.y));
    geo+=vec3(.055,.175,.42)*(1.-facing);
    geo+=blue*exp(-abs(sweep)*14.);
    geo+=vec3(.38,.66,1.)*exp(-abs(sweep)*150.);
 }
 vec3 body=geo;
 if(range>-2.*aa && mesh<.999){
    vec2 dx=dFdx(m),dy=dFdy(m);
    dx.x-=round(dx.x);dy.x-=round(dy.x);
    vec3 surface=textureGrad(dayMap,m,dx*.66,dy*.66).rgb;
    float sea=1.-smoothstep(.03,.128,max(surface.r,surface.g));
    vec3 earth=surface*vec3(.64,.74,.84)+vec3(.015,.021,.027);
    earth=mix(earth,vec3(.011,.075,.156)+vec3(.035,.12,.17)*facing,sea);
    vec3 cloudNormal=normalize(o+dir*(t-sqrt(max(0.,t*t+1.00295-d*d))));
    vec2 cm=coord(env(cloudNormal))+vec2(.00014*time,.0);
    float cloud=textureGrad(vaporMap,cm,dx*.63,dy*.63).r;
    float shadow=textureGrad(vaporMap,m+vec2(.00014*time,.0)+.00064*sunDir.xy*vec2(1.,-1.),dx,dy).r;
    float relief=cloud-textureLod(vaporMap,cm+vec2(-.00024,.00015),lod).r;
    float glint=pow(max(0.,dot(reflect(dir,n),sunDir)),63.);
    vec3 sunspot=vec3(1.,.9,.71)*glint*sea*1.4;
    float light=sqrt(max(0.,lum+.067));
    vec3 day=(earth*(1.-shadow*.6)+sunspot)*(.26+.92*light);
    vec3 cloudColor=mix(vec3(.25,.36,.52),vec3(.96,.986,1.),smoothstep(-.06,.5,lum));
    day=mix(day,cloudColor*(.38+.77*light),clamp(pow(cloud,.88)*1.24,0.,1.));
    day+=vec3(.47,.53,.57)*relief;
    day=day*mix(vec3(.76,.38,.32),vec3(1.),smoothstep(-.09,.21,lum));
    vec3 night=vec3(.009,.017,.041)+earth*vec3(.035,.047,.09)+cloud*vec3(.041,.058,.103);
    night+=blue*.018*pow(edge,2.);
    vec3 lights=city(m,lod)*1.13+city(m,lod+1.9)*.5+city(m,lod+3.4)*.33;
    float shade=1.-smoothstep(-.26,.025,lum);
    lights=lights/(1.+lights*vec3(.17,.17,.22));
    float mask=mix(shade,1.-shade,build.y);
    body=mix(night,day,twilight)+lights*sun.z*mask*(1.-cloud*.42);
    body+=vec3(.044,.27,.68)*(pow(edge,2.1)*.84+.083)*smoothstep(-.26,.19,lum);
    body+=vec3(.25,.52,.9)*exp(-abs(lum)*9.)*.13;
    body+=vec3(.28,.65,1.)*pow(edge,8.)*(.126+1.3*li);
    body=mix(body,geo,mesh);
 }
 vec3 col=mix(skyCol,body,vis);
 col+=vec3(.17,.5,1.1)*(.13+.8*li)*exp(-q*340.);
 if(sun.w>0.){
   vec2 source=vec2(cos(sun.x*rad),sin(sun.x*rad))*(1.+.017*sun.w-.009);
   vec2 k=(v-source)*globe.z/1080.;
   float dist=length(k);
   vec3 tint=mix(vec3(1.,.64,.35),vec3(.67,.84,1.),smoothstep(.021,.2,dist));
   float beams=pow(max(0.,sin(atan(k.y,k.x)*8.)),16.)*exp(-dist*20.);
   col+=sun.w*tint*(.029/(dist+.008)+beams*.16+exp(-abs(k.y)*135.)*exp(-abs(k.x)*4.)*.43);
   col+=sun.w*vec3(.025,.083,.167)*exp(-length(k+vec2(.19,-.06))*6.);
 }
 return col;
}
#include hardware
#include watch
void main(){
 vec2 p=uv*vec2(1920.,1080.);
 vec3 color=ground;
 if(globe.z>.01){
    float clip=rect(p-crop.xy,crop.zw,corner);
    if(clip<2.){
       color=mix(color,planet(p),1.-smoothstep(-1.,1.,clip));
    }
 }
 if(knob.z>.0){
    vec2 shift=1920./res.x*vec2(.125,.375);
    color=.25*(hardware(p-shift,color)+hardware(p+shift,color)+hardware(p+vec2(-shift.y,shift.x),color)+hardware(p+vec2(shift.y,-shift.x),color));
 }
 if(dial.x>.1)color=clockface(p,color);
 if(any(isnan(color))||any(isinf(color))||any(greaterThan(abs(color),vec3(65504.))))atomicOr(badPixel,1u);
 outColor=vec4(color,1.);
}
