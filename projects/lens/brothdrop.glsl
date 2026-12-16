// A drop of hot broth, seen through the steam. Both interfaces contribute.
// The pigment absorbs blue light along the measured path inside the liquid.
in vec2 st;
out vec4 fragColor;
uniform sampler2D inside;
uniform sampler2D memories;
uniform float closing;
uniform float landing;
uniform vec2 outputSize;
uniform vec2 jitter;
uniform vec4 drop;
uniform vec4 anchor;
uniform float clock;
const vec2 frame=vec2(1920.,1080.);
float bell(vec2 p,float width){return exp(-dot(p,p)*width);}
float merge(float a,float b,float w){
 float blend=max(w-abs(a-b),0.)/w;
 return min(a,b)-.25*blend*blend*w;
}
float field(vec3 p,float cap){
 float t=drop.w;
 float age=max(.0,t);
 float waves=sin(age*45.)*exp(-7.23*age);
 float grow=smoothstep(-1.06,-.31,t);
 float free=smoothstep(-.009,.095,t);
 float compression=(1.-grow)*.57;
 float yScale=.75+.363*grow-.141*free+.13*waves+.068*landing;
 float xScale=1.148-.232*grow+.07*free-.067*waves;
 vec3 q=p;
 q.x-=(.095+.072*cos(t*2.39))*(1.-free)*q.y;
 q.x+=.033*sin(t*19.+q.y*2.2)*exp(-age*3.1);
 q.z+=.049*waves*q.y;
 vec3 aspect=vec3(xScale+.068*landing,yScale,.976-.528*landing);
 float body=(length(q/aspect)-1.)*.783;
 if(age>.106)return body;
 float h=smoothstep(-.012,1.11,(-q.y-.51)/max(.21,cap-.51));
 float r=length(q.xz);
 float pinch=.254-.228*smoothstep(-.267,.012,t)+compression;
 float slope=pow(abs(h-.548)/.548,1.71);
 float width=pinch+.222*slope+.187*pow(h,4.);
 float tear=mix(.51,cap,.549);
 float leg=mix(tear,.47,smoothstep(.002,.064,t));
 float upper=mix(tear,cap+.316,smoothstep(.002,.062,t));
 float l=max(r-width,max(q.y+.47,-q.y-leg-pinch));
 float u=max(r-width,upper+q.y-pinch);
 float tip=length(vec2(r,q.y+leg))-pinch;
 float back=length(vec2(r,q.y+upper))-pinch;
 l=max(l,mix(l,tip,smoothstep(leg-.03,leg+.03,-q.y)));
 u=max(u,mix(u,back,1.-smoothstep(upper-.03,upper+.03,-q.y)));
 return merge(body,min(l,u),.362*(1.-free)+.017);
}
vec3 gradientAt(vec3 p,float cap){
 vec2 b=vec2(.0027,-.0027);
 return normalize(b.xyy*field(p+b.xyy,cap)+b.yyx*field(p+b.yyx,cap)+
                  b.yxy*field(p+b.yxy,cap)+b.xxx*field(p+b.xxx,cap));
}
vec3 bulb(vec3 ray){
 vec3 d=normalize(ray);
 vec2 p=.5+d.xy*vec2(.542,.727);
 vec3 reflection=textureLod(inside,p,3.8).rgb;
 float white=pow(max(0.,dot(d,normalize(vec3(-.84,-.61,.288)))),146.);
 float yellow=pow(max(0.,dot(d,normalize(vec3(.39,-.89,-.1)))),81.);
 float strip=exp(-sq((d.x-.87)*17.))*exp(-sq((d.y-.29)*2.6));
 float blue=exp(-sq((d.y-.69+.13*d.x)*8.));
 return reflection*.46+white*vec3(3.32,3.22,3.13)+yellow*vec3(2.139,.916,.413)+
        strip*vec3(2.,1.53,.81)+blue*vec3(.119,.242,.391);
}
vec3 soup(vec3 p,vec3 n,vec3 d,float cap){
 float cosine=sat(dot(n,-d));
 vec3 sky=reflect(d,n);
 vec3 incoming=refract(d,n,.7273);
 vec3 exitP=p+.043*incoming;
 for(int k=0;k<19;++k){
    float w=-field(exitP,cap);
    if(w<.0017)break;
    exitP+=w*incoming;
 }
 vec3 fin=gradientAt(exitP,cap);
 float end=dot(fin,incoming);
 float critical=1.-sq(1.375)*(1.-end*end);
 vec3 outgoing=1.375*incoming+(sqrt(max(.0,critical))-1.375*end)*fin;
 vec2 address=.5+outgoing.xy/max(.764,-outgoing.z)*vec2(.43,.64);
 vec3 scatter=textureLod(inside,address,2.1).rgb;
 vec3 reflection=bulb(sky);
 float T=length(exitP-p);
 // Reduced extinction in the wings. Tiny particles rise through the tip.
 vec3 transmission=exp(-vec3(.512,1.486,2.073)*T);
 float receiver=.23+.56*sat(p.y+.81);
 vec3 glow=vec3(.673,.168,.029)*receiver*(1.-transmission);
 vec3 deep=scatter*transmission*.83+glow*.92;
 float caustic=exp(-sq((cosine-.497)*13.))*sat(.62+.51*n.x);
 float lower=exp(-sq((cosine-.222)*21.))*sat(n.y+.18);
 deep+=vec3(.831,.324,.035)*caustic;
 deep+=vec3(.137,.25,.345)*lower;
 float pepper=noise(p.xy*15.+vec2(0.,drop.w*3.));
 deep*=1.-.41*smoothstep(.87,.982,pepper);
 float bead=smoothstep(.779,.984,noise(13.71*p.xz+.29*drop.w));
 deep+=bead*vec3(.136,.071,.033);
 float f=.031+.882*pow(1.-cosine,3.5);
 float internal=1.-smoothstep(.0,.28,critical);
 vec3 base=mix(deep,reflection,sat(f*.91+internal*.74));
 vec2 q=spin(n.xy-vec2(-.279,-.427),-.153);
 q.y-=sq(q.x)*.39;
 float gleam=exp(-sq(q.y/.036)-pow(abs(q.x/.39),4.));
 float pin=bell(q-vec2(.088,.156),302.);
 float wet=exp(-sq((cosine-.764)*26.))*sat(n.y+.54);
 base+=vec3(1.27,1.203,1.111)*(.62*gleam+.43*pin);
 base+=vec3(.34,.119,.021)*wet;
 base+=reflection*.31;
 if(closing>.0){
    vec2 samplePoint=vec2(.466,.533)+(address-.5)*vec2(.841,.724);
    vec3 inputPlate=textureLod(memories,samplePoint,1.66).rgb;
    vec3 lamps=pow(inputPlate,vec3(2.41,2.38,2.27));
    float lum=dot(lamps,vec3(.2126,.7152,.0722));
    vec3 view=mix(lamps*vec3(.431,.812,1.14),lamps*vec3(1.43,.767,.239),smoothstep(.21,.789,lum));
    view+=vec3(.001,.007,.024);
    view+=pow(lum,3.)*vec3(.771,.589,.476);
    view+=reflection*.281+vec3(.113,.447,.947)*lower;
    view+=vec3(1.,1.43,1.77)*(.51*gleam+.24*pin);
    view+=vec3(.87,.41,.068)*caustic;
    base=mix(base,view,closing);
 }
 return base;
}
void main(){
 vec4 result=texture(inside,st);
 vec2 xy=(st-jitter*.5)*frame;
 vec2 uv=(xy-drop.xy)/drop.z;
 float stop=(xy.y-anchor.y-(xy.x-anchor.x)*anchor.z)/drop.z;
 float cap=(drop.y-anchor.y)/drop.z;
 float born=smoothstep(-1.216,-.897,drop.w);
 if(abs(uv.x)<1.53&&uv.y<1.38&&stop>-.077&&born>.0){
    vec3 d=normalize(vec3(uv*.041,-1.));
    vec3 p=vec3(uv*.941,1.447);
    float m=.3;
    float closest=5.;
    #ifdef FINE
    const int N=44;
    #else
    const int N=31;
    #endif
    for(int k=0;k<N;k++){
        m=field(p,cap);
        closest=min(closest,m);
        if(m<.001||p.z<-.96)break;
        p+=d*m;
    }
    float aa=clamp(.65/drop.z,.004,.119);
    if(closest<aa){
        vec3 n=gradientAt(p,cap);
        vec3 light=soup(p,n,d,cap);
        float a=(1.-smoothstep(.001,aa,closest))*smoothstep(-.049,.011,stop);
        float dip=1.-smoothstep(.91-2.37*anchor.w,1.51-2.37*anchor.w,uv.y);
        result=mix(result,vec4(light,.0),a*born*mix(1.,dip,smoothstep(.0,.07,anchor.w))*(1.-smoothstep(.06,.98,landing)));
    }
    float seal=exp(-sq((stop+.012)*15.))*exp(-sq(uv.x*1.63));
    result.rgb*=1.-.376*seal*born*(1.-smoothstep(.0,.157,drop.w));
 }
 fragColor=result;
}
