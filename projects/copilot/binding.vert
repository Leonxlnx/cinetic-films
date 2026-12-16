#version 430
#include "lens.glsl"
uniform sampler2D atlas;
uniform vec4 die;
uniform float unfold,slit,progress;
in vec2 st;
out vec2 uv;
out vec3 where;
out vec3 bend;
float ramp(float v){return smoothstep(0.,1.,v);}
vec2 control(int i){
    vec4 c=texelFetch(atlas,ivec2(i,12+gl_InstanceID),0);
    return mix(c.xy,c.zw,ramp(.31));
}
vec2 cubic(int base,float y){
    float k=1.-y;
    return control(base)*k*k*k+3.*control(base+1)*y*k*k+
           3.*control(base+2)*y*y*k+control(base+3)*y*y*y;
}
// Same authored edge, coordinates and clock as the first pair in press.vert.
// The two rows adjoining each end allow the rounded 2 to overshoot slightly.
vec3 hinge(float v){
    float j=float(gl_InstanceID);
    float k=.5/6.;
    float phase=6.283185*(.5/6.);
    float tilt=sin(phase)*v*v;
    float h=-44.*cos(phase-.73)+103.*v*(1.-v)+12.*cos(v*4.3)-j*14.;
    h+=80.*sin(phase+2.6*v)*v*ramp(.31)+12.*sin(v*4.4)*.41;
    vec3 q=vec3(cubic(gl_InstanceID*8,v),h);
    q.y+=slit+.41*46.*tilt;
    q.x+=.41*47.*tilt;
    q.z+=.41*182.*tilt;
    q.xy=vec2(960.,540.)+(q.xy-vec2(960.,540.))*(1.-q.z/extent.x);
    float p=ramp(progress);
    float lift=sin(3.14159265*p);
    vec3 plane=vec3(die.xy+(vec2(j,v)-.5)*die.zw,0.);
    plane.x+=lift*(97.*sin(v*3.14159265)-48.*v);
    plane.y-=lift*28.*v;
    plane.y+=(1.-p)*die.w*.48*lift;
    plane.z+=lift*(38.*sin(k*5.)+19.+89.*v);
    return mix(plane,q,p);
}
void main(){
    float j=float(gl_InstanceID);
    float v=(st.y*76.-2.)/72.;
    float u=mix(st.x*61.094,74.+st.x*106.,j);
    uv=vec2(u/180.,(31.22+v*77.38)/143.);
    float distance=(u-mix(60.744,72.192,j))*die.w/77.38;
    vec3 axis=normalize(hinge(v+.5/72.)-hinge(v-.5/72.));
    vec3 inPlane=normalize(vec3(axis.y,-axis.x,0.));
    vec3 back=cross(axis,inPlane);
    float delay=1.84*j;
    float p=smoothstep(45.35+delay,57.66+delay,unfold);
    float arc=1.614*p+.34*sin(p*3.14159265)*abs(distance)/740.;
    vec3 direction=inPlane*cos(arc)+back*mix(-1.,1.,j)*sin(arc);
    where=hinge(v)+distance*direction;
    bend=vec3(p,arc,abs(distance));
    gl_Position=project(where);
}
