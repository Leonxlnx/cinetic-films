#version 430
#include stage
#include bank
in vec3 v_world;
in vec3 v_normal;
in vec3 v_local;
in vec2 v_data;
in float v_depth;
uniform vec3 u_match;
out vec4 fragColor;

void main(){
 vec3 N=normalize(v_normal);
 vec3 V=normalize(u_eye-v_world);
 if(dot(V,N)<0.)N=-N;
 vec3 L=normalize(u_key);
 float r=length(v_local.xy);
 float z=v_local.z;
 float theta=atan(v_local.y,v_local.x);
 vec2 cylinder=vec2(theta*.15715*r,z);
 vec2 uv=abs(N.z)>.72?v_local.xy:cylinder;
 vec3 grain=noise3(uv*1.22);
 float t=texture(u_noise,uv*vec2(.2,2.4)).r-.5;
 float d=texture(u_noise,uv*.32).r-.5;
 vec3 albedo=vec3(.017);
 float metal=.0,rough=.42,bump=.06,ao=v_data.y;
 float spec=1.;
 int m=int(v_data.x+.1);
 vec3 yellow=u_ink;
 if(m==1){// vulcanized rubber
   albedo=vec3(.008,.008,.009);rough=.63;bump=.13;
 }else if(m==2){// rolled nickel
   albedo=vec3(.51,.54,.56);metal=.94;rough=.23+t*.064;bump=.015;
   if(abs(N.z)>.91){
     N=normalize(N+vec3(v_local.xy*.016*t,0));
   }else N=normalize(N+vec3(0,0,t*.043));
 }else if(m==3){// anodized alloy
   albedo=vec3(.032,.032,.033);metal=.55;rough=.37+t*.09;bump=.106;
 }else if(m==4){// enamel shell
   albedo=yellow*(.93+.065*d);rough=.35;bump=.042;
   ao*=.46+.54*smoothstep(-.519,-.34,z)*(1.-smoothstep(-.19,-.086,z));
   float lng=abs(fract(theta/TAU*8.+1.)-.5);
   ao*=1.-.33*exp(-sqr(lng/.083)-sqr((z+.263)/.148));
   float lines=1.-smoothstep(.0008,.0016,abs(z+.395));
   albedo=mix(albedo,vec3(.016),.8*lines);
 }else if(m==5){// micro-textured coated film
   albedo=vec3(.012,.012,.0135)*(.96+grain.x*.47+d*.22);
   metal=.06;rough=.63+grain.y*.12;bump=.176;spec=.48;
   float border=1.-smoothstep(.00015,.0012,abs(r-.866));
   border+=1.-smoothstep(.00002,.00085,abs(r-.854));
   float notches=abs(fract(144.*theta/TAU+.5)-.5);
   float every4=abs(fract(36.*theta/TAU+.5)-.5);
   float aa=max(.02,fwidth(theta)*23.);
   float tip=every4<.1?.844:.86;
   float idx=(1.-smoothstep(.04-aa,.045+aa,notches))*smoothstep(tip-.001,tip+.001,r)*(1.-smoothstep(.887,.889,r));
   albedo=mix(albedo,vec3(.16,.158,.15),sat(.55*border+idx)*.57);
   float rimCast=(1.-smoothstep(.895,.925,r));ao*=.45+.55*rimCast;
   ao*=1.-.67*exp(-sqr(r/(.07+u_rise*.46)))*exp(-u_rise*7.);
 }else if(m==6){// black chrome
   albedo=vec3(.013,.014,.017);metal=.85;rough=.198;bump=.023;
 }else if(m==7){
   albedo=vec3(.14,.155,.16);metal=.92;rough=.31;bump=.057;
 }else if(m==8){// dense ochre felt
   albedo=yellow*(.82+grain.z*.25+d*.12);
   rough=.82;bump=.215;spec=.49;
   ao*=.7+.3*smoothstep(.03,.113,z+u_rise);
 }else if(m==9){
   albedo=yellow;rough=.23;bump=.005;
 }else if(m==10){
   albedo=yellow;rough=.42;bump=.058;spec=.86;
 }else if(m==12){
   albedo=vec3(.57,.252,.035);metal=.84;rough=.22;bump=.014;
 }else if(m==13){
   // A narrow cast edge and fine mould texture catch the sidelight.
   albedo=yellow*(.67+.06*d+.052*grain.y);
   float lift=u_profile==3?1.:1.-smoothstep(.255,.267,v_local.y);
   albedo*=.74+.26*lift;
   rough=.52;spec=.63;bump=.092;
   ao*=.52+.48*smoothstep(-.105,-.027,z);
 }else if(m==14){
   albedo=vec3(.018,.021,.025);metal=.67;rough=.278;bump=.044;
   ao*=.36+.54*smoothstep(-.45,-.17,z);
 }else if(m==15){
   albedo=vec3(.016,.017,.021)*(.89+.133*d+.093*grain.y);metal=.24;rough=.57;bump=.127;
 }else if(m==16){
   albedo=vec3(.038,.041,.046)*(.9+.12*d+.068*grain.y)+yellow*vec3(.17,.18,.19);
   rough=.47;spec=.53;bump=.12;
   ao*=.32+.68*smoothstep(-.18,-.034,z);
 }else if(m==17){
   // A spun yellow worktop that shares an edge with the onscreen velocity fill.
   albedo=vec3(1.,.485,.001)*(.92+.032*d+.034*grain.y);
   rough=.38;spec=.47;bump=.065;
 }else if(m==18){
   albedo=vec3(.013,.014,.016)*(.96+.214*d+.2*grain.y);
   rough=.52;spec=.65;bump=.089;
   ao*=.71+.29*smoothstep(-.085,-.006,z);
 }else if(m==19){
   albedo=yellow;rough=.23;spec=.33;bump=.021;
 }else if(m==20){
   albedo=vec3(.64,.325,.061);metal=.73;rough=.224;bump=.022;
 }else if(m==21){
   albedo=vec3(.39,.381,.36)*(.9+d*.17);rough=.63;metal=.05;bump=.063;
 }else if(m==22){
   albedo=vec3(.041,.045,.045)*(.93+.15*grain.y);
   rough=.44;metal=.52;bump=.073;
 }else if(m==23){
   albedo=vec3(.036,.038,.041)*(.994+.216*grain.y);
   rough=.404;metal=.082;bump=.084;
 }
 N=normalize(N+grain*bump);
 vec3 R=reflect(-V,N);
 float nv=sat(dot(N,V));
 float fres=pow(max(0.,1.-nv),5.);
 float lit=sat(dot(N,L));
 float bias=.0027+u_extent*.00196;
 float shadow=shade(v_world,normalize(v_normal),bias);
 vec3 cooler=normalize(vec3(.8,.34,.24));
 vec3 warm=normalize(vec3(-.42,-.8,.24));
 vec3 rim=vec3(.47,.67,1.)*sat(dot(cooler,N))*.63;
 vec3 bounce=vec3(1.,.734,.41)*sat(dot(warm,N))*.64;
 vec3 key=vec3(1.,.945,.84)*lit*shadow*1.56;
 vec3 base=vec3(.078,.08,.102)*(.76+.24*N.z);
 vec3 illum=key+rim+bounce+base+u_flash;
 vec3 diffuse=max(illum,vec3(0))*albedo*(1.-metal);
 vec3 f0=mix(vec3(.037*spec),albedo,metal);
 vec3 reflection=studio(R,rough)*mix(f0,vec3(.97),fres)*(1.-rough*.61);
 reflection*=.29+.71*shadow;
 vec3 gloss=vec3(1.,.948,.88)*min(15.,ggx(normalize(V+L),N,rough+.16))*f0*.075*lit*shadow;
 vec3 c=ao*(diffuse+reflection+gloss);
 if(m==8)c+=vec3(.58,.307,.022)*pow(max(0.,1.-nv),2.3)*.7;
 if(m==13){
   float lip=u_profile==3?1.:1.-smoothstep(.208,.223,v_local.y);
   float surface=smoothstep(-.139,-.04,z);
   float edge=sqrt(max(0.,1.-nv));
   c+=yellow*(.091+.139*edge+.167*lip)*surface;
 }
 if(m==19)c+=yellow*.75;
 if(m==17){
   c+=vec3(.155,.073,.0004)*ao;
   float anchor=clamp(floor(v_local.x/.96825)+.5,-1.5,1.5)*.96825;
   vec2 local=vec2(abs(v_local.x-anchor),abs(v_local.y));
   vec2 e=abs(local)-vec2(.36,.665);
   float proximity=length(max(e,0.))-.034;
   c*=.58+.42*smoothstep(-.012,.079,proximity);
 }
 if(u_profile==1 && m!=17){
   float bottom=sat(.49-.51*N.z)*(.81+.19*sat(N.y));
   vec3 tint=vec3(1.,.51,.032);
   c+=(.026+.091*metal)*tint*bottom*ao;
   if(m==20||m==2)c+=.045*albedo*(.6+.4*nv);
 }
 const vec3 flatBlack=vec3(.004777,.005182,.005605);
 vec3 flatColor=m==18?flatBlack:vec3(3.41,.497638,0.);
 if(u_profile==2){
    flatColor=(m==13||m==16)?u_match:flatBlack;
    if(m==2 || m==7 || m==14)c+=vec3(.036,.024,.009)*(.56+.44*ao);
    if(m==23)c+=ao*vec3(.023,.026,.031)*(1.43-.8*nv);
 }
 if(u_profile==3 && (m==2||m==7||m==14))c+=vec3(.029,.022,.018)*(.56+.44*ao);
 if(m==8)c*=1.-.41*u_compression*(1.-smoothstep(.018,.054,v_local.z));
 c=mix(c*u_dimmer,flatColor,u_flat);
 fragColor=vec4(clamp(c,vec3(0),vec3(9)),coc(v_depth));
}
