#version 430
in vec3 P;
in vec3 N;
in vec2 irradiance;
flat in float side;
uniform vec3 eye,sun_vector;
uniform sampler2D stone,portal;
uniform float clock,style,shaft,exposure;
#include "shade.glsl"
out vec4 outColor;
float sq(float z){return z*z;}
float gauss(float x){return exp(-sq(x));}
vec3 lut(float d){
    vec3 a=vec3(11,4,8),b=vec3(46,8,7),c=vec3(122,18,7),u=vec3(235,59,14);
    vec3 f=vec3(251,127,47),g=vec3(255,189,86),h=vec3(255,244,198);
    vec3 red=mix(a,b,smoothstep(-.05,.26,d));
    red=mix(red,c,smoothstep(.15,.55,d));
    red=mix(red,u,smoothstep(.43,.88,d));
    red=mix(red,f,smoothstep(.74,1.22,d));
    red=mix(red,g,smoothstep(1.08,1.75,d));
    return mix(red,h,smoothstep(1.56,2.35,d))/255.;
}
float windowAt(vec3 x,float softness){
  vec2 foot=x.xz-sun_vector.xz*x.y;
  vec2 q=vec2((foot.y+5.)/43.,clamp(x.y/7.6,0.,1.));
  vec2 spans=textureLod(portal,q,0.).rg;
  return smoothstep(-softness,softness,min(foot.x-spans.x,spans.y-foot.x));
}
float scatter(vec3 v){
  float t=min(11.0,length(v)),power=0.;
  float hash=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  const int count=22;
  vec3 ray=normalize(v);
  for(int i=0;i<count;++i){
      float d=(float(i)+.28+.44*hash)*t/float(count);
      power+=windowAt(eye+ray*d,.025+.003*d)*exp(-.10*d);
  }
  return power*t/float(count);
}
void main(){
    bool floorFace=side==0.;
    vec3 n=normalize(N);
    vec3 v=P-eye;
    float dist=length(v);
    vec3 ray=v/dist;
    vec3 light=normalize(sun_vector);
    float z=P.z,y=floorFace?P.x:P.y;
    float profile=y+.26*sin(.55*z+side*1.122+.22*y)+.071*cos(1.7*z-.43*y+side*1.12);
    float bend=profile+.058*sin(3.1*y+z*2.36+P.x)+.037*P.x;
    vec2 uv=vec2(z+.52*P.x,bend);
    vec4 stoneA=texture(stone,uv*vec2(.085,.29))-.5;
    vec4 layer=texture(stone,uv*vec2(.24,.35)+vec2(.37,.69))-.5;
    vec4 gravel=texture(stone,uv*vec2(.83,1.32))-.5;
    vec4 fleck=texture(stone,uv*vec2(1.66,2.62)+vec2(.62,.27))-.5;
    vec4 base=texture(stone,vec2(z*.091+.072*y,profile*.138))-.5;
    float micro=.46*layer.g+.64*gravel.g+.36*fleck.g+.14*gravel.b;
    vec2 st=vec2(z+.32*P.x,bend+.042*stoneA.g+.006*micro);
    vec4 ribs=texture(stone,st*vec2(.11,.257)+vec2(.1,.79))-.5;
    float topo=fwidth(bend);
    float ridge=(.048*sin(135.*bend+1.3*micro)+.025*sin(295.*bend+2.5*stoneA.g))*(1.-smoothstep(.006,.036,topo));
    float bed=(.198*stoneA.a+.18*layer.r+.15*ribs.a+.095*ribs.r+ridge);
    float structure=(.2*base.g+.12*stoneA.g+.29*base.r+.21*base.a);
    float outcrop=texture(stone,st*vec2(.34,.58)).r-.5;
    float rock=(micro*.34+bed+structure+.13*outcrop+.084*fleck.b);
    if(floorFace)rock=.68*gravel.b+.72*fleck.g+.3*layer.g+.31*stoneA.g;
    float visibility=.88*windowAt(P+n*.012,.025)+.12*irradiance.x;
    float sky=irradiance.y;
    float slope=dot(n,light);
    float grazing=pow(max(0.,1.-abs(dot(n,ray))),3.);
    float deep=smoothstep(.16,2.2,P.y);
    float sun=visibility*max(.15,slope);
    float power=.135+.34*sky+.195*slope+.12*deep+.13*grazing+.93*pow(sky,2.)+1.46*sun;
    power+=.10*sin(.8*z+3.2*P.x+P.y*.56);
    power+=.091*gauss((P.y-1.3)/1.7)+.08*(.5+.5*side)*deep;
    power+=.32*gauss((z-5.0)*.62)+.15*gauss((z-17.)*.79);
    if(floorFace)power=.39+.23*sky+1.35*sun+.08*sin(.63*z);
    power*=1.1+.19*sin(1.06*z+.66*y)+.22*smoothstep(1.,5.,dist)+.40*smoothstep(4.,14.,dist);
    float contact=occluded(P);
    if(floorFace){
       float scan=1.68-1.896*(clock-2.90)+.56*(P.x+.69);
       float streak=gauss(scan*5.1)*gauss((z-9.78)*2.1);
       power=mix(power,power*.94+.78*streak+.09*gauss(scan*1.8),smoothstep(2.85,3.8,clock));
    }
    power*=1.-.53*contact;
    float fog=1.-exp(-dist*.039);
    float bounce=smoothstep(.1,.46,sky)*(.15+.3*sun)*grazing;
    float amp=mix(.47,.86,smoothstep(.12,1.35,power));
    vec3 color=lut(max(0.,power*exposure)*(1.+rock*amp)+rock*.057+bounce);
    color+=.065*pow(max(power,0.),.65)*vec3(1.,.83,.77)*rock;
    // Backlit air lifts deep recesses. Keep the ceiling out of the picture.
    vec3 mist=vec3(1.,.39,.075);
    color=mix(color,mist,fog*.64);
    color+=max(color,vec3(.074))*vec3(.18,.34,.59)*smoothstep(.15,.55,sky)*(.27+.6*deep);
    float aerial=scatter(v);
    float glow=1.-exp(-.36*shaft*aerial);
    color=mix(color,vec3(1.,.844,.51),glow*.74)+vec3(1.,.48,.13)*glow*.41;
    outColor=vec4(color,1.);
}
