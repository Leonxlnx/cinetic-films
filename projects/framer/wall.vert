#version 430
uniform vec2 shiftClip;
in vec3 vertex;
in vec3 normal;
in vec2 illum;
in float bank;
uniform vec3 eye,axis,up,head;
uniform float lens;
out vec3 P;
out vec3 N;
out vec2 irradiance;
flat out float side;
void main(){
    P=vertex;N=normal;
    vec3 ray=P-eye;
    vec3 view=vec3(dot(ray,axis),dot(ray,up),dot(ray,head));
    const float a=.024,b=65.;
    gl_Position=vec4(view.x*lens,view.y*lens*1.7777778,view.z*(a+b)/(b-a)-2.*a*b/(b-a),view.z);
    irradiance=illum;
    side=bank;
    gl_Position.xy+=shiftClip*gl_Position.w;
}
