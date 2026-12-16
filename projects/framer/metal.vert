#version 430
uniform vec2 shiftClip;
in vec3 vertex;
in vec3 normal;
uniform vec3 origin,head,axis,up,eye;
uniform float lens;
out vec3 P;
out vec3 N;
out vec3 local;
void main(){
    P=origin+vertex;N=normal;local=vertex;
    vec3 dir=P-eye;
    vec3 v=vec3(dot(dir,axis),dot(dir,up),dot(dir,head));
    const float a=.024,b=65.;
    gl_Position=vec4(v.x*lens,v.y*lens*1.7777778,v.z*(a+b)/(b-a)-2.*a*b/(b-a),v.z);
    gl_Position.xy+=shiftClip*gl_Position.w;
}
