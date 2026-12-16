#version 430
// A movable, off-axis telephoto view. Dimensions are multiples of a ball radius.
// World y points up. The white tape sits above a sagging plane of woven twine.
uniform vec3 eye;
uniform mat3 basis;
uniform vec3 center;
uniform vec2 squish;
uniform vec3 sun;
uniform vec3 pigment;
uniform vec3 edge;
uniform vec2 optic;
uniform float lens;
uniform float hard;
uniform float net;
uniform sampler2D textile;
in vec2 uv;
out vec4 outColor;
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
vec4 sampleD(vec2 p,float f,vec2 dx,vec2 dy) {
    return (textureGrad(textile,p*f,dx*f,dy*f)-.50196)*6.;
}
float netHeight(float x){
    return 27.28+.000190*x*x;
}
float thread(float a,float width,float aa){
    float d=abs(fract(a+.5)-.5);
    return mix(1.-smoothstep(width-aa,width+aa,d),2.*width,smoothstep(.22,.6,aa));
}
float textileShadow(vec3 p,float aa){
    float u=netHeight(p.x);
    float h=u-p.y;
    float tape=1.-smoothstep(2.-aa,2.+aa,h);
    float strap=1.-smoothstep(.79-aa,.79+aa,abs(p.x));
    float post=1.-smoothstep(.84-aa,.84+aa,abs(abs(p.x)-164.));
    float x=p.x*.821;
    float y=(h-1.92)*.821+.037*sin(x*.103);
    float vert=thread(x,.034,aa);
    float horz=thread(y,.038,aa);
    float knot=thread(x,.068,aa)*thread(y,.068,aa);
    float r=max(max(tape,strap),post);
    float a=max(max(max(vert,horz),knot),r);
    a*=smoothstep(-aa,aa,h)*(1.-smoothstep(164.8-aa,164.8+aa,abs(p.x)))*smoothstep(-aa,aa,p.y);
    return a;
}
float seam(float x,float y,float aa){
    // One lockstitch, with a depression at each needle puncture.
    float along=fract(x/.193)-.5;
    float across=abs(y+.004*sin(along*6.2832));
    float body=1.-smoothstep(.010-aa,.012+aa,across);
    float bevel=1.-smoothstep(.016-aa,.026+aa,across);
    float thread=1.-smoothstep(.311,.442,abs(along));
    float hole=exp(-sq((abs(along)-.46)*15.)-sq(across*37.));
    return (.113*body*thread-.099*bevel-.281*hole)*(1.-smoothstep(.019,.059,aa));
}
vec3 braided(float d,float s,float aa,bool vertical){
    float section=clamp(d/.037,-1.,1.);
    float z=sqrt(max(.0,1.-section*section));
    vec3 n=vertical?vec3(section,0.,z):vec3(0.,-section,z);
    float strand=cos(s*72.-asin(section)*3.)*(1.-smoothstep(.012,.036,aa));
    float k=max(0.,dot(n,sun));
    vec3 halfVector=normalize(sun+vec3(0.,.42,.9));
    float highlight=pow(max(0.,dot(n,halfVector)),17.);
    float fresnel=pow(1.-z,2.);
    return vec3(.035,.045,.086)+(.019*strand+.067*k+.086*highlight+.041*fresnel)*vec3(.86,.95,1.);
}
vec4 mesh(vec3 p,vec3 ray,float aa){
    float u=netHeight(p.x);
    float h=u-p.y;
    float x=p.x*.821;
    float y=(h-1.92)*.821+.037*sin(x*.103);
    vec2 knot=floor(vec2(x,y)+.5);
    vec2 gap=vec2(x,y)-knot;
    float parity=mod(knot.x+knot.y,2.);
    float vx=gap.x+.012*sin(4.7*y+2.7*knot.x);
    float vy=gap.y+.009*cos(3.1*x+1.6*knot.y);
    float vert=thread(vx,.034,aa);
    float horz=thread(vy,.037,aa);
    float tie=thread(vx,.067,aa)*thread(vy,.063,aa);
    vec3 warp=braided(vx,y,aa,true);
    vec3 weft=braided(vy,x,aa,false);
    vec3 cord=mix(mix(weft,warp,vert),mix(warp,weft,horz),parity);
    cord*=1.-.33*tie;
    cord+=.072*tie*max(0.,.8-vx*7.+vy*9.);
    float strap=1.-smoothstep(.79-aa,.79+aa,abs(p.x));
    float post=1.-smoothstep(.84-aa,.84+aa,abs(abs(p.x)-164.));
    float h1=h+.012*sin(p.x*3.1)+.003*cos(p.x*8.);
    float tape=1.-smoothstep(2.-aa,2.+aa,h1);
    float netting=max(max(vert,horz),tie);
    float white=max(max(tape,strap),post);
    float a=max(netting,white);
    a*=smoothstep(-aa,aa,h)*(1.-smoothstep(164.8-aa,164.8+aa,abs(p.x)))*smoothstep(-aa,aa,p.y);
    float band=1.-smoothstep(.153-aa,.163+aa,abs(h1-1.847));
    float crease=exp(-sq((h1-1.692)*41.));
    float weave=(cos((p.x-.29*h)*227.)*.033+sin((h+.29*p.x)*211.)*.037)*(1.-smoothstep(.004,.012,aa));
    vec3 fibre=sampleD(vec2(p.x,h),.31,vec2(aa,0.),vec2(0.,aa)).rgb;
    float stitch=seam(p.x,h-.234,aa)+seam(p.x+.09,h-.322,aa)
                +seam(p.x+.057,h1-1.799,aa)+seam(p.x-.02,h1-1.913,aa);
    vec3 fabric=vec3(.941,.932,.889)+.022*fibre.x+.011*fibre.z+weave+stitch;
    fabric+=.023*sin(.41*p.x+2.7*h)+.012*sin(3.6*p.x+.8*h);
    fabric-=vec3(.06,.054,.039)*band+.115*crease;
    fabric-=.074*exp(-sq((h-.14)*16.));
    fabric*=1.-.086*smoothstep(1.86,2.,h1);
    vec3 color=mix(cord,fabric,white);
    // Intersect a circular top cable in a short section of the sagging rim.
    float slope=.00038*p.x;
    vec2 q=vec2(p.y-u+.095,0.);
    vec2 axis=vec2(ray.y-slope*ray.x,ray.z);
    float an=max(dot(axis,axis),.00001);
    float dt=-dot(q,axis)/an;
    float closest=length(q+axis*dt);
    float cable=1.-smoothstep(.094-aa,.096+aa,closest);
    float near=dt-sqrt(max(0.,.095*.095-sq(closest))/an);
    vec2 arc=(q+near*axis)/.095;
    vec3 normal=normalize(vec3(-arc.x*slope,arc.x,arc.y)+vec3(0.,0.,.0001));
    float sheen=max(0.,dot(normal,sun));
    vec3 top=vec3(.756,.747,.708)+.32*sheen+.021*fibre.x+weave;
    cable*=1.-smoothstep(164.8-aa,164.8+aa,abs(p.x));
    color=mix(color,top,cable);
    a=max(a,cable);
    // The real ball interrupts sunlight just before crossing the tape.
    vec3 delta=p-center;
    float range=length(delta-sun*dot(delta,sun));
    float shade=(1.-smoothstep(.52,1.71,range))*smoothstep(0.,1.,-dot(delta,sun));
    color*=1.-vec3(.51,.46,.32)*shade;
    return vec4(color,a);
}
vec3 substrate(vec2 st,vec2 dx,vec2 dy) {
    vec4 micro=sampleD(st,.216,dx,dy);
    vec4 gritty=sampleD(st,.054,dx,dy);
    vec4 cloud=sampleD(st,.0052,dx,dy);
    vec4 variation=sampleD(st,.00063,dx,dy);
    float foot=max(length(dx),length(dy));
    float w=.78;
    float cut=.045*gritty.a+.019*micro.b;
    vec2 p=st+cut;
    float stripe=min(abs(abs(p.x)-122.67),abs(abs(p.x)-163.82));
    float serve=abs(abs(p.y)-191.);
    float mid=max(abs(p.x),abs(p.y)-191.);
    stripe=min(stripe,max(serve,abs(p.x)-122.67));
    stripe=min(stripe,mid);
    stripe=min(stripe,abs(abs(p.y)-355.));
    // At a grazing angle a pixel can cover both edges of a service line.
    // Integrate each edge, then soften the floor beyond the focal plane.
    float distanceFromFocus=length(st-center.xz);
    float footprint=foot*(.56+(1.-net)*2.12*smoothstep(9.,52.,distanceFromFocus));
    float paint=smoothstep(-footprint,footprint,w-stripe)
               -smoothstep(-footprint,footprint,-w-stripe);
    paint*=1.-(1.-net)*smoothstep(36.,98.,distanceFromFocus);
    float outer=smoothstep(164.0-.3*foot,164.4+.3*foot,abs(p.x));
    vec3 base=mix(pigment,edge,outer);
    float tex=.051*micro.b+.023*micro.g+.019*gritty.a+.012*cloud.g+.010*variation.g;
    vec3 light=base+tex*vec3(.86,.95,1.);
    float chips=smoothstep(1.0,2.2,micro.a*gritty.g);
    light=mix(light,vec3(.992,.974,.914)+tex*1.14,paint*(1.-chips*.14));
    float height=center.y;
    vec2 a=st-center.xz;
    float ambient=sq(dot(a,a)*.69);
    float occ=exp(-ambient*.37-1.36*max(0.,height-1.));
    float dent=.34*max(0.,1.-squish.y)*(1.-smoothstep(.0,.13,height-squish.y));
    float rise=squish.y+dent;
    float cap=2.*dent/rise;
    float fill=1.-.75*cap*cap*(1.-cap/3.);
    float side=inversesqrt(rise*fill);
    vec3 shape=vec3(side,rise,side);
    vec3 deformed=vec3(a.x,-height+dent,a.y)/shape;
    vec3 source=normalize(sun/shape);
    float dist=length(deformed-source*dot(deformed,source));
    float blur=.051+.113*height;
    float shade=1.-smoothstep(.99-blur,1.04+blur,dist);
    float fade=smoothstep(1.,6.,height);
    float strength=mix(.75,.49,fade);
    if(net>.0) {
        float t=-st.y/sun.z;
        float m=textileShadow(vec3(st.x,0.,st.y)+sun*t,.08+foot*.75);
        light*=1.-.5*m*smoothstep(-.1,.1,t)*net;
    }
    light*=vec3(1.)-strength*shade*vec3(.99,.96,.78);
    light*=1.-occ*.56;
    // The paint returns a little of the yellow from the unlit underside.
    float bounce=exp(-dot(a,a)*.88-1.42*max(0.,height-squish.y));
    light+=vec3(.046,.054,.001)*bounce*mix(.24,1.,paint);
    float edgeFog=smoothstep(18.,60.,length(st-center.xz));
    light+=edgeFog*vec3(.034,.042,.053);
    return light;
}
void main() {
    vec2 p=uv*vec2(1920.,1080.);
    vec2 q=(p-optic)/lens;
    vec3 dir=basis*vec3(q.x,-q.y,1.);
    float hit=eye.y/max(-dir.y,.002);
    vec2 st=(eye+hit*dir).xz;
    vec2 dx=dFdx(st);vec2 dy=dFdy(st);
    vec3 base=substrate(st,dx,dy);
    float t=-eye.z/(abs(dir.z)<1e-5?.00001:dir.z);
    vec3 np=eye+dir*t;
    float aa=.005+.5*max(length(dFdx(np)),length(dFdy(np)));
    if(net>.0&&t>0.&&t<hit){
        vec4 strand=mesh(np,dir,aa);
        base=mix(base,strand.rgb,strand.a*net);
    }
    float vignette=1.-.065*dot(uv*2.-1.,uv*2.-1.);
    base*=vignette;
    outColor=vec4(clamp(base,0.,1.),1.);
}
