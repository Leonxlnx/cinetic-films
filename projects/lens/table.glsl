// A second photograph on the table. The height field is an inverse sum
// of small-amplitude gravity-capillary waves with a measured impulse.
in vec2 st;
out vec4 fragColor;
uniform mat3 turn;
uniform vec3 camera;
uniform vec4 eye;
uniform vec2 jitter;
uniform vec4 optics;
uniform vec2 outputSize;
uniform vec4 pulse;
uniform float clock;
uniform sampler2D plate;
uniform sampler2D wave;
uniform sampler2D impression;
uniform sampler3D plume;
uniform mat4 actor;
const vec2 res=vec2(960.,640.);
const vec2 center=vec2(389.,384.);
const float f=1840.;
const float c=.6018150;
const float s=.79863551;
vec3 plane(vec3 d,float z){return camera+d*((z-camera.z)/d.z);}
vec2 photo(vec3 p){
 float y=p.y*c-p.z*s;
 float z=p.y*s+p.z*c;
 return center+p.xy*vec2(1.,0.)*(f/(f-z))+vec2(.0,y*f/(f-z));
}
vec3 season(vec3 t){
 vec3 raw=pow(max(t,vec3(.002)),vec3(3.43,3.257,3.09));
 float light=dot(raw,vec3(.2126,.7152,.0722));
 vec3 base=raw*vec3(.532,.497,.518);
 base=mix(base,vec3(light*.48),.17);
 base+=vec3(.0019,.006,.013)*(1.-t.r);
 base+=pow(raw.b,4.)*vec3(.085,.132,.131);
 base+=vec3(.026,.036,.043)*pow(t.b,5.)*raw.r;
 return base;
}
vec2 deform(vec2 p,float t){
 if(t<.0||t>3.1)return vec2(.0);
 float r=length(p);
 vec2 age=vec2(r/320.,t/3.1);
 return textureLod(wave,age,0.).rg*(1.-smoothstep(2.4,3.09,t));
}
float steam(vec2 p){
 vec2 uv=vec2(.5,.627)+p/vec2(688.,547.);
 vec3 uk=vec3(uv,(clock-30.427)*.141);
 return texture(plume,uk).r*smoothstep(.03,.24,uv.y)*(1.-smoothstep(.72,.93,uv.y));
}
void main(){
 vec3 d=transpose(turn)*vec3((st-.5-jitter*.5)*vec2(1920.,1080.),-eye.y);
 d.z=min(-14.,d.z);
 float t=pulse.w;
 vec3 p=plane(d,.0);
 float radius=length(p.xy);
 float liquid=1.-smoothstep(182.,197.,radius);
 vec2 q=p.xy-pulse.xy;
 vec2 value=deform(q,t);
 float z=value.x*liquid;
 p=plane(d,z);q=p.xy-pulse.xy;
 value=deform(q,t);
 z=mix(z,value.x*liquid,.65);
 p=plane(d,z);q=p.xy-pulse.xy;
 vec2 u=(p.xy+vec2(.21*clock,1.1))*vec2(.067,.093);
 vec2 current=vec2(noise(u*.42+t*.37),noise(u*.57-vec2(t*.57,.05)))-.5;
 vec2 dir=normalize(q+vec2(.0001));
 vec2 slope=dir*value.y+current*.024;
 // Ring from the smaller bead, just behind the main returning crest.
 vec2 second=deform((q-vec2(-2.87,5.571))*1.44,t-.456);
 slope+=dir*second.y*.23;
 vec3 n=normalize(vec3(-slope,1.));
 vec3 ray=normalize(d);
 vec3 actual=refract(ray,n,.744);
 vec3 level=refract(ray,vec3(.0,.0,1.),.744);
 vec2 bend=liquid*((actual-level).xy*48.+current*.953);
 vec2 projected=photo(p);
 vec2 uv=(projected+bend)/res;
 vec3 src=texture(plate,uv).rgb;
 float shadowCake=.0;
 float wetRim=.0;
 if(clock>=30.98){
    // Hide the original soft curl where the moving slice uncovers the soup.
    vec2 w=p.xy-vec2(8.7,109.3);
    w.x-=w.y*.167;
    float ph=length(w*vec2(1.,.937));
    float repair=1.-smoothstep(57.,70.,ph);
    vec2 matter=vec2(413.,339.)+vec2(-.711*w.y,.672*w.x);
    vec3 fill=textureLod(plate,matter/res,1.66).rgb;
    float keep=smoothstep(.57,.84,src.b)*(1.-smoothstep(485.,497.,projected.y));
    src=mix(src,mix(fill,vec3(.973,.668,.289),.573),repair*keep);
    vec3 local=transpose(mat3(actor))*(p.xyz-actor[3].xyz);
    vec2 a=vec2(local.x-.167*local.y,local.y*.953);
    float theta=atan(a.y,a.x);
    float tooth=cos(18.*theta+.281*sin(5.*theta));
    float radius=57.53+2.982*tooth-.443*tooth*tooth+1.061*sin(3.*theta+.75)+.7*sin(11.*theta+.5);
    float d=length(a)-radius;
    shadowCake=exp(-sq((d-.58)*.24))*(.53+.31*noise(a*.22));
    wetRim=exp(-sq((d-2.37)*1.36))*(.52+.48*sin(theta*17.+clock*2.7));
 }
 vec3 world=season(src);
 float close=1.-smoothstep(.59,1.51,t);
 float flare=length((st-.5)*vec2(1.59,1.));
 world*=1.-close*(.391+.34*smoothstep(.22,.955,flare));
 world*=mix(vec3(1.),vec3(.921,.865,.751),close);
 vec3 shadow=vec3(.001,.007,.026);
 world+=shadow*close;
 vec2 caustic=(projected-vec2(397.,389.))/vec2(248.,221.);
 world*=.467+.861*exp(-dot(caustic,caustic));
 world*=1.-shadowCake*.393;
 world+=vec3(.18,.087,.021)*wetRim;
 if(liquid>.0){
    vec3 R=reflect(ray,n);
    float slopeLight=sat(length(slope)*4.);
    float flicker=noise(u*3.71+current*.71);
    float spec=pow(sat(dot(R,normalize(vec3(.246,-.751,.574)))),74.);
    float secondary=pow(sat(dot(R,normalize(vec3(-.406,-.418,.76)))),104.);
    float rim=exp(-sq((R.y+.593)*18.))*exp(-sq((R.x-.083)*4.12));
    float brightness=pow(flicker,5.33);
    vec3 key=vec3(1.,.751,.418)*(spec+secondary*.734)*(.21+.83*brightness);
    key+=vec3(.34,.521,.64)*rim*(.092+.18*flicker);
    float stepH=max(.0,value.x);
    float level=sat(1.-n.z);
    world+=key*(.091+slopeLight*.93)*liquid;
    world+=vec3(.443,.134,.023)*level*liquid;
    float flakes=noise(vec2(p.x*1.92,p.y*1.45)+current*.276);
    world*=1.-liquid*(.026+.091*slope.y-.054*flakes);
    world+=vec3(.053,.038,.017)*brightness*liquid;
    float fluidShade=smoothstep(.005,.069,t)*(1.-smoothstep(.182,.343,t));
    float rimRadius=6.01+t*(139.-58.*sat(t/.308));
    float shadeR=length(q+vec2(-.21,-.07));
    float ringShadow=exp(-sq((shadeR-rimRadius-.6)/7.4));
    float cavity=exp(-sq(shadeR/12.81));
    float bounce=smoothstep(.109,.201,t)*(1.-smoothstep(.279,.432,t));
    world*=1.-.594*ringShadow*fluidShade;
    world*=1.-.59*cavity*max(fluidShade,bounce);
    world+=vec3(.131,.061,.014)*exp(-sq((shadeR-rimRadius-11.)/7.167))*fluidShade*max(.0,dir.y);
    world*=1.-.383*sat(slope.y*3.2);
    world+=vec3(.187,.121,.046)*sat(-slope.y*2.17);
 }
 // Steam moves independently in front of the liquid.
 vec2 draft=(st-.5)*vec2(593.,366.)+vec2(sin(clock*1.17)*72.,-13.);
 float glow=.32*steam(draft)+.172*steam(draft*1.37+44.);
 world*=1.-glow*.171;
 world+=vec3(.064,.061,.071)*glow;
 if(clock>32.748){
    vec2 coord=p.xy/vec2(990.,595.)+.5;
    float shade=smoothstep(32.891,34.533,clock-.206*st.x);
    vec4 print=textureLod(impression,coord,2.1);
    vec4 surround=textureLod(impression,coord,4.7);
    vec4 haze=textureLod(impression,coord,6.6);
    world*=mix(vec3(1.),vec3(.148,.112,.131),shade);
    world*=1.-sat(print.a*.62+surround.a*.421);
    world+=haze.rgb*vec3(.171,.056,.031)+surround.rgb*vec3(.058,.021,.01);
    world+=vec3(.001,.008,.024)*shade;
    world+=textureLod(impression,coord+vec2(.0,.13)+bend*.006,3.8).rgb*vec3(.074,.033,.014)*liquid;
 }
 float distance=-(turn*(p-camera)).z;
 float stop=eye.z*(1.-(eye.x+eye.w)/max(.1,distance));
 fragColor=vec4(max(world,vec3(.00001)),stop);
}

