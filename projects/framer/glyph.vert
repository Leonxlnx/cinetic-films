#version 430
uniform vec2 shiftClip;
in vec3 vertex;
in vec3 normal;
uniform vec3 origin,localX,localY,localZ;
uniform float magnify;
uniform vec3 head,axis,up,eye;
uniform float lens;
uniform int passId;
uniform vec3 shade_origin,hAxis,vAxis,sunshine;
uniform float shade_scale;
out vec3 P;
out vec3 N;
out vec3 local;
void main(){
    mat3 M=mat3(localX,localY,localZ);
    local=vertex;
    P=origin+M*local*magnify;
    N=M*normal;
    vec3 ray=P-eye;
    vec3 view=vec3(dot(ray,axis),dot(ray,up),dot(ray,head));
    const float a=.024,b=65.;
    vec3 d=P-shade_origin;
    if(passId>0)gl_Position=vec4(dot(d,hAxis)/shade_scale,dot(d,vAxis)/shade_scale,-dot(d,sunshine)*.24,1.);
    else gl_Position=vec4(view.x*lens,view.y*lens*1.7777778,view.z*(a+b)/(b-a)-2.*a*b/(b-a),view.z);
    if(passId==0)gl_Position.xy+=shiftClip*gl_Position.w;
}
