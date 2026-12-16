// Glass and the display. The camera captures a separate perspective of the
// physical fixture. UI is lifted from display RGB into the final print curve.
in vec2 st;
out vec4 fragColor;
uniform vec2 border;
uniform sampler2D preview;
uniform sampler2D searchUI;
uniform sampler2D translateUI;
uniform sampler2D detectedUI;
uniform sampler2D sheetUI;
uniform sampler2D wordUI;
uniform vec2 jitter;
uniform vec2 outputSize;
uniform mat3 rotation;
uniform vec3 observer;
uniform float objective;
uniform float weight;
uniform float clock;
uniform vec4 cues;
const vec2 phone=vec2(412.,916.);
float rounded(vec2 p,vec2 size,float r){
 vec2 q=abs(p)-size*.5+r;
 return min(.0,max(q.x,q.y))+length(max(vec2(.0),q))-r;
}
vec3 exposed(vec3 x){
 // Exact positive root of y = x(2.51x+.03)/(x(2.43x+.59)+.14).
 vec3 y=pow(clamp(x,.0,1.),vec3(2.2));
 vec3 a=2.51-y*2.43;
 vec3 b=.03-.59*y;
 return (sqrt(b*b+.56*a*y)-b)/(2.*a);
}
vec3 printScreen(vec3 x){
 return pow(clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.),vec3(.4545));
}
vec3 over(vec3 color,vec4 src){return color*(1.-src.a)+src.rgb;}
vec4 sampleUI(sampler2D source,vec2 position){
 vec2 uv=position/phone;
 float aa=1.-smoothstep(.497,.503,max(abs(uv.x-.5),abs(uv.y-.5)));
 return texture(source,uv)*aa;
}
vec3 touch(vec3 col,vec2 point,float age){
 if(age<-.077||age>.245)return col;
 float k=smoothstep(-.074,.039,age)*(1.-smoothstep(.064,.239,age));
 float r=length(point);
 float size=mix(13.,31.,smoothstep(-.048,.221,age));
 float ring=exp(-sq(.765*(r-size)));
 float center=1.-smoothstep(.0,size,r);
 vec3 c=mix(col,vec3(.41,.69,.998),k*center*.4);
 c=mix(c,vec3(.94,.97,.99),ring*k*.88);
 return c;
}
vec3 display(vec2 pixel){
 float t=clock;
 vec2 pos=pixel+phone*.5;
 vec2 uv=pos/phone;
 float switchAge=t-cues.x;
 float shotAge=t-cues.y;
 float live=smoothstep(-.01,.157,switchAge);
 float done=smoothstep(.02,.186,t-cues.z);
 float take=1.-smoothstep(.114,.351,shotAge);
 float newLanguage=smoothstep(cues.w-.116,cues.w+.137,t);
 float sheet=smoothstep(.064,.393,t-cues.z);
 float clampDown=1.-.048*exp(-sq((shotAge-.021)*22.));
 vec2 back=.5+(uv-.5)/clampDown;
 vec3 sharp=texture(preview,back).rgb;
 float blur=smoothstep(-.053,.066,switchAge)*(1.-smoothstep(.081,.343,switchAge));
 vec3 soft=textureLod(preview,back,4.).rgb;
 sharp=mix(sharp,soft,blur*.31);
 vec3 colour=sharp*.817+soft*.077+textureLod(preview,back,5.1).rgb*.031;
 colour=printScreen(colour);
 // Top and bottom glass are shaded in camera mode for hardware contrast.
 float falloff=.69*(1.-smoothstep(.018,.191,uv.y))+.34*smoothstep(.73,.982,uv.y);
 colour*=1.-falloff;
 vec4 search=sampleUI(searchUI,pos);
 vec2 p=pos;
 if(pos.y>692.&&pos.y<824.)p=vec2(206.,762.)+(pos-vec2(206.,762.))/(1.-.111*exp(-sq((shotAge-.01)*19.)));
 vec2 q=p;
 float amount=0.;
 if(p.y>124.&&p.y<154.&&p.x>110.&&p.x<214.){
    q.y+=9.6*(1.-newLanguage);
    p.y-=9.6*newLanguage;
 }
 vec4 a=sampleUI(translateUI,p);
 vec4 b=sampleUI(detectedUI,q);
 vec4 translated=mix(a,b,newLanguage);
 vec4 top=mix(search,translated,live);
 if(pos.y>634.)top*=take;
 colour=over(colour,top);
 colour=over(colour,sampleUI(wordUI,pos-vec2(8.,.0))*done);
 vec2 slide=pos-vec2(.0,191.*(1.-sheet));
 colour=over(colour,sampleUI(sheetUI,slide)*sheet);
 colour=touch(colour,pos-vec2(218.,850.),switchAge);
 colour=touch(colour,pos-vec2(206.,762.),shotAge);
 float capture=smoothstep(-.011,.023,shotAge)*(1.-smoothstep(.071,.192,shotAge));
 colour*=1.-capture*.43;
 return exposed(colour*.963);
}
void main(){
 vec3 back=vec3(.0);
 vec2 p=((st-.5)*border-jitter*.5)*vec2(1920.,1080.);
 vec3 ray=transpose(rotation)*vec3(p,-objective);
 float z=-observer.z/ray.z;
 vec3 hit=observer+z*ray;
 vec2 v=hit.xy;
 float distance=rounded(v,phone,38.71);
 float aa=max(.12,fwidth(distance)*.72);
 vec2 thickness=19.75*ray.xy/ray.z;
 float outer=rounded(v,phone+vec2(20.96),48.);
 float rear=rounded(v-thickness,phone+vec2(20.95),47.);
 float side=min(outer,rear);
 vec3 result=back;
 float cover=.0;
 if(side<aa*3.){
    // Damp along the bezel. The larger bead gathers once and slips down.
    vec2 cell=vec2(65.,66.);
    vec2 key=floor((v+vec2(24.,21.))/cell);
    vec2 seed=rand2(key);
    float radius=1.36+3.1*pow(seed.x,3.);
    vec2 center=(key+.5+(seed-.5)*.51)*cell-vec2(24.,21.);
    vec2 local=v-center;
    bool running=abs(v.x+180.)<16.&&v.y>-.381*phone.y&&v.y<.34*phone.y;
    if(running){
       float drop=smoothstep(12.99,17.245,clock);
       center=vec2(-180.+5.*sin(4.21*drop),-247.+394.*drop*drop);
       radius=5.1;
       local=(v-center)*vec2(1.,.844);
    }
    float r=length(local)/radius;
    float bead=0.;
    if(r<1.17&&(running||(abs(center.x)>159.||abs(center.y)>428.)&&seed.y>.33)){
       bead=1.-smoothstep(.82,1.12,r);
    }
    vec3 screen=display(v+local*bead*.56);
    if(bead>.001){
        vec2 n=local/radius;
        float pin=exp(-dot(n+.35,n+.35)*26.);
        float rim=exp(-sq((r-.904)*17.));
        vec3 lens=screen*(.806+.72*sat(n.y));
        lens+=vec3(.19,.317,.47)*rim*.71;
        lens+=vec3(.43,.88,1.01)*pin;
        lens+=vec3(.091,.064,.03)*pow(sat(n.y),3.);
        screen=mix(screen,lens,bead*.943);
    }
    float sideShade=.12+.76*sat((10.1-distance)/8.);
    vec3 steel=mix(vec3(.033,.048,.077),vec3(.156,.075,.028),sat(.52+.003*v.y));
    steel*=.6+.94*sat(.5+.003*v.x)+.31*sin(.047*v.y+.02*v.x);
    float seam=abs(distance-9.4);
    steel*=.027+1.57*exp(-sq((distance-9.5)*1.3));
    steel+=vec3(.071,.118,.181)*exp(-sq((distance-7.92)*1.97));
    float spec=pow(.5+.49*sin(.0081*v.y+clock*2.+v.x*.01),16.);
    vec3 surround=mix(vec3(.0009,.0013,.0021),steel,smoothstep(7.23,7.81,distance));
    vec3 rearEdge=vec3(.007,.009,.012)*(.85+.45*sin(v.y*.011+clock));
    rearEdge+=vec3(.038,.099,.156)*exp(-sq(rear*1.03));
    rearEdge+=vec3(.014,.009,.005)*exp(-sq((rear+.882)*3.11));
    surround=mix(surround,rearEdge,smoothstep(-aa,aa,outer));
    vec3 glass=mix(screen,surround,smoothstep(-aa,aa,distance));
    vec3 normal=transpose(rotation)*vec3(.0,.0,1.);
    vec3 R=reflect(normalize(ray),vec3(.0,.0,1.));
    float sky=exp(-sq((R.x*.41+R.y+.28)*7.));
    float awning=exp(-sq((v.x*.761+v.y*.38+276.)*.012));
    glass+=vec3(.009,.021,.036)*sky*.23+vec3(.009,.003,.001)*awning;
    glass+=vec3(.074,.141,.231)*spec*exp(-sq((distance-4.31)*1.97));
    glass+=vec3(.23,.135,.052)*exp(-sq((distance-9.41)*1.36))*pow(.5+.5*sin(clock*2.+v.y*.028),4.);
    cover=1.-smoothstep(-aa,aa,side);
    result=glass*cover;
 }
 fragColor=vec4(result,cover);
}

