// The damp lip of a light and the street inside a falling drop.
in vec2 st;
out vec4 fragColor;
uniform sampler2D inside;
uniform vec4 hang;
uniform vec4 state;
uniform float inversion;
uniform float clock;
uniform vec2 outputSize;
uniform vec2 jitter;
const vec2 asp=vec2(1.7777778,1.);
float smoothUnion(float a,float b,float k){
 float h=max(k-abs(a-b),0.)/k;
 return min(a,b)-.25*h*h*k;
}
float meniscus(vec3 p,float height){
 float t=clock;
 float free=state.w;
 float u=max(0.,t-.49);
 float spring=sin(u*36.)*exp(-5.4*u);
 float wide=.968-.023*state.x-.071*spring;
 float lengthY=mix(1.14,1.,free)+spring*.134;
 vec3 q=p;
 float lean=.083*(1.-state.w);
 q.x-=lean*q.y;
 q.x+=.051*sin(2.2*p.y+u*12.)*exp(-u*3.);
 q.z+=.043*spring*q.y;
 vec3 scale=vec3(wide+.046*q.y*(1.-free),lengthY,1.);
 float main=(length(q/scale)-1.)*.856;
 float stroke=height;

 // A thinned ligament recoils into two rounded ends. Each is evaluated
 // only up to the rupture plane, so the broken meniscus cannot cross itself.
 float h=clamp((-q.y-.42)/max(.2,stroke-.42),.0,1.);
 float pull=1.-state.x;
 float r=.029+.225*state.x;
 float tip=stroke*(1.-smoothstep(.493,.579,t));
 float rupture=mix(.42,stroke,.673);
 float leg=mix(rupture,.5,smoothstep(.494,.577,t));
 float rise=mix(rupture,stroke+.25,smoothstep(.494,.543,t));
 float x=length(q.xz);
 float cone=.238*pow(abs((h-.673)/.673),1.31);
 cone+=.117*pow(h,6.)+.064*pow(1.-h,3.);
 float tiny=r*(1.-.52*smoothstep(.32,.483,t));
 float beak=min(tiny+.06,cone+tiny);
 float lower=max(x-cone-tiny,max(q.y+.47,-q.y-leg-beak));
 float upper=max(x-cone-tiny,rise-q.y*(-1.)-beak);
 float cap1=length(vec2(x,q.y+leg))-tiny*(1.+step(.496,t));
 float cap2=length(vec2(x,q.y+rise))-tiny;
 lower=max(lower,mix(lower,cap1,smoothstep(leg-.03,leg+.03,-q.y)));
 upper=max(upper,mix(upper,cap2,1.-smoothstep(rise-.03,rise+.03,-q.y)));
 float neck=t>.61?4.:min(lower,upper);
 return smoothUnion(main,neck,.28*(1.-free)+.017);
}
vec3 gradientAt(vec3 p,float cap){
 vec2 b=vec2(.0018,-.0018);
 return normalize(b.xyy*meniscus(p+b.xyy,cap)+b.yyx*meniscus(p+b.yyx,cap)+
                  b.yxy*meniscus(p+b.yxy,cap)+b.xxx*meniscus(p+b.xxx,cap));
}
float disk(vec2 p,float r,float blur){
 float a=length(p*vec2(1.11,1.))+.11*max(.0,p.x*p.y);
 float edge=exp(-sq((a-r)*9.1/r));
 float w=1.-smoothstep(r*(1.-blur),r*(1.+blur),a);
 return w*(.45+.23*edge+.37*sq(a/r))+.03*edge;
}
vec3 bulbs(vec2 p){
 vec2 a=p+vec2(.08*clock,-.05*clock+.31*state.y);
 // Defocused street sources behind the rail, in two color temperatures.
 vec3 c=vec3(.236,.044,.01)*disk(a-vec2(-.52,.04),.173,.12);
 c+=vec3(.83,.335,.072)*disk(a-vec2(-.62,.12),.132,.084);
 c+=vec3(1.,.616,.213)*.38*disk(a-vec2(-.503,.138),.128,.128);
 c+=vec3(.095,.466,.84)*.51*disk(a-vec2(.67,-.033),.105,.13);
 c+=vec3(.092,.34,.64)*.33*disk(a-vec2(.74,.122),.091,.115);
 c+=vec3(.442,.73,1.)*.24*disk(a-vec2(.55,.14),.073,.21);
 c+=vec3(.84,.082,.043)*.63*disk(a-vec2(-.217,.492),.076,.145);
 c+=vec3(.84,.24,.079)*.49*disk(a-vec2(-.344,.523),.096,.18);
 c+=vec3(.56,.067,.028)*.5*disk(a-vec2(.832,.518),.143,.106);
 c+=vec3(.89,.38,.187)*.31*disk(a-vec2(.419,.45),.072,.106);
 return c;
}
vec3 farSide(vec2 p){
 vec2 drift=vec2(sin(clock*1.6)*.036,state.y*.29);
 vec2 z=.5-vec2(.635,1.15)*p+drift;
 float level=clamp(log2(outputSize.x/800.),-.5,1.2);
 vec3 ambient=textureLod(inside,z,4.2+level).rgb*.26+textureLod(inside,z,5.47+level).rgb*.46;
 float rim=exp(-sq((p.y+.155)*5.));
 return ambient*vec3(.28,.65,.945)+bulbs(p)+vec3(.001,.0035,.011)+rim*vec3(.008,.015,.022);
}
float hanging(vec2 p){return p.y-hang.w-.117*(p.x-hang.x)+.041*sq(p.x);}
vec3 lamp(vec2 p,vec3 base){
 float w=hanging(p);
 float r=-w;
 vec2 raw=p*vec2(62.,347.);
 float wet=noise(raw)+.45*noise(raw*3.1);
 float stress=noise(vec2(p.x*432.,w*78.));
 float scratch=pow(smoothstep(.42,.93,stress),3.);
 float glass=exp(-sq((w+.159)*16.2));
 float seam=exp(-sq((w+.045)*311.));
 float join=exp(-sq((w+.057)*128.));
 vec3 red=vec3(.276,.013,.002)*(.31+wet*.47+scratch*.22);
 red*=.33+smoothstep(.0,.021,r)*.7;
 red+=glass*vec3(2.156,.116,.017)*(.85+.18*wet);
 red*=1.-.41*exp(-sq((w+.085)*83.));
 red+=vec3(.221,.108,.061)*exp(-sq((w+.008)*312.))*(.51+wet*.55);
 red+=vec3(.744,.245,.094)*seam*(.4+stress*.7);
 red+=vec3(.503,.025,.012)*join;
 red*=1.-.65*exp(-sq((w+.034)*293.));
 red+=vec3(.094,.074,.053)*pow(noise(p*vec2(6.,1.)),3.);
 float bleed=exp(-max(.0,w)*10.);
 base+=bleed*vec3(.143,.018,.004);
 return mix(base,red,1.-smoothstep(-.0038,.0038,w));
}
vec3 environment(vec3 n){
 vec3 r=normalize(n);
 vec3 sky=mix(vec3(.006,.009,.021),vec3(.15,.303,.43),sat(.38-r.y));
 vec3 top=vec3(.81,.106,.017)*exp(-sq((r.y+.62-.17*r.x)*7.));
 vec3 stripe=vec3(.12,.47,.77)*exp(-sq((r.x-.91)*12.));
 vec3 reflection=textureLod(inside,vec2(.5,.53)+r.xy*vec2(.61,.68),2.8).rgb;
 return sky*.27+top+stripe+reflection*.36;
}
vec3 contact(vec3 p,vec3 n,vec3 d,float k,vec2 original,float shift){
 float facing=clamp(dot(n,-d),0.,1.);
 vec3 sky=reflect(d,n);
 vec3 inward=refract(d,n,.75188);
 float cap=(hang.y-hang.w)/hang.z;
 vec3 exitP=p+.043*inward;
 for(int i=0;i<17;i++){
    float r=-meniscus(exitP,cap);
    if(r<.002)break;
    exitP+=inward*r;
 }
 vec3 outNormal=gradientAt(exitP,cap);
 float fOut=dot(outNormal,inward);
 float critical=1.-sq(1.33)*(1.-fOut*fOut);
 vec3 bent=1.33*inward+(sqrt(max(0.,critical))-1.33*fOut)*outNormal;
 float total=smoothstep(.0,.32,critical);
 vec2 rim=bent.xy/max(.73,-bent.z);
 float orientation=mix(-1.,1.-2.*smoothstep(.73,1.323,clock),inversion);
 vec2 address=.5+orientation*rim*vec2(.59,.997)*mix(1.,1.3,state.y);
 address+=vec2(.018*sin(clock*4.),-.041*(1.-state.y));
 address=mix(address,original,k);
 float distance=length(address-.5);
 float lod=max(.0,log2(max(.36,.237/hang.z))+.22+(1.-k)*distance*2.13);
 lod+=5.84*exp(-sq(orientation*3.1))*inversion;
 vec2 off=(address-.5)*(.012+.046*(1.-facing))*(1.-k);
 vec3 city=textureLod(inside,address,lod).rgb;
 city.r=textureLod(inside,address+off,lod).r;
 city.b=textureLod(inside,address-off,lod).b;
 float falloff=smoothstep(.34,.63,distance)*(1.-k);
 vec3 underwater=vec3(.005,.047,.105)*(.67+pow(1.-facing,2.1));
 city=mix(city,underwater,falloff*.67);
 vec3 reflectance=environment(sky);
 reflectance=mix(environment(reflect(inward,outNormal))*.99,reflectance,total);
 float f=.023+.97*pow(1.-facing,3.8);
 vec3 result=mix(city,reflectance,min(1.,f*1.9+(1.-total))*(1.-k));
 // A curved striplight, its pin glints and a warm return in the glass.
 vec2 q=spin(n.xy-vec2(-.461,-.421),-.71);
 float strip=exp(-pow(abs(q.y/.032),2.)-pow(abs(q.x/.244),4.));
 float pin=exp(-sq((q.y-.089)*33.)-sq((q.x-.06)*6.8));
 float ir0=exp(-sq((facing-.24)*17.))*smoothstep(-.71,.56,n.y);
 vec3 colder=vec3(.18,.72,1.62)*ir0;
 float caustic=exp(-sq((facing-.47)*21.))*(1.-smoothstep(-.61,.46,n.x));
 vec3 spec=vec3(1.41,1.61,1.8)*(.86*strip+.24*pin);
 spec+=vec3(.24,.56,.67)*pow(sat(dot(sky,normalize(vec3(.7,.3,.04)))),89.);
 spec+=vec3(1.3,.49,.18)*caustic;
 spec+=vec3(1.8,1.5,1.18)*pow(sat(dot(sky,normalize(vec3(-.77,.3,-.17)))),104.);
 float top=1.-smoothstep(-1.54,-1.02,p.y);
 result=mix(result,mix(reflectance,vec3(.48,.122,.043),.26),top*.68*(1.-k));
 result+=((spec+colder)+reflectance*.091+vec3(.002,.006,.009))*(1.-k);
 return result;
}
vec3 pin(vec2 p,vec2 center,float size,vec3 base){
 vec2 q=(p-center)/size;
 float r=dot(q,q);
 if(r>1.25)return base;
 vec3 n=normalize(vec3(q,sqrt(max(.0,1.-r))));
 vec3 k=reflect(vec3(0.,0.,-1.),n);
 vec3 color=environment(k)*(.48+sat(r));
 color+=vec3(.76,.81,.94)*exp(-dot(q+.38,q+.38)*32.);
 color+=vec3(.24,.82,1.)*.4*pow(sat(q.y),5.);
 return mix(base,color,1.-smoothstep(.83,1.1,r));
}
void main(){
 if(clock>=1.69){fragColor=vec4(texture(inside,st).rgb,0.);return;}
 vec2 position=st-jitter*.5;
 vec2 xy=(position-.5)*asp;
 vec2 q=(xy-hang.xy)/hang.z;
 float rail=hanging(xy);
 float cap=(hang.y-hang.w)/hang.z;
 vec3 back=lamp(xy,farSide(xy));
 vec3 result=back;
 if(q.y<1.38&&abs(q.x)<1.17&&rail>-.007){
    vec3 d=normalize(vec3(q*.044,-1.));
    vec3 p=vec3(q*.935,1.47);
    float m=.3;
    float closest=5.;
    #ifdef FINE
    const int N=41;
    #else
    const int N=29;
    #endif
    for(int i=0;i<N;i++){
        m=meniscus(p,cap);
        closest=min(closest,m);
        if(m<.0009||p.z<-.96)break;
        p+=d*m;
    }
    if(closest<.006){
        vec3 n=gradientAt(p,cap);
        vec3 light=contact(p,n,d,state.z,position,0.);
        float coverage=(1.-smoothstep(.001,.005,closest))*smoothstep(-.005,.0,rail);
        result=mix(back,light,coverage);
    }
 }
 if(clock<.94){
    for(int i=0;i<23;i++){
        float f=float(i);
        float seed=hash(vec2(f,8.5));
        float x=.084*f-.977+seed*.054;
        float radius=.003+seed*seed*.027;
        float y=hang.w+.117*(x-hang.x)-.041*x*x;
        if(abs(x-.038)>.207&&abs(xy.x-x)<.085){
            // The beads above the lip cling wider than they hang.
            vec2 cling=xy;cling.y=y+(xy.y-y)*1.45;
            result=pin(cling,vec2(x,y-.07*radius),radius,result);
            if(seed>.48){
               float x2=x+radius*1.77;
               result=pin(cling,vec2(x2,y+.16*radius),radius*.33,result);
            }
        }
    }
    
 }
 fragColor=vec4(max(vec3(.00001),result),0.);
}
