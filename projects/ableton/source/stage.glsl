uniform mat4 u_cam;
uniform mat4 u_light;
uniform mat4 u_obj;
uniform vec3 u_eye;
uniform vec3 u_key;
uniform float u_focal;
uniform float u_pixel;
uniform float u_b;
uniform float u_hit;
uniform float u_power;
uniform float u_rise;
uniform float u_gold;
uniform float u_twist;
uniform float u_iris;
uniform float u_stop;
uniform float u_mm;
uniform float u_clock;
uniform vec3 u_ink;
uniform vec3 u_offset;
uniform vec3 u_flash;
uniform float u_after;
uniform float u_dust;
uniform float u_harmonic;
uniform float u_boost;
uniform float u_compression;
uniform int u_rows;
uniform int u_magic;
uniform vec2 u_gate;
uniform vec2 u_shift;
uniform float u_dimmer;
uniform float u_extent;
uniform float u_flat;
uniform int u_profile;
const float TAU=6.28318530718;
const float PI=3.14159265359;
float sat(float v){return clamp(v,0.,1.);}
float sqr(float v){return v*v;}
vec3 safe(vec3 v){return max(vec3(0.),v);}
float hash(float n){return fract(sin(n)*43758.5453);}
float hash21(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
vec3 hash33(vec3 p){
 p=fract(p*vec3(.1031,.1030,.0973));
 p+=dot(p,p.yxz+33.33);
 return fract((p.xxy+p.yxx)*p.zyx);
}
// A short lived radial impulse plus edge reflection.
float skin(float r){
 float f=u_hit;
 float dt=f-r*.135;
 float w=.011*sin(dt*94.+.6)*exp(-max(dt,0.)*14.)*smoothstep(-.02,.022,dt);
 float echo=f-(1.85-r)*.138;
 float a=.0047*sin(echo*90.)*exp(-max(echo,0.)*12.)*smoothstep(-.015,.026,echo);
 float d=-.042*exp(-sqr(r/.25)-sqr(f/.035))*smoothstep(-.012,.003,f);
 return (1.-smoothstep(.72,.925,r))*u_power*(d+w+a);
}
float coc(float distance_){
 return clamp(u_iris*(1.-u_stop/max(distance_,.1)),-.05,.05);
}

