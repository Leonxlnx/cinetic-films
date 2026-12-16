// The last drop lands on a cool pane. Measured in the product plane, the
// moving contact line gathers the smaller drops. Separate paths for the
// incident street, surface light, backlit print and the water's caustic.
in vec2 st;
out vec4 fragColor;
uniform sampler2D memories;
uniform sampler2D card;
uniform mat3 turn;
uniform vec3 camera;
uniform vec4 eye;
uniform vec4 bead;
uniform float clock;
uniform vec2 source;
uniform vec2 jitter;
uniform vec2 outputSize;
const vec2 frame=vec2(1920.,1080.);
vec3 exposed(vec3 x){
 vec3 y=pow(clamp(x,.0,1.),vec3(2.2));
 vec3 a=2.51-y*2.43;
 vec3 b=.03-.59*y;
 return (sqrt(b*b+.56*a*y)-b)/(2.*a);
}
vec3 glass(vec2 p,float m){
 vec2 uv=vec2(.517,.649)+vec2(.61,.86)*p;
 vec3 plate=textureLod(memories,uv,m).rgb;
 float luma=dot(plate,vec3(.2126,.7152,.0722));
 vec3 env=pow(plate,vec3(2.47,2.52,2.37));
 vec3 col=mix(env*vec3(.326,.593,.922),env*vec3(1.113,.585,.229),smoothstep(.461,.779,luma));
 col+=vec3(.001,.007,.024);
 col+=pow(luma,5.)*vec3(.714,.524,.479);
 return col;
}
vec3 shop(vec3 v){
 // The two long soft boxes reflect at different grazing angles.
 float softbox=exp(-sq((v.x+.641*v.y+.57)*27.))*(1.-smoothstep(.491,.782,abs(v.y)));
 float post=exp(-sq((v.x-.68)*13.))*exp(-sq((v.y-.38)*2.71));
 float warm=pow(max(.0,dot(v,normalize(vec3(-.413,-.774,.333)))),121.);
 float rim=exp(-sq((v.y+.111*v.x-.78)*19.));
 return vec3(.024,.077,.136)*(.45+.42*v.x)+
    vec3(1.34,1.56,1.78)*softbox+vec3(.33,.555,.79)*rim+
    vec3(.781,.343,.066)*post+vec3(3.21,2.73,2.12)*warm;
}
float turbulence(vec2 p){
 return .6*noise(.061*p)+.24*noise(.18*p)+.16*noise(1.17*p);
}
// Return n.xy of a weighted layer of beads, geometric coverage and thickness.
vec4 condensation(vec2 pos,float size,float odds,float age,float anti,float move){
 vec2 grid=pos/size;
 vec2 id=floor(grid);
 vec2 seed=rand2(id);
 vec2 c=(seed-.5)*.49;
 float x=hash(id+.33);
 float radius=.061+.204*pow(x,2.714);
 if(seed.x>odds)return vec4(.0);
 float speed=move*pow(x,2.1)*pow(hash(id+.79),3.774);
 float ride=smoothstep(.0,1.4,age);
 vec2 q=(fract(grid)-.5-c);
 float run=speed*(age-.49);
 q.x-=run*.073;
 q.y-=run;
 q.x+=.056*q.y*sin(6.6*x+move*age);
 q.y/=1.+.147*x+.081*move;
 q/=radius;
 float r=length(q);
 float aa=clamp(.65*anti/(size*radius),.031,.54);
 float coverage=1.-smoothstep(1.-aa,1.+aa,r);
 return vec4(q*coverage,coverage,sqrt(max(.0,1.-r*r))*radius*coverage*size);
}
vec3 wet(vec3 bg,vec4 droplet,vec2 p,vec3 d,float density){
 float amount=droplet.z*density;
 if(amount<=.0)return bg;
 vec2 f=droplet.xy;
 float r=length(f);
 vec3 n=normalize(vec3(f,sqrt(max(.013,1.-r*r))));
 vec3 ray=reflect(d,n);
 vec3 env=glass(-.731*f+p*.0008,3.8-.652*min(3.,droplet.w));
 vec3 light=shop(ray);
 float fresnel=.149+.617*pow(1.-sat(dot(-d,n)),2.);
 float surround=exp(-sq((r-.904)*21.));
 float pin=exp(-dot(f+.294,f+.294)*101.);
 float crescent=exp(-sq((r-.668)*14.))*sat(.11+.83*f.y);
 vec3 col=mix(env*.783+.266*bg,light,fresnel);
 col+=vec3(.036,.131,.189)*surround;
 col+=vec3(.374,.671,.841)*pin+vec3(.226,.491,.629)*crescent;
 col+=light*.152;
 return mix(bg,col,amount);
}
vec3 frost(vec2 p,vec3 d,float freq){
 vec2 u=(p-source)*.00113;
 float t=clock-38.75;
 vec2 ray=vec2(.215,-.344)*t+u-d.xy*.34;
 float weather=smoothstep(-.013,.318,t);
 vec3 reflection=glass(ray-vec2(.132,.12),6.12-.769*t);
 float higher=smoothstep(-.8,.7,u.y*3.);
 vec3 warmth=mix(vec3(.021,.0071,.011),vec3(.066,.017,.013),higher);
 vec3 cold=vec3(.008,.027,.063)*(.74+.43*t);
 float vapor=turbulence(.218*p-vec2(.186,-2.14)*t);
 float streak=noise(vec2(.493,.045)*p+vec2(.0,.13*t));
 float marks=.611+.58*vapor+.129*streak;
 vec3 col=reflection*(.416+.251*weather)+cold*marks;
 col+=warmth*(.091+.769*(1.-weather));
 col+=mix(vec3(.012,.036,.047),vec3(.085,.044,.026),sat(.51+u.x))*pow(vapor,1.47);
 float small=1.-smoothstep(.21,.85,freq);
 vec4 top=condensation(p,29.28,.577,t,freq,.281);
 vec4 mid=condensation(p+11.17,9.79,.766,t,freq,.093);
 vec4 bot=condensation(p+83.9,3.361,.897,t,freq,.0);
 vec4 moist=condensation(p+16.9,1.318,.944,t,freq,.0);
 col=wet(col,moist,p,d,small*.317);
 col=wet(col,bot,p,d,.691);
 col=wet(col,mid,p,d,.831);
 col=wet(col,top,p,d,.996);
 float fiber=noise(1.178*p)-.536;
 col+=vec3(.012,.022,.038)*fiber*small;
 float depth=(bead.y-540.)/1920.;
 float distance=length(st*frame-bead.xy)/bead.z;
 col*=1.-.53*exp(-sq(.978*distance))*smoothstep(-.8,-.028,bead.w);
 col+=vec3(.151,.073,.036)*exp(-sq((distance-.966)*11.))*smoothstep(-.499,-.061,bead.w)*(1.-smoothstep(-.049,.079,bead.w));
 return mix(warmth,col,smoothstep(.0,.337,t));
}
float web(vec2 dir,float t){
 // Short prongs of varying lengths around a larger, slower swelling rim.
 float a=atan(dir.y,dir.x);
 float h=.017*sin(7.*a-.784*t)+.039*cos(5.*a+.417*t);
 h+=.051*sin(3.*a-.26*t)+.012*sin(18.*a+.68*t);
 float lobes=.53+.37*sin(14.*a-.232*t)+.243*cos(21.*a+.173*t);
 h+=.173*pow(sat(lobes),3.29);
 h+=.039*noise(17.7*dir);
 return 1.+h;
}
float reach(float t){
 return 25.+44.*sqrt(t+.001)+26.*t+54.*t*t+114.*t*t*t;
}
vec3 design(vec2 p,float m){
 float s=float(textureSize(card,0).x)/3840.;
 vec3 rgb=textureLod(card,.5+p/frame,max(.0,m+log2(s)-.57)).rgb;
 return exposed(rgb);
}
vec3 wash(vec2 p,vec3 ray,float aa){
 float t=max(.0,bead.w);
 vec2 q=p-source;
 float r=length(q);
 vec2 n=q/max(.001,r);
 float phase=reach(t);
 float length0=phase*web(n,t)+.47*turbulence(q);
 float w=8.46+21.*t*t;
 float d=r-length0;
 float tip=d/w;
 float bulk=1.-smoothstep(.05,.242,tip);
 float front=exp(-sq(3.809*(tip+.111)));
 float back=exp(-sq(5.03*(tip+.347)));
 float second=exp(-sq(4.31*(tip+.931)));
 float curl=(.41+.36*noise(.282*q))*(1.-smoothstep(.0,2.08,t));
 // Radial capillary waves disperse and lose energy across the pane.
 float envelope=smoothstep(.0,.17,t)*exp(-1.628*t);
 float phi=.2281*r-11.82*t;
 float wave=sin(phi)+.619*cos(phi*1.728-4.*t);
 wave*=envelope*smoothstep(1.,27.,r)*(1.-smoothstep(-.869,.0,tip));
 vec2 slope=n*(front*.69-back*.826+second*.284+.19*wave);
 slope+=vec2(noise(q*.183)-.5,noise(q*.139+.911)-.5)*(front+back)*.491;
 vec3 normal=normalize(vec3(slope,1.));
 vec3 surface=shop(reflect(ray,normal));
 vec2 bent=p-slope*(9.+37.*t);
 vec3 print=design(p,clamp(log2(aa*2.),.0,2.3));
 vec3 wetPrint=design(bent,clamp(log2(aa*2.)+.82*front,.0,2.3));
 float settle=smoothstep(.479,1.743,t);
 vec3 dry=mix(wetPrint,print,settle*(1.-front));
 float white=.029+.086*smoothstep(.195,.711,t)+.885*smoothstep(.379,1.368,t);
 vec3 ambient=glass((q+49.*slope)*.0057,3.717);
 dry+=ambient*(1.63+8.611*front)*(1.-smoothstep(.285,.793,t));
 dry*=vec3(white,white+.017*(1.-white),white+.039*(1.-white));
 dry*=1.-.848*front-.592*back-.326*second;
 dry*=1.+.691*wave;
 dry+=surface*(.172*wave+.314*front+.276*back+.121*second);
 dry+=vec3(.187,.327,.676)*front*curl;
 dry+=vec3(.057,.119,.242)*exp(-sq((tip+.531)*26.));
 vec3 fog=vec3(.0);
 if(bulk<.999)fog=frost(p,ray,aa);
 vec3 result=mix(fog,dry,bulk);
 // A refracted echo of the street skates over the outer edge.
 vec3 lamps=glass(-n*(.53-.203*tip)+slope*.27,2.7);
 result+=front*lamps*.834;
 result+=surface*.83*exp(-sq((tip-.087)*13.));
 return max(vec3(.0),result);
}
void main(){
 vec3 d=normalize(transpose(turn)*vec3((st-.5-jitter*.5)*frame,-eye.y));
 vec2 p=camera.xy-camera.z*d.xy/d.z;
 float pixel=max(length(dFdx(p)),length(dFdy(p)));
 vec3 surface;
 if(bead.w<.0)surface=frost(p,d,pixel);
 else if(bead.w<2.498)surface=wash(p,d,pixel);
 else surface=design(p,clamp(log2(pixel*2.),.0,2.3));
 float defocus=clamp((camera.z/-d.z-eye.x)/eye.x*37.,-31.,31.);
 float sharp=smoothstep(-1.23,-.187,bead.w);
 fragColor=vec4(surface,defocus*sharp+12.*(1.-sharp));
}
