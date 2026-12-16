#version 430
uniform vec2 shiftClip;
in vec2 origin;
in vec3 speed,timing;
uniform vec3 axis,head,eye,up;
uniform vec2 resolution;
uniform float lens,clock;
out vec2 uv;
out vec3 where;
out vec3 frame;
out vec2 form;
out float opacity;
void main(){
    float t=clock-timing.x;
    vec2 quad=vec2(gl_VertexID%2,gl_VertexID/2)*2.-1.;
    float radius=timing.y;
    float seed=timing.z;
    vec2 p=origin+speed.xy*t*(1.-t*.52);
    float h=.052+speed.z*t-4.164*t*t;
    vec3 loc=vec3(p.x,h,p.y);
    float z=dot(loc-eye,head);
    if(t<.0||h<.044||z<.1||t>.36){
        gl_Position=vec4(0.,0.,2.,1.);
        return;
    }
    vec3 velocity=vec3(speed.x*(1.-t),speed.z-8.328*t,speed.y*(1.-t));
    vec2 course=vec2(dot(velocity,axis),dot(velocity,up));
    float bounce=length(course);
    if(bounce<.001)course=vec2(0.,1.);else course/=bounce;
    float oldRadius=radius;
    radius=max(radius,.98*z/(lens*resolution.x*.5));
    float stretch=1.+(.74*length(velocity)+.57*seed)*exp(-t*18.);
    form=course;
    vec2 corner=vec2(course.y,-course.x)*quad.x+course*(quad.y*stretch);
    where=loc;
    frame=vec3(radius,z,seed);
    uv=quad;
    opacity=smoothstep(.04,.061,h)*smoothstep(.0,.011,t)*min(1.,oldRadius/radius);
    vec3 d=loc-eye;
    vec2 vp=vec2(dot(d,axis),dot(d,up))+corner*radius;
    gl_Position=vec4(vp.x*lens,vp.y*lens*1.7777778,
                     ((65.+.024)*z-2.*.024*65.)/(65.-.024),z);
    gl_Position.xy+=shiftClip*gl_Position.w;
}
