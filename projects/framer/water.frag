#version 430
in vec3 where;
in vec2 uv;
uniform vec3 axis,head,up,eye;
uniform float lens,clock,blend;
uniform vec2 basin,pitch,resolution,shiftClip;
uniform sampler2D currentA,currentB,ink,depthMap,stone,pulp;
uniform sampler2DArray pages;
uniform sampler2D mirror;
uniform int press;
uniform sampler2D mark;
uniform vec3 impact;
out vec4 color;
float bell(float s){return exp(-s*s);}
float sat(float v){return clamp(v,0.,1.);}
vec4 flux(vec2 q){
    return mix(textureLod(currentA,q,0.),textureLod(currentB,q,0.),blend);
}
float stage(vec2 q,float y){
    vec4 cell=flux(q);
    return mix(y,cell.x,smoothstep(.00009,.0014,cell.y));
}
vec2 toScreen(vec3 p){
    vec3 d=p-eye;
    return .5+.5*shiftClip+vec2(dot(d,axis),dot(d,up)*1.7777778)*lens*.5/dot(d,head);
}
float radial(vec2 q){
    float z=texture(depthMap,q).r;
    return .024*65./(65.-z*(65.-.024));
}
vec2 period(vec2 p){return 1.-abs(mod(p,2.)-1.);}
vec3 canyon(vec3 r){
    vec2 p=.5+vec2(r.x*.492,r.z*.761)+where.xz*vec2(.124,.095);
    vec3 c=textureLod(pages,vec3(period(p),6.),2.).rgb;
    float ledge=r.x-.254*r.z+.116*where.x+.226*where.z;
    float sun=bell((ledge-.134+.082*sin(6.6*r.z+1.6*where.z))*17.);
    float broad=bell((ledge+.21)*2.8);
    vec3 sky=vec3(1.,.839,.584)*sun;
    vec3 cool=vec3(.17,.379,.559)*broad;
    return .79*c+sky*1.67+cool*.67;
}
#include "copper.glsl"
vec3 overhead(vec3 surface,vec3 ray,vec3 base,float t,float ndv,vec3 paper){
    float descent=smoothstep(2.087,2.33,t);
    float level=.322+.18*(1.-descent);
    float distance=max(0.,(level-surface.y)/max(.12,ray.y));
    vec2 samplePoint=surface.xz+ray.xz*distance;
    vec2 offset=samplePoint+vec2(.15725,.12834);
    vec2 local=mat2(.9843,.1766,-.1766,.9843)*offset;
    float edge=abs(local.x)-.038;
    float footprint=(1.-smoothstep(-.013,.028,edge))*smoothstep(.32,.888,ray.y);
    float ink=smoothstep(.35,.91,paper.g);
    vec3 r=vec3(ray.x,ray.z,ray.y);
    float band=r.x-.46*r.y+.28*r.z-1.11*local.x+.51*local.y-.667+.366*descent;
    vec3 copper=polishedCopper(r,.88,.0,band,.0,.0);
    float fresnel=.026+.974*pow(1.-ndv,5.);
    float tint=descent*footprint*(.28+fresnel+.41*ink);
    return mix(base,copper,clamp(tint,0.,.77));
}
float caustic(vec2 p,float t){
    vec2 q=mat2(.869,.495,-.495,.869)*p;
    q+=.011*sin(q.yx*52.+vec2(2.013,-2.14)*t);
    vec2 a=sin(q*83.+vec2(-3.62,1.34)*t+vec2(2.1,3.8))*sin(q.yx*39.4+t*3.1);
    float r=sin(q.x*141.+q.y*57.-1.74*t);
    float d=a.x+a.y+r*.41+.122*sin(301.*q.y+5.*t);
    return exp(-d*d*38.);
}
void main(){
    vec4 cell=flux(uv);
    float h=cell.y;
    if(h<.00014)discard;
    if(press!=0){
        vec3 signedInk=textureLod(mark,where.xz*vec2(.5,-.888889)+.5,0.).rgb;
        vec3 rel=vec3(clock)-impact;
        vec3 face=step(vec3(-.004),rel)*(1.-step(vec3(.124),rel));
        if(dot(face,step(vec3(.00028),signedInk))>.5)discard;
    }
    vec3 eyeRay=normalize(eye-where);
    float vel=length(cell.zw);
    vec2 flow=vec2(cell.z,-cell.w);
    vec2 pt=where.xz;
    float east=stage(uv+vec2(pitch.x,0.),cell.x);
    float west=stage(uv-vec2(pitch.x,0.),cell.x);
    float north=stage(uv-vec2(0.,pitch.y),cell.x);
    float south=stage(uv+vec2(0.,pitch.y),cell.x);
    vec2 slope=vec2(east-west,north-south)/(.000001+2.*pitch*basin);
    float roll=length(slope);
    float fall=(east+west+north+south-4.*cell.x)/(pitch.x*basin.x);
    float quiet=smoothstep(1.7,2.4,clock);
    float x=pt.x,z=pt.y;
    vec2 curl=vec2(.081635,.043704)*cos(53.42*x+28.61*z-16.69*clock)
             +vec2(-.02839,.06366)*cos(-29.51*x+66.17*z-18.21*clock)
             +vec2(.080601,-.01206)*cos(143.17*x-21.42*z-26.47*clock);
    float t=clock;
    vec2 wr=vec2(.019,.032)*sin(238.11*x+344.12*z+12.56*t)
         +vec2(.011,-.043)*sin(409.84*x-44.657*z+27.561*t);
    float jitter=.8+.36*sin(3.716*x+7.61*z+1.344*t);
    vec2 longWave=.047*vec2(.747,-.365)*cos(34.15*x-16.66*z-13.53*t)
                 +.031*vec2(-.231,.994)*cos(-17.51*x+72.66*z-19.43*t+1.79);
    vec2 sheet=vec2(.055,-.043)*cos(121.71*x-91.623*z-27.35*t+sin(25.15*x+1.87*t))
              +vec2(-.037,-.047)*cos(-85.996*x-109.49*z-26.32*t+.838);
    vec2 ripples=(curl*.727+wr*.61+longWave+sheet)*(.468+.457*vel)*jitter*smoothstep(.0,.018,h);
    if(press!=0){
        vec2 shift=vec2(.04,-.029);
        vec2 turbulence=vec2(texture(stone,pt*.184+shift*t).g,texture(stone,pt*.268-shift*t).g)-.5;
        float expand=smoothstep(.0,.053,h);
        ripples+=turbulence*.123*expand;
    }
    vec2 n=slope/(1.+roll*.982)+ripples;
    vec3 N=normalize(vec3(-n.x,1.,-n.y));
    float ndv=max(.0,dot(N,eyeRay));
    vec3 refraction=refract(-eyeRay,N,.752);
    vec3 reflection=reflect(-eyeRay,N);
    vec3 bent=where+refraction*(h/max(.17,-refraction.y));
    vec2 hit=toScreen(bent);
    vec2 screen=gl_FragCoord.xy/resolution;
    float below=radial(hit)-dot(where-eye,head);
    float valid=smoothstep(-.007,.002,below);
    hit=mix(screen,hit,valid);
    vec3 under=texture(ink,hit).rgb;
    vec3 environ=canyon(reflection);
    if(press!=0)environ=mix(environ,vec3(.87,.41,.243),.54);
    vec3 absorb=exp(-h*vec3(8.63,6.17,4.14));
    vec3 lake=vec3(.028,.115,.143);
    vec3 bed=mix(lake,under,absorb);
    float cb=caustic(bent.xz+.08*n,t)*smoothstep(.006,.078,h);
    bed*=1.+.42*cb;
    vec3 sun=normalize(vec3(-.187+.23*smoothstep(1.48,2.38,t),.983,.201-.08*smoothstep(1.48,2.38,t)));
    float glint=pow(max(0.,dot(sun,reflection)),157.);
    float sharp=pow(max(0.,dot(sun,reflection)),724.);
    float fresnel=.035+.965*pow(1.-ndv,5.);
    float factor=(.151+.143*roll+fresnel)*smoothstep(.0,.013,h);
    vec3 liquid=mix(bed,environ,min(.826,factor));
    liquid+=vec3(1.,.91,.775)*(glint*.495+sharp*.386)*smoothstep(.002,.033,h);
    if(press!=0){
        vec4 copper=texture(mirror,screen+n*vec2(.107,-.164)+.0016*wr);
        float gloss=clamp(.17+fresnel*2.7+.48*(1.-ndv),.12,.91);
        float through=smoothstep(.0008,.022,h);
        liquid=mix(under,liquid,through);
        liquid=mix(liquid,copper.rgb,copper.a*gloss*through);
        liquid+=copper.rgb*copper.a*glint*.34;
    }
    if(press==0&&t>2.087)liquid=overhead(where,reflection,liquid,t,ndv,under);
    float shore=bell(h*410.);
    float breaker=smoothstep(.46,2.72,roll+.46*abs(fall)+.36*vel);
    vec2 foamUV=pt*3.43-flow*.079;
    vec4 stoneFoam=texture(stone,foamUV*.53+vec2(-.046,.029)*t)-.5;
    float trail=smoothstep(.043,.229,stoneFoam.g+.22*stoneFoam.r+.04*stoneFoam.b);
    float scatter=sat(.486*breaker+.293*shore);
    float froth=scatter*(.21+.95*trail);
    liquid=mix(liquid,vec3(1.,.898,.689),froth);
    color=vec4(mix(texture(ink,screen).rgb,liquid,smoothstep(.00009,.0027,h)),1.);
}
