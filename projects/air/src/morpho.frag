#version 330
uniform sampler2D fore;
uniform sampler2D hind;
uniform vec3 light;
uniform vec3 track;
uniform vec3 cursor;
uniform float time;
uniform int shade;
uniform float pigment;
uniform float softness;
uniform float coat;
uniform float saturation;
in vec3 P;
in vec3 N;
in vec2 uv;
in vec3 local;
flat in int kind;
flat in float side;
out vec4 col;
float s(float x){return clamp(x,0.,1.);}
float sq(float a){return a*a;}
float g(float a){return exp(-a*a);}
float hash(vec2 v){vec3 p=fract(vec3(v.xyx)*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
vec3 palette(float excitation,float R,float hue,int i){
 vec3 d=vec3(.039,.039,.135);
 vec3 a=vec3(.055,.078,.515);
 vec3 b=vec3(.051,.315,.953);
 vec3 c=vec3(.015,.777,1.);
 vec3 e=vec3(.58,.991,.996);
 if(i==1){d=vec3(.162,.048,.042);a=vec3(.545,.105,.0);b=vec3(.982,.28,.018);c=vec3(1.,.693,.08);e=vec3(1.,.91,.585);}
 if(i==2){d=vec3(.249,.037,.172);a=vec3(.686,.085,.32);b=vec3(.996,.289,.413);c=vec3(1.,.566,.62);e=vec3(1.,.852,.687);}
 if(i==3){d=vec3(.17,.18,.36);a=vec3(.531,.414,.79);b=vec3(.827,.713,.993);c=vec3(.88,.913,1.);e=vec3(.997,.99,1.);}
 if(i==4){d=vec3(.017,.108,.103);a=vec3(.01,.316,.311);b=vec3(.01,.646,.579);c=vec3(.092,.914,.736);e=vec3(.692,1.,.837);}
 float v=s(excitation+.09*hue);
 vec3 vivid=mix(mix(d,a,smoothstep(.04,.373,v)),b,smoothstep(.32,.54,v));
 vivid=mix(vivid,c,smoothstep(.512,.741,v));
 vivid=mix(vivid,e,smoothstep(.705,1.04,v));
 return vivid;
}
void main(){
 vec3 n=normalize(N),v=normalize(vec3(cursor.yz,3.396)-P);
 vec3 l=normalize(light);
 float vis=dot(n,v);
 vec3 h=normalize(v+l);
 float nl=dot(n,l);
 float highlight=pow(s(dot(n,h)),29.);
 float edge=pow(1.-abs(vis),2.);
 vec3 c;
 float alpha=1.;
 if(shade<2){
  vec4 a=kind==1?texture(fore,uv,softness):texture(hind,uv,softness);
  if(a.a<.02)discard;
  alpha=smoothstep(.024,.75,a.a);
  float small=(a.b-.421);
  float energy=.24*nl+.18*vis+.258*highlight+.33*a.g+.148*small;
  energy+=.044*(1.-uv.y);
  float turn=dot(h,n);
  float heat=sin(9.4*turn-3.74+.04*a.g);
  float wavenumber=uv.x+uv.y*.19;
  float silk=.093*cos(4.9*uv.x+1.6*uv.y-1.6*time)+.05*cos(6.7*uv.y+1.7*uv.x-.43*time);
  float temp=s(energy+.111*heat+.91*silk+.096);
  vec3 ink=vec3(.052,.053,.084)+vec3(.054,.058,.033)*nl+edge*.074;
  vec3 iride=palette(temp,a.r,small,int(pigment+.5));
  if(vis<-.003){
   vec3 dorsal=vec3(.114,.077,.055)+a.g*vec3(.213,.18,.135);
   for(int i=0;i<3;i++){
    vec2 hPos=kind==1?vec2(.814-.039*i,.325+.209*i):vec2(.611-.122*i,.45+.144*i);
    float rad=length((uv-hPos)*vec2(1.,.8));
    dorsal=mix(dorsal,vec3(.069,.052,.044),1.-smoothstep(.068,.069,rad));
    dorsal=mix(dorsal,vec3(.84,.72,.44),g((rad-.057)/.006));
    dorsal+=vec3(.54,.55,.49)*g(rad/.009);
   }
   iride=mix(dorsal,iride,.15);
  }
  c=mix(ink,iride,s(a.r*1.04));
  float rootAO=.63+.37*smoothstep(.023,.16,length(local.xy));
  float castWing=(kind==0?.45*exp(-abs(local.y-.06)/.069):0.);
  c*=rootAO*(1.-castWing);
  c+=small*vec3(.227,.271,.289);
  c+=.072*highlight;
  c=mix(c,vec3(.961,.947,.818),smoothstep(.82,.892,a.b));
  c=mix(c,vec3(.973,.975,.992),coat);
 }else{
  float speck=hash(floor(local.xy*1600.));
  float tex=sin(140.*local.y+.3*sin(local.x*193.));
  c=vec3(.026,.037,.064)+.041*max(0.,nl);
  c+=vec3(.026,.056,.091)*max(0.,nl)*(.3+.7*pow(max(0.,tex),2.));
  c+=(.068+abs(tex)*.024)*speck;
  if(shade==2)c+=vec3(.016,.052,.11)*smoothstep(-.285,.12,local.y)*(.24+.78*speck);
  c+=vec3(.021,.103,.15)*highlight;
  c+=.155*pow(max(0.,dot(n,h)),54.);
  c+=vec3(.09,.13,.17)*edge;
  if(shade==4)c=vec3(.018,.021,.029)+.123*speck+.631*pow(s(dot(n,h)),12.);
  if(shade==5)c*=.58;
 }
 float luma=dot(c,vec3(.2126,.7152,.0722));
 c=mix(vec3(luma),c,saturation);
 col=vec4(clamp(c,.0,1.),alpha);
}
