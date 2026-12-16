#version 330
in vec3 local;
in vec3 wpos;
in vec3 wn;
in vec3 ln;
flat in int kind;
flat in int key;
uniform sampler2D keyboard;
uniform sampler2D mark;
uniform sampler2D displayBuffer;
uniform int flipDisplay;
uniform float fit;
uniform float rim;
uniform vec3 eye;
uniform vec2 hinge;
uniform float keyLight;
uniform float power;
uniform float fade;
uniform vec3 whitebalance;
out vec4 rgba;
float sq(float a){return a*a;}
float g(float a){return exp(-a*a);}
float s(float a){return clamp(a,0.,1.);}
float rn(vec2 p){
 uvec2 h=floatBitsToUint(p+vec2(203.4,110.3));
 uint v=(h.x*33969931u)^(h.y*19349663u);
 v=(v^(v>>16u))*0x7feb352du;
 v=(v^(v>>15u))*0x846ca68bu;
 return float((v^(v>>16u))>>8u)/16777216.0;
}
float rr(vec2 p,vec2 h,float r){
 vec2 b=abs(p)-(h-r);
 return min(max(b.x,b.y),0.)+length(max(b,0.))-r;
}
float mask(float v){
 float d=max(.001,fwidth(v)*.65);
 return 1.-smoothstep(-d,d,v);
}
float box(vec2 a,vec2 b,float h){
 vec2 r=1.-smoothstep(b-h,b+h,abs(a));
 return r.x*r.y;
}
vec3 sky(vec3 r,float rough){
 // banks of white cards, a polarizing flag, a low silver floor
 float q=rough;
 float phi=atan(r.x,r.z)+keyLight;
 float y=r.y;
 float left=cos(phi+1.245);
 float right=cos(phi-1.6);
 float back=cos(phi-3.1);
 float front=cos(phi-.1);
 vec3 c=mix(vec3(.10,.145,.20),vec3(.69,.765,.81),smoothstep(-.8,1.,y));
 c+=vec3(.15,.16,.17)*smoothstep(.0,.97,left)*smoothstep(-.3,.4,y);
 c+=vec3(.34,.36,.38)*smoothstep(.66-q,.86+q,left)*box(vec2(0,y-.42),vec2(1.,.51),.038+q);
 c*=1.-.7*smoothstep(.57-q,.66+q,right)*box(vec2(0,y+.016),vec2(1.,.81),.035+q);
 c+=vec3(.94,.97,.99)*smoothstep(.67-q,.94+q,back)*box(vec2(0,y-.1),vec2(1.,.095),.010+q);
 c+=vec3(.86,.95,1.)*smoothstep(.78-q,.93+q,front)*box(vec2(0,y-.09),vec2(1.,.053),.008+q);
 c+=vec3(.16,.18,.18)*(1.-smoothstep(-.9,-.18+q,y));
 c+=vec3(.3,.31,.3)*smoothstep(.74-q,.83+q,y);
 return c;
}
float usbc(vec2 yz,float z){return rr(yz-vec2(-2.66,z),vec2(1.48,4.52),1.42);}
void main(){
 vec3 n=normalize(wn), L=normalize(ln), v=normalize(eye-wpos);
 vec3 r=reflect(-v,n);
 float nod=s(dot(n,v)),fres=pow(1.-nod,4.2);
 vec3 p=local;
 vec3 c=vec3(.032,.038,.045);
 vec3 light=normalize(vec3(-.72,.79,.43));
 float nl=dot(n,light);
 float keyL=dot(n,normalize(vec3(.63,.39,-.66)));
 float edge=g((n.y-.51)/.27);
 float sparkle=rn(gl_FragCoord.xy)-.5;
 float grain=rn(floor(p.xz*53.)+29.*floor(p.yy*49.))-.5;
 float shine=min(.8,.3+max(0.,nl)*.44+max(0.,keyL)*.24);
 float ao=1.;
 vec3 bounce=vec3(0.);
 float screenLow=smoothstep(-106.,45.,p.z);
 float proximity=1.-smoothstep(-103.,-27.,p.z);
 if(kind==1||kind==2||kind==5||kind==11||kind==12||kind==15||kind==16){
  // top deck, key bevel, trackpad glass and lid aluminum
  bool isLid=kind==12;
  vec3 cobalt=vec3(.735,.823,.896);
  if(!isLid&&kind!=11){
   float d=rr(p.xz-vec2(0,-37.72),vec2(139.62,57.66),6.4);
   float t=rr(p.xz-vec2(0,62.36),vec2(64.23,40.28),5.28);
   if(kind==1){
    if(n.y>.5&&(d<-.21||t<0.)&&p.y>-.6)discard;
    if(p.z>102.8&&abs(p.x)<29.&&p.y>-2.48)discard;
    if(abs(p.x)>149.75){
     float port=p.x<0.?min(min(usbc(p.yz,-65.51),usbc(p.yz,-50.62)),rr(p.yz-vec2(-2.66,-84.),vec2(1.80,8.84),1.79)):length(p.yz-vec2(-3.18,-84.))-2.06;
     if(port<0.)discard;
     ao*=1.-.23*g(port/.102);
     bounce+=vec3(.184)*g((port-.075)/.061);
    }
    ao*=1.-.085*g((d+.13)/1.01);
   }
   if((kind==1||kind==5||kind==16)&&n.y>.65){
    float width=.11+.51*fwidth(t);
    float edgeLight=clamp(.268/width,0.,1.);
    ao*=1.-.37*edgeLight*g(t/width);
    bounce+=vec3(.102)*edgeLight*g((t-.19)/width);
   }
   if(kind==2)ao*=1.-.189*s(-p.y+.08);
   if(kind==16){
    float mid=smoothstep(.0,1.16,-p.y)*(1.-smoothstep(23.,27.5,abs(p.x)));
    ao*=1.-.11*mid;
    bounce+=vec3(.11)*mid*g((p.z-107.19)/.19);
   }
   if(kind==15){
    float row=floor((p.z+93.26)/18.52);
    float shift=row<.5?.5:row<1.5?.0:row<2.5?.5:row<3.5?.75:row<4.5?.25:.0;
    float gap=abs(fract((p.x+137.75)/19.-shift)-.5)*19.;
    float rowedge=abs(fract((p.z+93.26)/18.52)-.5)*18.52;
    float aoKey=mix(.885,1.,smoothstep(8.,9.2,max(gap,rowedge)));
    ao*=.832*aoKey;
   }
   if(hinge.x>.08&&p.y>-.7&&n.y>.3){
    float projected=max(.0,(-hinge.y*.58+.145));
    float underside=clamp(hinge.y,0.,1.);
    float occluder=exp(-max(.0,p.z+104.)/(18.+89.*underside));
    ao*=1.-occluder*(.52+.22*underside);
    bounce+=vec3(.003,.017,.041)*occluder*power;
   }
   if(hinge.x<.4&&hinge.y>.8)ao*=1.-smoothstep(.42,.93,n.y)*clamp(.65-1.6*hinge.x,.0,.65);
  }
  vec3 environment=sky(r,.23);
  float card=.158*g((r.z-.175)/.104)+.106*g((r.x+.34)/.134);
  float tint=.635+.333*shine+.006*n.y;
  c=cobalt*(tint-.12)+environment*.201+card*.27;
  if(kind==5)c=c*.95+vec3(.008,.015,.017)+.04*fres;
  if(kind==11)c*=.90;
  c+=mix(.015,.035,edge)*grain+.007*sparkle;
  c+=vec3(.174,.166,.143)*edge;
  c+=.132*g((n.y-.18)/.171)*(.55+.45*sin(5.*r.x+keyLight));
  c+=.071*g((n.y+.44)/.28);
  if(kind==12){
   float u=(p.y-104.)/108.;
   c+=.046*sky(r,.175)-.064;
   c+=.101*u-.019*p.x/148.;
   c+=.036*g((u-.61+.25*keyLight)/.287);
   float plane=.0067*p.x+.00311*(p.y-104.31)-rim;
   c+=vec3(.075,.078,.073)*g(plane/.356);
   c+=vec3(.041,.046,.054)*g((plane-.284)/.53);
   c-=vec3(.018,.012,.008)*g((plane+.412)/.326);
   c+=.017*sparkle;
  }
  c*=ao;c+=bounce;
  if(isLid&&L.z<-.96){
   vec2 uv=vec2(-p.x/36.91+.5,(104.31-p.y)/45.42+.5);
   if(min(uv.x,uv.y)>=0.&&max(uv.x,uv.y)<=1.){
    float m=texture(mark,uv).r;
    vec3 polished=.085*vec3(.36,.44,.53)+.89*sky(r,.042);
    float env=g((r.y+.62*r.x+keyLight*.38-.08)/.047);
    env=max(env,.81*g((.0067*p.x+.00311*(p.y-104.31)-rim)/.044));
    polished=mix(vec3(.054,.076,.099)+.167*polished,vec3(.74,.795,.847)+.16*polished,env);
    c=mix(c,polished,m);
   }
  }
 }else if(kind==4){
  float depression=smoothstep(.01,.93,-p.y);
  float front=max(.0,n.y);
  vec2 tex=(p.xz+vec2(144.,108.))/vec2(288.,144.);
  float legend=texture(keyboard,tex).r*smoothstep(.77,1.,front);
  float depression2=1.-mix(.335,.232,legend)*depression;
  vec3 charcoal=vec3(.092,.10,.118);
  c=charcoal*(1.02+.078*p.x/145.+.083*p.z/100.);
  c+=.052*sky(r,.43);
  c+=vec3(.041,.045,.059)*pow(s(dot(r,light)),3.);
  c+=vec3(.025,.027,.035)*g((front-.84)/.14);
  c+=.028*grain+.008*sparkle;
  c=mix(c,vec3(.976,.981,.991),legend);
  c*=mix(.42,1.,front)*depression2;
  c*=.98-.26*proximity;
  c+=vec3(.005,.012,.035)*proximity*power;
 }else if(kind==14){
  // LCD sits behind the continuous cover glass. The hardware notch is opaque.
  vec2 center=vec2(0.,110.71);
  vec2 hw=vec2(145.04,94.276);
  vec2 uv=vec2(.5,.5)+vec2(1.,-1.)*(p.xy-center)*.5/hw;
  float rect=rr(p.xy-center,hw,p.y>110.?4.44:0.);
  float notch=rr(p.xy-vec2(0.,204.89),vec2(17.66,6.51),1.62);
  float led=mask(max(rect,-notch))*step(.6,L.z);
  float band=1.;
  if(fit>0.){
   uv.y=(uv.y-.5)*188.552/(290.08*.5625)+.5;
   band=mask(abs(uv.y-.5)-.5);
  }
  vec3 lcd=texture(displayBuffer,clamp(vec2(uv.x,flipDisplay==1?1.-uv.y:uv.y),0.,1.)).rgb;
  lcd=mix(vec3(.006,.007,.009),lcd,band);
  vec3 glossy=sky(r,.005);
  c=vec3(.018,.021,.027)+.004*grain;
  if(p.y<11.17)c+=vec3(.031,.032,.039)*s((p.y+2.)*.082);
  if(length(p.xy-vec2(0.,203.54))<1.6){
   vec2 dist=p.xy-vec2(0.,203.54);
   float q=length(dist);
   c+=vec3(.018,.027,.036)+.093*g((q-1.05)/.12)+vec3(.016,.047,.085)*g(q/.91);
   c+=.53*g(length(dist+vec2(.12,-.31))/.14);
  }
  c=mix(c,lcd*(.982-.124*fres),led*power);
  vec3 bounce=.028*glossy+fres*.176*glossy;
  float line=smoothstep(.61,.86,dot(normalize(r),normalize(vec3(-.92,.88,.36))));
  bounce+=line*.041;
  if(r.y<-.01){
   vec3 intercept=wpos-r*wpos.y/r.y;
   float bed=mask(rr(intercept.xz,vec2(151.,107.),11.));
   float kb=mask(rr(intercept.xz-vec2(0.,-37.7),vec2(138.,57.),5.4));
   float row=floor((intercept.z+93.26)/18.52);
   float shift=row<.5?.5:row<1.5?.0:row<2.5?.5:row<3.5?.75:row<4.5?.25:.0;
   vec2 inKey=vec2(19.,18.52)*(fract(vec2((intercept.x+137.75)/19.-shift,(intercept.y+intercept.z+93.26)/18.52))-.5);
   float keyCap=mask(rr(inKey,vec2(8.23,8.1),1.6));
   bounce=mix(bounce,vec3(.061,.067,.076)*(1.-.85*kb*(.44+.56*keyCap)),bed*(.641-.472*led*power));
  }
  c+=bounce;
  if(fit>0.&&fit<1.)c=mix(c,lcd,(1.-fit)*led);
 }else if(kind==13){
  c=vec3(.028,.035,.041)+.041*sky(r,.09);
 }else if(kind==3){
  c=vec3(.018,.023,.032)+.01*grain;
 }else if(kind==6){
  c=vec3(.63,.47,.29)+.32*sky(r,.035);
 }else if(kind==7){
  c=vec3(.156,.18,.23)+.141*sky(r,.09);
 }else if(kind==8){
  c=vec3(.09,.109,.13)+.29*sky(r,.12);
 }else if(kind==9){
  c=vec3(.067,.074,.084)+.105*sky(r,.18);
 }
 c+=.0052*sparkle;
 c=clamp(c*whitebalance,0.,1.);
 rgba=vec4(c,1.);
}
