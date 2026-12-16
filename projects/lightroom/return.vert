#version 430
#include "view.glsl"
in vec2 st;
out vec3 localPos;
out vec3 faceNormal;
out vec2 slot;
out float blade;
out float viewZ;
flat out int idx;
uniform float time;
uniform float gap,action,wake,launch,bend,flash,stroke,plane;
const float divider=-2.375;
const float H=3.251;
void main(){
    idx=13-gl_InstanceID;
    float s=idx<7?-1.:1.;
    float j=float(idx%7);
    blade=s*(j+1.);
    float x=(st.x-.5)*68.;
    float hinge=mix(-.098,(j>5.5?H*9.:H)+.23,st.y);
    float rest=j*H+hinge;
    slot=vec2(x,divider+s*rest);
    // The top and bottom rails stop a hundredth of a second apart.
    float delay=.009*float(s>.0);
    float released=1.-smoothstep(.0,1.,(time-delay)/(.324-.009*j));
    float stacking=mix(1.,.248,released);
    float lever=sin(released*3.14159265);
    float track=j*H*stacking;
    float offset=released*(s<.0?10.7:14.5);
    float lift=lever*(.671+.041*j);
    float shock=flash*sin((time-.331)*72.-j*.91);
    float shift=offset+gap+.047*shock;
    float y=divider+s*(track+shift+hinge);
    y+=lever*(.047*x*s+.61)+.063*offset*stroke;
    float depth=(.183*j+.043*s)*(1.-plane);
    vec2 tilt=vec2(-.166*s*released+.042*lever,.21*s*lift);
    float deform=dot(vec2(x,hinge-H*.5),tilt)+x*x*.000238*(1.-plane);
    vec3 n=vec3(tilt.x+.00076*x*(1.-plane),s*tilt.y,-1.);
    vec3 point=vec3(x,y,depth+deform-lift);
    localPos=point;
    faceNormal=normalize(n);
    vec3 view=cameraPoint(point);
    viewZ=view.z;
    gl_Position=vec4(camLens.y*vec2(2.,3.55555556)*view.xy,view.z*1.0001-.30,view.z);
}
