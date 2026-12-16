#version 330
// x positive along the insect’s right, y positive toward the head.
in vec3 point;
in vec3 attrib;
uniform vec3 track;        // center (normalised picture width), scale
uniform vec3 fold;         // elevation, beat velocity, lag
uniform vec3 cursor;       // depth, horizontal lens shift, vertical lens shift
uniform mat3 rot;
uniform float time;
uniform float ratio;
uniform int shade;
uniform vec3 light;
out vec3 P;
out vec3 N;
out vec2 uv;
out vec3 local;
flat out int kind;
flat out float side;
vec3 wing(vec2 q,float upper,float lr){
 float t=q.x;
 float u=(upper>0.5?.802:.135)-q.y*.8;
 float yaw=(.009+.021*fold.y)*(upper-.86);
 vec2 p=mat2(cos(yaw),sin(yaw),-sin(yaw),cos(yaw))*vec2(t,u);
 float angle=fold.x+lr*.018+fold.z*(u*.77-t*.74-.14*(1.-upper));
 float bend=sin(t*3.14)*(.055+fold.y*.058)+.039*u*t+.0045*sin(29.*atan(u,t+.095)+3.6*t)*smoothstep(.0,.44,t);
 float z=bend-.015*(1.-upper);
 float x=(p.x-.023)*cos(angle)-z*sin(angle);
 float h=(p.x-.023)*sin(angle)+z*cos(angle);
 return vec3(lr*(x+.021),p.y,h);
}
void main(){
 vec3 p,n;
 uv=point.xy;
 kind=int(attrib.z+.5);side=attrib.x;
 if(shade<2){
  float j=attrib.y;float l=attrib.x;
  p=wing(point.xy,j,l);
  vec3 dx=wing(point.xy+vec2(.0009,0),j,l)-p;
  vec3 dy=wing(point.xy+vec2(0,.0009),j,l)-p;
  n=normalize(-l*cross(dx,dy));
 }else{
  p=point;n=attrib;
  kind=shade;
  if(shade==5){
   p.x+=.014*sin(4.72*p.y+time*5.2)*smoothstep(.11,.64,p.y);
   p.z+=.021*cos(5.5*p.y+time*3.6)*smoothstep(.11,.64,p.y);
  }
 }
 local=p;
 p=rot*p*track.z;
 n=rot*n;
 vec3 center=vec3(track.x,track.y,cursor.x);
 p+=center;
 N=n;P=p;
 float z=1.-p.z*.294;
 vec2 xy=(p.xy-cursor.yz)*2.;
 gl_Position=vec4(xy*vec2(1.,ratio),-p.z*.227,z);
}
