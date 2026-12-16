#version 430
#include "view.glsl"
in vec2 st;
out vec2 uv;
out vec3 localPos;
out float face;
flat out int letter;
uniform vec3 arrive;
uniform vec3 top;
uniform vec2 size;
uniform vec3 hinge;
uniform float angle,spread,turn,bend;
uniform vec3 lateral,rising;
uniform int layers;
uniform int mode;
void main(){
    letter=mode==0?gl_InstanceID%3:0;
    int k=mode==0?gl_InstanceID/3:gl_InstanceID;
    float slice=float(k)/max(float(layers)-1.,1.);
    face=slice;
    float left=0.,w=1.;
    if(mode==0){
        left=letter==0?0.:(letter==1?.344:.672);
        w=letter==0?.291:(letter==1?.295:.328);
        uv=vec2(st.x,(st.y+float(letter))/3.);
    }else{
        uv=st;
    }
    vec2 g=st;
    if(mode==0)g=(g-vec2(34./816.,34./1024.))/vec2(748./816.,956./1024.);
    vec2 at=vec2(left+w*g.x,g.y);
    float t=arrive[letter];
    float q=clamp(1.-t,0.,1.);
    float tilted=angle+turn*slice+q*.17;
    vec2 pt=(at-hinge.xy)*size;
    float fold=bend*(pt.x+.025)*(pt.x-.23);
    float thickness=slice*spread;
    float rot=tilted+bend*pt.x*.6;
    vec3 loc=vec3(pt.x,pt.y+q*(1.16+.1*float(letter))*size.y,fold+thickness);
    loc.yz=mat2(cos(q*1.14),sin(q*1.14),-sin(q*1.14),cos(q*1.14))*loc.yz;
    loc.xz=mat2(cos(rot),sin(rot),-sin(rot),cos(rot))*loc.xz;
    loc.xy+=vec2(lateral[letter],rising[letter]);
    vec3 pos=world(top.xy,top.z)+loc;
    localPos=pos;
    gl_Position=project(pos);
}
