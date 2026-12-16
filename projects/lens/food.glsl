// A cut through the last stave into a curtain of fresh noodles.
// The source contains a complete, licensed photograph. Ray intersections below
// separate the curved foreground, the moving liquid and the fixed counter.
in vec2 st;
out vec4 fragColor;
uniform mat3 turn;
uniform vec3 camera;
uniform vec4 eye;
uniform vec2 jitter;
uniform vec2 outputSize;
uniform vec4 optics;
uniform float clock;
uniform float advance;
uniform float angle;
uniform sampler2D clean;
uniform sampler2D front;
uniform sampler2D sign;
uniform sampler3D plume;
const vec2 res=vec2(960.,640.);
const vec2 middle=vec2(480.,320.);
vec3 reverseProject(vec3 p){
 return vec3(middle+(p.xy-middle)*(1040./(1040.-p.z)),p.z);
}
vec3 plane(vec3 d,float z){return camera+d*((z-camera.z)/d.z);}
vec3 glaze(vec3 s,vec2 p){
 // Warm lantern light and cool shadows. Preserve the blue of the ceramic.
 vec3 c=pow(max(s,vec3(.001)),vec3(3.55,3.35,3.15));
 float light=dot(c,vec3(.2126,.7152,.0722));
 vec3 warm=c*vec3(.525,.471,.447);
 warm=mix(warm,vec3(light*.48),.17);
 warm+=vec3(.0019,.006,.013)*(1.-s.r);
 warm+=pow(c.b,4.)*vec3(.095,.12,.136);
 vec2 pt=(p-vec2(407.,275.))/vec2(255.,360.);
 warm*=.43+.75*exp(-dot(pt,pt));
 warm+=vec3(.033,.035,.041)*pow(s.b,5.)*c.r;
 return warm;
}
float vapor(vec2 p,float t,float seed){
 vec2 uv=(p-vec2(111.,39.))/vec2(576.,448.);
 uv.x+=.018*sin(p.y*.025+t*.77+seed);
 uv.y+=.009*cos(t*.85+uv.x*9.);
 float d=texture(plume,vec3(uv,(t-5.12+seed)*.169)).r;
 return d*smoothstep(.03,.24,uv.y)*(1.-smoothstep(.72,.94,uv.y));
}
vec2 ring(vec2 p,float sec,float scale){
 float t=advance-sec;
 if(t<0.||t>1.3)return vec2(0.);
 float r=length(p);
 float q=(r-t*176.)/scale;
 float kick=smoothstep(.0,.06,t)*(1.-smoothstep(.36,1.28,t));
 return normalize(p+vec2(.0001))*sin(q*.58)*exp(-abs(q)*.049)*kick;
}
void main(){
 vec3 d=transpose(turn)*vec3((st-.5-jitter*.5)*vec2(1920.,1080.),-eye.y);
 float t=advance;
 vec3 levelSurface=plane(d,0.);
 float zoom=1.-smoothstep(5.66,6.41,t);
 float pull=smoothstep(5.83,7.26,t);
 float settle=smoothstep(7.46,8.85,t);
 vec2 deep=reverseProject(plane(d,-92.)).xy;
 float bowl=smoothstep(1.18,.87,length((deep-vec2(405.,435.))/vec2(245.,173.)));
 float depth=mix(-91.,-24.,bowl);
 vec2 bg=reverseProject(plane(d,depth)).xy;
 float service=smoothstep(5.936,6.627,t)*(1.-smoothstep(8.635,9.386,t));
 // Temperature-dependent shimmer across the back bowl. Two taps on the
 // advected plume keep the refractive gradient attached to the hot air.
 float heat=vapor(bg,t,.24);
 vec2 slope=vec2(vapor(bg+vec2(2.46,.0),t,.24),vapor(bg+vec2(.0,2.46),t,.24))-heat;
 bg+=slope*vec2(1.614,.884)*service;
 // Clip the liquid to the inside lip of the bowl.
 vec2 liquid=(bg-vec2(412.,424.))/vec2(202.,83.);
 float inside=smoothstep(.998,.925,length(liquid));
 vec2 hit=bg-vec2(430.,426.);
 vec2 r=ring(hit*vec2(1.,1.74),6.77,1.1)+ring((hit-vec2(-41.,9.))*vec2(1.,1.8),7.42,.84);
 r+=ring((bg-vec2(459.,407.))*vec2(1.,1.776),8.061,.766)*.791;
 vec2 u=(bg-vec2(410.,400.))*vec2(.09,.19);
 vec2 currents=vec2(noise(u*.42+t*.37),noise(u*.57-vec2(t*.57,.05)))-.5;
 vec2 bend=(r*1.71+currents*.83)*inside;
 vec2 backUV=bg+bend;
 vec3 back=texture(clean,backUV/res).rgb;
 vec3 food=glaze(back,bg);
 float boils=pow(noise(u+currents+t*.22),14.);
 vec3 cs=vec3(1.,.616,.23);
 food+=cs*inside*(boils*.29+smoothstep(.39,.84,r.y)*.086);
 float glints=smoothstep(.61,.95,back.b)*inside;
 food+=cs*glints*(.11+.18*sin(9.*currents.x+2.25*t));
 vec2 p=levelSurface.xy;
 float bound=smoothstep(502.,222.,p.y);
 float twist=pull*4.9*sin(p.y*.026+t*2.)*smoothstep(241.,319.,p.y);
 float z=(1.-zoom)*bound*(sin(p.y*.032)*2.1-pull*8.6);
 vec3 actual=plane(d,z);
 p=reverseProject(actual).xy;
 // Solve the hanging length after the chopsticks move. The submerged ends stay put.
 float lift=32.*pull-11.*settle+1.94*sin((t-6.1)*4.1)*pull;
 float lengthY=clamp((499.-p.y)/(289.+lift),0.,1.);
 vec2 q=p;
 q.y+=lengthY*lift;
 q.x+=lengthY*(pull*5.6-twist-3.7*settle);
 q.y+=pull*min(.0,q.x-371.)*.013;
 // The loose strand has a delayed first swing and a small second mode.
 // Its transverse offset vanishes at the stick and at the broth.
 float s=clamp((q.y-276.)/183.,.0,1.);
 float own=smoothstep(425.8,438.4,q.x-.117*(q.y-292.));
 float first=sin(5.783*(t-6.407))+.26*sin(11.57*(t-6.412))*.923;
 float after=max(.0,t-7.674);
 float wave=7.76*first;
 wave+=4.34*sin(9.27*after)*exp(-1.67*after);
 wave+=2.23*sin(11.566*(t-6.411))*cos(3.14159265*s);
 float displacement=service*own*pow(max(.0,sin(s*3.14159265)),1.62)*wave;
 q.x-=displacement;
 vec4 ink=texture(front,q/res);
 vec3 strand=glaze(ink.rgb,q);
 // Wet highlights move along the last strand as the neon turns to kitchen light.
 float rightmost=441.74+.112*(q.y-339.);
 float across=(q.x-rightmost)/7.22;
 float onNoodle=smoothstep(1.2,.95,abs(across))*smoothstep(296.,330.,q.y)*(1.-smoothstep(389.,406.,q.y));
 float streak=exp(-sq((across+.32+.12*sin(t*4.2+q.y*.105))*13.5));
 float tiny=noise(q*vec2(2.6,.41));
 strand*=1.+.13*onNoodle*zoom*(tiny-.5);
 strand+=vec3(.68,.56,.27)*(streak*.32*zoom+.13*pow(tiny,11.))*onNoodle;
 // Sauce gathers on the edge and runs down to the liquid line.
 float run=smoothstep(6.383,8.094,t);
 float trail=277.+139.*pow(run,1.63);
 float bright=(q.y-trail);
 float xn=q.x-(449.4+.064*(q.y-342.)+.114*max(.0,q.y-368.));
 float width=2.18+1.94*run;
 float local=sq(xn/width)+sq((bright+1.)/(width*1.521));
 float bead=exp(-.619*local);
 float wet=exp(-sq((xn+1.8)*1.264))*exp(-sq((bright+12.)*.044));
 float catchlight=exp(-sq((xn+1.6)*.743)-sq((bright+.76)*.346));
 float life=smoothstep(6.462,6.728,t)*(1.-smoothstep(7.929,8.146,t));
 strand*=1.-.392*bead*life;
 strand+=vec3(1.,.844,.419)*(.334*wet+.093*bead+1.117*catchlight)*life;
 float m=ink.a;
 // Backlit steam rises behind the suspended noodles. Tangential light
 // catches its folds while their cast shadow stays in the food.
 float folds=length(slope)*service;
 float soft=heat*service;
 food=food*(1.-heat*.142-soft*.248)+heat*vec3(.092,.091,.087);
 food+=vec3(.104,.124,.133)*soft+vec3(.052,.049,.043)*folds;
 vec3 world=mix(food,strand,m);
 vec2 steamAt=reverseProject(plane(d,8.)).xy+vec2(-18.,-7.);
 float steam=0.;
 if(zoom<.999){
  steam=.68*vapor(steamAt,t,.64)+.29*vapor(steamAt+vec2(123.,14.),t,.18);
  steam*=(1.-zoom);
 }
 float bias=.624+.376*smoothstep(.0,83.,abs(q.x-405.));
 float glint=steam*service*bias;
 world*=1.-steam*.19-glint*.179;
 world+=vec3(.073,.087,.094)*steam;
 world+=vec3(.071,.077,.081)*glint;
 float d1=eye.z*(1.-eye.x/max(.1,-(turn*(actual-camera)).z));
 float d0=eye.z*(1.-eye.x/max(.1,-(turn*(plane(d,depth)-camera)).z));
 float coc=mix(d0,d1,m);
 if(t<5.636){
   vec4 lamp=texture(sign,st);
   vec2 gate=vec2(st.x-.5-(st.y-.5)*.064,st.y-.5);
   float path=t-5.352-.071*gate.y-.195*abs(gate.x);
   float field=path+(noise(13.*gate)-.5)*.009;
   float border=smoothstep(-.021,.034,field);
   float h=exp(-sq((field-.008)*47.));
   world=mix(lamp.rgb,world,border);
   world+=h*vec3(.19,.047,.005);
   world+=vec3(.41,.14,.026)*m*exp(-sq((t-5.35)*12.))*onNoodle;
   coc=mix(lamp.a,coc,border);
 }
 fragColor=vec4(max(world,vec3(.00001)),coc);
}
