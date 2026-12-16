#version 330
uniform sampler2D flight;
uniform sampler2DArray vanes;
uniform sampler2D wordmark;
uniform float frame,variant;
uniform vec4 lockup;
in vec2 uv;
out vec4 outColor;
#define TAU 6.28318530718
#define PI 3.14159265359
float sat(float v){return clamp(v,0.,1.);}
float gauss(float x){return exp(-x*x);}
float power(float a,float b,float t){
    float x=sat((t-a)/(b-a));
    return x*x/(x*x+(1.-x)*(1.-x));
}
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
mat2 turn(float a){
    float c=cos(a),s=sin(a);
    return mat2(c,s,-s,c);
}
vec3 off=vec3(244.,243.,235.)/255.;
vec3 blue=vec3(25.,60.,220.)/255.;

void main(){
    float t=frame;
    vec2 p=vec2(uv.x*1920.,(1.-uv.y)*1080.);
    float settle=power(2452.,2544.,t);
    float travel=power(2468.,2546.,t);
    float slit=power(2405.,2464.,t);
    float synth=power(2417.,2467.,t);
    float height=mix(6.11,lockup.w,settle);
    vec2 center=mix(vec2(939.,522.),lockup.xy,travel);
    vec2 local=(p-center)/height;
    vec4 body=texture(flight,uv);
    float dust=noise(gl_FragCoord.xy)-.5;
    float high=gauss(length((p-vec2(720.,356.))/vec2(712.,461.)));
    vec3 paper=mix(vec3(.864,.903,.921)+vec3(.108,.083,.018)*high,off,synth);
    vec3 raw=body.rgb+paper*(1.-body.a);
    float rising=p.x-.38*(p.y-540.);
    float rake=mix(2444.,-549.,power(2383.,2468.,t));
    float pickup=smoothstep(rake-211.,rake+101.,rising);
    vec3 c=mix(raw,paper,pickup);
    for(int i=0;i<3;i++){
        float idx=float(i);
        float rotateIn=1.-power(2407.+idx*5.31,2479.+idx*3.2,t);
        vec2 shift=i==0?vec2(-21.,-26.):(i==1?vec2(-4.,-28.):vec2(27.,4.));
        float angle=i==2?-.12:.12;
        vec2 loc=turn(rotateIn*angle)*(local-shift*rotateIn);
        float dist=(texture(vanes,vec3(loc/vec2(160.,96.)+.5,idx)).r*255.-128.)/8.;
        float aa=max(.043,.58*max(fwidth(dist),1./height));
        float coverage=1.-smoothstep(-aa,aa,dist);
        float edge=gauss(dist*2.9);
        float sweep=(i==2?-loc.x:loc.x)-loc.y*.42;
        float cue=power(2396.+idx*6.2,2451.+idx*4.88,t);
        float ink=smoothstep(-.8,.4,(cue-.5)*2.-sweep/126.);
        float dye=power(2423.+idx*4.,2474.+idx*5.,t);
        vec3 facet=mix(vec3(.026,.258,.598),vec3(.04,.711,.883),sat(.51-.011*loc.x-.0048*loc.y));
        if(i==2)facet=vec3(.979,.286,.031);
        vec3 photograph=body.rgb+facet*(1.-body.a);
        float relief=gauss((sweep+37.-cue*83.)*.194);
        vec3 inkcoat=mix(photograph+(relief*.155+edge*.074+dust*.018),blue,dye);
        float arrive=max(ink,pickup*.47)*smoothstep(2392.+3.*idx,2421.+4.*idx,t);
        arrive=mix(arrive,1.,smoothstep(2444.,2464.,t));
        c=mix(c,inkcoat,arrive*coverage);
    }
    float reflection=gauss((rising-rake)*.019)*pickup*(1.-synth);
    c+=vec3(.07,.078,.099)*reflection;
    c+=dust*.006*(1.-synth);
    // Three apertures cut the actual measured wordmark. There are no cloned
    // letters and no letter-by-letter timing.
    vec2 name=p-vec2(lockup.z,540.);
    float u=power(2509.,2567.,t);
    float v=power(2517.,2575.,t);
    float w=power(2524.,2588.,t);
    float q=name.x+name.y*.30;
    float cut1=1.-smoothstep(-1.,1.,q-mix(-165.,-19.,u));
    float cut2=smoothstep(-28.,-26.,q)*(1.-smoothstep(-1.,1.,name.y-name.x*.33-mix(-86.,95.,v)));
    float cut3=smoothstep(47.,49.,q)*(1.-smoothstep(-1.,1.,name.x-name.y*.38-mix(2.,159.,w)));
    float a=max(cut1,max(cut2*(1.-smoothstep(48.,49.,q)),cut3));
    if(variant>.5){
        float d1=-name.y+.57*(name.x+86.)-mix(-96.,86.,u);
        float d2=name.y-.49*name.x-mix(-91.,83.,v);
        float d3=-name.y-.41*(name.x-86.)-mix(-97.,82.,w);
        float pick=mix(d1,d2,smoothstep(-41.,-36.,q));
        pick=mix(pick,d3,smoothstep(36.,41.,q));
        a=1.-smoothstep(-2.,2.,pick);
    }
    float z=1.-smoothstep(2524.,2588.,t);
    vec2 shift=vec2(5.3*z,11.4*z);
    float stamp=texture(wordmark,(name+shift)/vec2(362.,150.)+.5).r;
    float land=mix(a,1.,smoothstep(2571.,2588.,t))*smoothstep(2508.,2529.,t);
    c=mix(c,blue,stamp*land);
    outColor=vec4(clamp(c,.0,1.),1.);
}
