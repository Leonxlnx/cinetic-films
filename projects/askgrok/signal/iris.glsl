// Grok Bot. Three native contours. The orbit threads the cutouts in the face.
uniform sampler2D crest;
uniform sampler2D words;
float face(vec2 uv) {
    vec2 k=clamp(uv,vec2(-.497),vec2(.497));
    return unpackD(textureLod(crest,k+.5,0.).rg)*.25+length(uv-k);
}
const float depth=.016;
const float bevel=.0025;
float solid(vec3 p){
    vec2 s=vec2(face(p.xy),abs(p.z+depth)-depth)+bevel;
    return min(max(s.x,s.y),0.)+length(max(s,vec2(0)))-bevel;
}
vec3 normalAt(vec3 p){
    vec2 g=textureLod(crest,p.xy+.5,0.).ba*2.-1.;
    vec2 d=max(vec2(.0),vec2(face(p.xy),abs(p.z+depth)-depth)+bevel);
    return normalize(vec3(normalize(g+1.e-9)*d.x,sign(p.z+depth)*max(.00001,d.y)));
}
// Tracked camera. The two rays through the front and back faces bound all tests.
void camera(vec2 p,float f,out vec3 ro,out vec3 rd,out float span){
    float out1=land(0.,25.,f,1.3);
    float tilt=ss(41.,3.,f);
    float reveal=curve(10.,45.,f,2.4);
    float align=0.;
    float yaw=.155*tilt;
    float pitch=tilt*1.13;
    float roll=.21*tilt+.046*win(18.,31.,33.,56.,f);
    span=.178+.268*out1+1.69*reveal+.46*land(29.,64.,f,3.);
    span*=1.+5.05*align;
    vec2 target=vec2(.118,-.187)*(1.-ss(3.,31.,f));
    target+=vec2(-.056,.058)*(1.-out1);
    target+=vec2(.0,.0)*align;
    mat2 plane=rot(roll);
    vec3 ax=vec3(plane*vec2(cos(yaw),0.),sin(yaw));
    vec3 up=vec3(plane*vec2(0.,cos(pitch)),sin(pitch));
    vec3 back=normalize(cross(ax,up));
    ax=cross(up,back);
    ro=vec3(target,0.)+span*1.65*back;
    rd=normalize(-1.65*back+ax*p.x+up*p.y);
}
vec3 fibres(vec2 q,float f,float rough){
    // Wakes in the plane just behind the mark. Frequency rolls off with projected coverage.
    q-=vec2(.011,.005);
    float r=length(q),a=atan(q.y,q.x);
    float clean=ss(2.77,3.1414,abs(a));
    float noSeam=a*1.91;
    vec2 uv=vec2(r*98.,noSeam-r*4.-f*.044);
    float wind=nv(uv*vec2(.135,.7))-.5;
    float t=.013;
    vec2 v=uv+vec2(wind*.82,0.);
    v.x+=.6*nv(vec2(cos(a),sin(a))*1.65+r*4.-f*.026);
    float core=ss(1.31,.24,r)*ss(.08,.174,r);
    vec3 tint=mix(vec3(.11,.35,.85),vec3(.13,1.,.8),.5+.45*cos(a*3.+.4));
    float l=mix(nv(v*vec2(.64,.83)),.5,ss(.001,.02,rough));
    float m=mix(nv(v*vec2(2.7,.77)+2.5),.5,ss(.0015,.008,rough));
    float s=mix(nv(v*vec2(7.5,1.3)),.5,ss(.0006,.0023,rough));
    float amp=1.77*l+1.1*m+.925*s;
    float edgeLight=1.13*bell(r-.401,.066)+.24*bell(r-.443,.2)+.066*bell(r-.202,.02);
    float flare=pow(.5+.5*cos(a*2.+3.7*r-.021*f),4.);
    float streak=abs(dot(q,normalize(vec2(.72,.79)))-.02);
    float wake=(.1+flare*1.9+3.1*bell(streak,.033))*(2.1*edgeLight+1.5*airy(r-.296,.01));
    vec3 light=tint*core*wake*(.006+.105*pow(max(amp-1.6,0.),3.));
    float flicker=pow(max(0.,s+.7*m-.84),4.)*.88;
    float bead=nv(v*vec2(4.6,8.35)+vec2(-.3,-f*.17))*.77+.23*nv(v*vec2(16.1,3.9)+vec2(.1,-f*.131));
    float dust=pow(max(0.,bead-.64)*3.1,4.)*ss(.004,.00036,rough);
    light+=core*(1.9*tint+vec3(.27,.34,.34))*dust*(.24+.64*wake);
    light+=core*tint*wake*flicker*.9;
    light+=tint*core*bell(r-.305,.31)*(.0074*amp);
    return light*mix(1.,.026,clean);
}
vec3 star(vec2 q,float f,float locus,float reach){
    vec2 x=rot(.804)*(q-vec2(.019,.003));
    float n=nv(vec2(x.x*7.-f*.16,x.y*138.));
    vec3 col=mix(vec3(.17,.61,1.),vec3(.79,1.,.97),bell(x.y,.003));
    float a=bell(x.x-locus,reach)*airy(x.y,.005);
    float g=bell(x.x-locus,.08)*airy(x.y,.038);
    return col*((.072+.96*sq(n))*a+.22*g);
}
vec3 strip(vec3 r,float f,vec3 p) {
    r.xy=rot(.74)*r.xy;
    r.xz=rot(.24+f*.023)*r.xz;
    float x=r.x,y=r.y,z=r.z;
    vec3 a=vec3(.006,.013,.032);
    a+=vec3(.6,.9,1.)*4.8*airy(y-x*.195-.32,.029);
    a+=vec3(.26,.64,1.)*1.6*airy(y-x*.15+.063,.035);
    a+=vec3(.16,.61,1.)*.23*airy(x+.55,.15);
    a+=vec3(.31,1.,.81)*9.1*airy(x+.627,.018);
    a+=vec3(1.,.95,.89)*10.*airy(y+.69,.022);
    a+=vec3(.46,.78,.9)*(.009+.009*sin(x*18.+y*4.));
    return a;
}
vec3 medal(vec3 p,vec3 rd,vec3 n,float f,float pixel){
    vec3 r=reflect(rd,n);
    float c=clamp(dot(-rd,n),0.,1.);
    float fres=pow(1.-c,3.);
    float rim=1.-abs(n.z);
    float d=face(p.xy);
    vec2 q=rot(.804)*(p.xy-vec2(.019,.003));
    float s=q.x-.31*q.y;
    float lens=.91*(q.x+.24*q.y);
    float sweep=mix(.345,-.458,ss(-8.,43.,f));
    float measure=sweep-s;
    float polar=length(p.xy-vec2(.011,.005))-.25;
    float a=atan(p.y,p.x);
    a=mix(a,sin(a),ss(2.35,PI,abs(a)));
    float sheen=bell(measure,.14)+.73*bell(s+.28-f*.0032,.09);
    float filament=nv(vec2(polar*730.,2.*a-f*.05));
    float brush=mix(filament,.5,ss(.0006,.0019,pixel));
    vec3 inner=mix(vec3(.001,.002,.003),vec3(.035,.075,.11),.014+.96*sq(sheen));
    vec3 env=strip(r,f,p);
    float hot=ss(.007,0.,abs(d));
    float gloss=.026+fres*.69+rim*.48;
    vec3 light=env*gloss;
    float slope=ss(.028,.0,abs(d));
    float core=bell(measure,.013);
    float glow=ss(.021,.0,abs(d))*ss(.0,-.0048,d);
    vec3 tint=mix(ice,opal,ss(-.26,.15,s));
    float through=ss(.0,-.013,p.z);
    vec3 col=light+inner*(.6+.5*brush)+tint*(slope*.033+.049*glow+.295*hot*sheen);
    float z=-p.z;
    vec3 body=vec3(.057,.29,.43)*(.075+.24*nv(vec2(z*523.,s*1.1-f*.013)));
    body+=vec3(.32,.68,.94)*.31*airy(z-.009,.0014);
    vec3 edgeGlow=tint*(3.52*airy(z-.004,.0004)+1.62*airy(z-.0115,.00048)+.17*airy(z-.0079,.00032));
    col=mix(col,light*.4+body+edgeGlow*(.082+2.7*sq(sheen)),.96*ss(.0014,.0032,z));
    col+=.13*tint*bell(d+.0035,.0002)*ss(.0016,.00055,pixel);
    col+=.81*vec3(.63,.98,1.)*core+.025*bell(measure+.018,.031);
    float band=ss(sweep+.14,sweep-.08,s);
    col+=tint*ss(18.,42.,f)*(.08+1.7*band)*(1.-rim);
    col+=ss(31.,49.,f+s*16.)*vec3(1.46,1.52,1.72);
    return col;
}
float wordInk(vec2 q,float edge){
    float bounds=ss(80.,71.,abs(q.y))*ss(339.,317.,abs(q.x));
    float d=unpackD(textureLod(words,vec2(q.x+352.,q.y+88.)/vec2(704.,400.),0.).rg)*24.;
    return ss(edge,-edge,d)*bounds;
}
// Both words are rigid, with their own bearings. No varying scale or displacement inside letters.
vec3 title(vec2 p,float f,vec3 under){
    float intro=curve(45.,72.,f,1.685);
    float closeWord=curve(94.,109.,f,1.91);
    float direction=intro*(1.-closeWord);
    float scale=1.+.026*ss(48.,78.,f)-.025*closeWord;
    vec2 mv=p*1080./scale;
    float markX=-299.3*direction;
    float width=1080.*.78125/(.178+.268*land(0.,25.,f,1.3)+1.69*curve(10.,45.,f,2.4)+.46*land(29.,64.,f,3.));
    float w=mix(width,163.,intro)-8.*closeWord;
    float aa=.84*1080./size.y;
    float d=face(vec2((mv.x-markX),mv.y)*.78125/w)*w/.78125;
    float disc=ss(aa,-aa,d);
    float x0=markX+w*.5+36.;
    vec2 pt=mv-vec2(x0+281.3,0.);
    float e1=curve(48.,65.,f,1.51);
    float e2=curve(54.,72.,f,1.62);
    float r1=ss(94.,103.,f);
    float r2=ss(92.,101.,f);
    // Start the full words in the space already vacated by the traveling mark.
    vec2 contact=pt-vec2(12.*(1.-e1),17.*(1.-e1)-16.*r1);
    vec2 contact2=pt-vec2(27.*(1.-e2),17.*(1.-e2)-16.*r2);
    float a=wordInk(contact,aa+4.*(1.-e1+r1))*ss(46.,31.,contact.x)*e1*(1.-r1);
    float b=wordInk(contact2,aa+4.*(1.-e2+r2))*ss(53.,68.,contact2.x)*e2*(1.-r2);
    float type=max(a,b);
    vec3 graphite=vec3(.0013,.00145,.00182)+.00085*gauss(p*vec2(1.63,2.39));
    float vert=ss(-.2,.26,p.y);
    vec3 ivory=mix(vec3(2.94,3.07,3.53),vec3(2.87,2.91,2.95),vert);
    vec3 col=mix(graphite,ivory,max(disc*disc,sq(type*type)));
    return mix(under,col,ss(39.,47.,f));
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*gate;
    vec3 ro,rd;float span;
    if(f>=53.){
        fragColor=vec4(title(p,f,vec3(.0)),0.);
        return;
    }
    camera(p,f,ro,rd,span);
    vec3 at=ro-rd*(ro.z/rd.z);
    vec2 xy=at.xy;
    float pix=span/size.y;
    float d=face(xy);
    float ramp=ss(19.,48.,f);
    float dof=ss(34.,1.,f)*abs(p.y-.191*p.x-.048)*3.67;
    float vanish=ss(57.,26.,f);
    float k=fract((atan(xy.y,xy.x)+PI)/TAU);
    float phase=-f*.076+.52;
    float orb=sq(.5+.5*cos(k*TAU*3.+phase));
    vec3 col=vec3(.00084,.0014,.0022);
    float speed=mix(-.43,.78,ss(4.,47.,f));
    if(vanish>0.){
        vec2 uv=at.xy-rd.xy*(.047/rd.z);
        col+=fibres(uv,f,pix)*vanish;
        vec2 local=rot(.409)*(uv-vec2(.046,-.118));
        float dx=local.x, dy=local.y;
        vec4 grit=textureLod(salt,(floor(local*vec2(554.,833.))+128.)/256.,0.);
        float wn=nv(local*vec2(278.,46.)+vec2(-f*.12,-f*.42));
        vec3 mirage=mix(vec3(.23,.44,1.),vec3(.21,1.,.89),ss(-.06,.08,dx));
        float plume=(.034+.21*wn)*airy(dx+.038-dy*.31,.027);
        plume+=ss(.77,.98,wn)*(.4+1.75*grit.b);
        col+=mirage*plume*gauss(local/vec2(.058,.136))*ss(30.,4.,f);
        col+=vec3(.15,.55,1.)*airy(d,.025)*(.044+.072*orb)*vanish;
        col+=vec3(.31,.77,1.)*airy(d,.003)*(.08+.92*orb)*vanish;
        col+=star(xy,f,speed,.46)*(.065+.16*orb)*vanish;
    }
    if(f<45.){
        if(d<.42){
            vec3 hit=at;
            float pen=.0;
            float aa=max(.000007,pix*.5);
            for (int i=0;i<30;i++){
                float h=solid(hit);
                if(h<.13*aa||hit.z<-(2.*depth))break;
                hit+=rd*(.961*h);
            }
            float mask=ss(aa*.78,aa*.11,solid(hit));
            if(mask>.0){
                vec3 n=normalAt(hit);
                float dotN=dot(rd,n);
                if(dotN<-.022){hit-=rd*min(.0,solid(hit)/dotN);n=normalAt(hit);}
                vec3 rgb=medal(hit,rd,n,f,pix);
                col=mix(col,rgb,mask);
            }
        }
    }
    float signMask=ss(pix*.6,-pix*.6,d);
    col=mix(col,vec3(3.55,3.65,3.7),ss(33.,45.,f)*signMask);
    col+=star(xy-vec2(-.09,-.004),f,speed,.115)*vanish*(.022+bell(f-23.,3.2)*1.13);
    if(f>=39.)col=title(p,f,col);
    fragColor=vec4(col,dof);
}
