uniform sampler2DShadow u_shadow;
uniform sampler2D u_noise;
uniform float u_soft;
float shade(vec3 pos,vec3 n,float bias){
 vec4 wp=u_light*vec4(pos+n*bias,1.);
 vec3 cp=wp.xyz/wp.w*.5+.5;
 if(any(lessThan(cp,vec3(0)))||any(greaterThan(cp,vec3(1))))return 1.;
 float da=0.;
 const vec2 pattern[]=vec2[](
  vec2(-.3717,-.6541),vec2(.1918,.0978),vec2(-.1278,.4815),vec2(.2451,-.3926),
  vec2(.7298,.1276),vec2(-.9249,-.1208),vec2(-.4883,.1126),vec2(.3161,.8504),
  vec2(-.1866,-.2195),vec2(-.6664,.6379),vec2(.7172,-.5492),vec2(-.0331,-.8724));
 int taps=u_soft>1.?12:4;
 for(int k=0;k<taps;++k){
   vec3 q=cp+vec3(pattern[k]*u_soft*.0013,-.00015);
   da+=texture(u_shadow,q);
 }
 return da/float(taps);
}
// Rectangular diffusion panels, floor and negative-fill flags in the virtual studio.
float panel(vec3 r,vec3 dir,vec3 xx,vec2 span,float blur){
 vec3 zz=normalize(dir);
 vec3 yy=normalize(cross(zz,xx));
 vec3 x=normalize(cross(yy,zz));
 float t=dot(r,zz);
 vec2 p=abs(vec2(dot(r,x),dot(r,yy)))/max(.001,t);
 vec2 edge=1.-smoothstep(max(vec2(0),span-vec2(blur)),span+vec2(blur),p);
 return edge.x*edge.y*smoothstep(0.,.26,t);
}
vec3 studio(vec3 r,float gloss){
 vec3 amber=vec3(1.,.451,.095);
 vec3 blue=vec3(.54,.74,1.);
 float k=.015+gloss*.43;
 vec3 s=vec3(.006,.006,.007)+.013*max(r.z,0.);
 s+=panel(r,vec3(-.72,.54,.88),vec3(.97,.2,0),vec2(1.13,.29),k)*vec3(4.6,4.4,4.);
 s+=panel(r,vec3(.83,.78,.21),vec3(.75,-.73,.4),vec2(.8,.061),k*.57)*blue*3.1;
 s+=panel(r,vec3(-1.,-.12,.21),vec3(.0,1.,.1),vec2(.43,.079),k*.69)*amber*3.6;
 s+=panel(r,vec3(.3,-1.,.58),vec3(1.,.3,.22),vec2(.97,.18),k)*vec3(.56,.60,.67);
 s+=panel(r,vec3(-.12,-.86,-.38),vec3(1.,0.,0.),vec2(.3,.56),k)*amber*.17;
 // Long near-vertical strip lights reveal the curved steel posts.
 s+=panel(r,vec3(-.71,-.79,.018),vec3(.11,.0,1.),vec2(.62,.052),k*.49)*vec3(3.21,3.35,3.47);
 s+=panel(r,vec3(.58,-.78,-.31),vec3(.08,-.13,1.),vec2(.86,.111),k*.41)*vec3(1.63,1.431,1.22);
 s+=panel(r,vec3(.77,.46,-.2),vec3(-.09,.11,1.),vec2(.54,.163),k*.6)*vec3(.67,.723,1.116);
 return s;
}
float ggx(vec3 h,vec3 n,float r){
 float hn=max(0.,dot(h,n));
 float e=r*r;
 return (e*e)/max(1e-5,PI*sqr(1.-hn*hn*(1.-e*e)));
}
vec3 noise3(vec2 p){
 return texture(u_noise,p).rgb-.5;
}

