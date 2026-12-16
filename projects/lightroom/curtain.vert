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
uniform int upper;
uniform float gap,action,wake,launch,bend,flash,stroke,plane;
const float divider=-2.375;
const float H=3.251;
void main(){
    idx=13-gl_InstanceID-7*upper;
    float s=idx<7?-1.:1.;
    float j=float(idx%7);
    blade=s*(j+1.);
    float x=(st.x-.5)*156.;
    float hinge=mix(-.171,(j>5.5?H*9.:H)+.288,st.y);
    float rest=j*H+hinge;
    slot=vec2(x,divider+s*rest);
    float t=time;
    float launchDelay=.037*j+.009*float(idx<7);
    float release=smoothstep(.0,.68,launch-launchDelay);
    float reset=(1.-smoothstep(.0,.64,action-.026*(4.-j)));
    // Progressive leaves share a narrow edge. Each one follows the pair
    // in front of it with decreasing travel towards the fixed rail.
    float oscillate=sin(63.*t-1.11*j)*.049*flash;
    float advance=(gap+.37*oscillate)*(1.-.048*j)+.033*bend*j;
    float packed=j*H*mix(1.,.218,release);
    float shift=release*(s<.0?11.34:17.1);
    float lifting=sin(3.14159265*release);
    float stack=action-(j*.094+.081*float(s>.0));
    float settle=1.-smoothstep(.0,.83,stack);
    float strafe=(.086+.055*j)*s*settle*x;
    vec2 tilt=vec2((.043+.016*j)*s*bend-.19*s*release,.087*s*settle+.29*lifting*s);
    float y=divider+s*(advance+packed+hinge+shift);
    y+=strafe+(s*.18+.064*j)*oscillate+lifting*x*(.042*s+.006*j);
    float base=.146*j+.057*s;
    float deform=dot(vec2(x,hinge-H*.5),tilt)+x*x*.000238;
    float z=base+deform+(.56+.21*j)*settle-.52*lifting;
    vec3 n=vec3(tilt.x+.00076*x,s*tilt.y,-1.);
    vec3 point=vec3(x,y,z);
    localPos=point;
    faceNormal=normalize(n);
    vec3 view=cameraPoint(point);
    viewZ=view.z;
    gl_Position=vec4(camLens.y*vec2(2.,3.55555556)*view.xy,view.z*1.0001-.30,view.z);
}
