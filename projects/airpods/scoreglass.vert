#version 430
uniform mat4 P,MV,toRing;
uniform float cols,rows,clock,index,lift,drop,wrap,title,drum,low,tone,axisScale,size;
uniform vec3 left,right;
out vec3 local,N,T;
out vec2 surface;
const float tau=6.28318530718;
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
#include "membrane.glsl"
vec3 path(float u,float v){
    if(index>1.5)return membrane(u,sin(v*tau),cos(v*tau));
    float x=(u-.5)*16.8;
    float t=clock;
    float lane=sin(v*tau);
    float side=cos(v*tau);
    vec3 channel=mix(left,right,smoothstep(-1.3,1.3,x));
    float beat=.13*drum+.23*channel.x;
    float freq=.56+.57*channel.y;
    float bright=.23+.47*channel.z;
    float w=(.82+beat)*sin(x*.89-1.82*t-.13)
            +(.34+.23*freq)*sin(x*1.33+t*1.36+1.18)
            +.119*bright*cos(x*2.83-2.95*t+2.42);
    float tilt=axisScale*(.9*sin(.68*x+1.48*t-.41)+.29*cos(1.11*x-.92*t-.13))*(1.-.41*title);
    tilt*=.27+.73*lift;
    float bend=1.13*lane*(1.+.117*sin(x*.93-2.02*t));
    float thickness=.053*side;
    float veil=.078*sin(lane*5.91+t*2.84+x*.88)+.033*bright*sin(lane*15.3-x*1.15+t*2.81);
    float angle=tilt+.12*lane;
    float y=(bend*sin(angle)+(thickness+veil)*cos(angle))*size;
    float z=(bend*cos(angle)-(thickness+veil)*sin(angle))*size;
    float level=-3.25*(1.-lift)-1.51*title;
    float weight=(.17+.83*lift)*(1.-title*.56);
    float depth=-2.03-.71*title+1.24*cos(x*.61+t*.94+.38)*lift;
    vec3 base=vec3(x,level+w*weight+y*(1.-.44*title),depth+z);
    if(wrap<.00001)return base;
    float a=tau*(u+.25);
    float radius=4.26+(.22+beat*.55)*sin(3.*a+1.42*t)+.21*cos(4.*a-.62*t)+.11*sin(6.*a+3.1*t);
    float twist=.69*sin(2.*a+t*1.15)+.37*cos(3.*a-t*1.57);
    float contour=lane*(.93+.18*cos(a*3.+t*2.16));
    float lip=.12*side+.078*sin(5.5*lane+a*3.+2.61*t);
    radius+=size*(contour*cos(twist)+lip*sin(twist));
    float span=size*(contour*sin(twist)-lip*cos(twist))+.73*cos(a*2.-t*.79);
    vec3 ring=(toRing*vec4(radius*cos(a),radius*sin(a),span,1.)).xyz;
    float stage=sin(3.14159265*wrap);
    base.y+=stage*(3.28*sq(2.*u-1.)-.21);
    base.z-=stage*.87;
    return mix(base,ring,wrap);
}
void main(){
    float u=float(gl_VertexID/2)/cols;
    float v=(float(gl_InstanceID)+float(gl_VertexID%2))/rows;
    vec3 loc=path(u,v);
    vec3 along=path(u+.00021,v)-path(u-.00021,v);
    vec3 across=path(u,v+.00029)-path(u,v-.00029);
    local=(MV*vec4(loc,1.)).xyz;
    N=mat3(MV)*normalize(cross(across,along));
    T=mat3(MV)*normalize(along);
    surface=vec2(u,v);
    gl_Position=P*vec4(local,1.);
}
