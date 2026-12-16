#version 430
uniform mat4 VP;
uniform vec4 source;
uniform float water,cols,rows,extent,amplitude,now,pulse,bass;
uniform int mode;
out vec3 local,N;
out vec4 projected;
out float relief;
const float tau=6.28318530718;
float bell(float x){return exp(-x*x);}
#include "tide.glsl"
float field(vec2 q){
    if(mode==4)return amplitude*pressure(q,now,source,bass,pulse);
    float r=length(q-source.xy);
    float s=length(q-source.zw);
    float mid=length(q);
    float front=cos((r-2.85*now)*2.12);
    float back=cos((s-2.85*now)*2.12);
    float air=.036*sin(2.6*q.y+now*1.15)*sin(2.01*q.x-.66*now)+.011*cos(5.47*q.x+now*3.1+2.*q.y);
    float alpha=.7+.3*bass;
    float wave=.044*sin(9.13*r-now*6.81)*bell(r*.104)+.042*sin(9.13*s-now*6.81)*bell(s*.104);
    float stem=wave*.64+air*.64+(front+back)*.055*alpha+.037*sin(4.34*mid-now*4.);
    if(mode==1){
        float a=r-now*2.7;
        stem=(.139*sin(6.6*a)+.035*sin(11.*a))*bell(a*.52)+air*.12;
    }else if(mode==2){
        float a=atan(q.y,q.x);
        float petal=cos(a*7.+now*.61)*.42+cos(a*4.-now*.82)*.46;
        stem=.132*cos(mid*3.71+petal*2.58-now*4.)+.042*cos(mid*9.5+petal*3.02-now*7.7);
        stem*=smoothstep(.0,.72,mid)+.08;
        stem+=air*.31;
    }else if(mode==3){
        stem=.11*sin(4.89*q.x+sin(2.02*q.y+now)+q.y*.63+now*2.23)+.031*sin(9.7*q.x+3.26*q.y+now*2.61)+air*.26;
    }
    return amplitude*(.96+.12*pulse)*stem;
}
void main(){
    float u=float(gl_VertexID/2)/cols;
    float v=(float(gl_InstanceID)+float(gl_VertexID%2))/rows;
    vec2 p=vec2(u*2.-1.,v*2.-1.);
    vec2 q=p*(.73+.27*p*p)*extent;
    float dy=field(q);
    vec2 eps=vec2(.004,.0);
    float dx=field(q+eps.xy)-field(q-eps.xy);
    float dz=field(q+eps.yx)-field(q-eps.yx);
    N=normalize(vec3(-dx,.008,-dz));
    local=vec3(q.x,water+dy,q.y);
    relief=dy;
    projected=VP*vec4(q.x,water,q.y,1.);
    gl_Position=VP*vec4(local,1.);
}
