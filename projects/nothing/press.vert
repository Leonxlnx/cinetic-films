#version 330
in vec3 position;
in vec3 normal;
in vec3 local;
in vec3 surface;
uniform mat3 rot;
uniform vec3 a;
uniform vec2 xy;
uniform float s, focal, shutter, spin, printKey, extend, feed, turn, curl;
uniform vec3 cardOffset;
uniform mat3 cardMat;
centroid out vec3 vNorm;
centroid out vec3 vPos;
centroid out vec3 vLocal;
centroid out vec3 vView;
flat out float vCode;
flat out float vExtra;
mat2 turn2(float d){
    float c=cos(d); float u=sin(d);
    return mat2(c,u,-u,c);
}
void main(){
    vec3 loc=position;
    vec3 n=normal;
    float group=surface.z;
    if(group<.5){
        // Fixed group
    }else if(group<1.5){
        loc.y-=shutter*1.46;
    }else if(group<2.5){
        vec2 d=vec2(-39.12,8.35);
        loc.xy=d+turn2(spin)*(loc.xy-d);
        n.xy=turn2(spin)*n.xy;
    }else if(group<3.5){
        loc.z+=printKey*1.26;
    }else if(group<4.5){
        loc.z+=extend;
    }else if(group<5.5){
        loc=cardMat*loc;
        n=cardMat*n;
        float t=clamp((loc.y+24.68)/49.36,0.,1.);
        loc.z+=curl*t*t;
        n.y-=2.*curl*t/49.36;
        loc+=cardOffset+vec3(0.,feed,0.);
    }
    vNorm=n;
    vPos=loc;
    vLocal=local;
    vCode=surface.x;
    vExtra=surface.y;
    vec3 v=rot*(loc-a);
    float d=focal/s;
    vView=vec3(0.,0.,d)-v;
    float w=d-v.z;
    vec2 p=xy/vec2(960.,-540.)+vec2(-1.,1.);
    vec2 q=v.xy*focal/vec2(960.,540.);
    gl_Position=vec4(p*w+q,w*1.0761246-.4117647*d,w);
}
