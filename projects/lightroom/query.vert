#version 430
in vec2 st;
out vec2 uv;
out vec3 localPos;
out float openness;
out vec3 paper;
flat out int glyph;
uniform vec4 bounds[10];
uniform float seconds;
uniform int style;
const float pi=3.14159265359;
float ease(float x,float a,float b,float power){
    float u=clamp((x-a)/(b-a),0.,1.);
    return pow(u,power)/(pow(u,power)+pow(1.-u,power));
}
mat2 rotate(float x){return mat2(cos(x),sin(x),-sin(x),cos(x));}
void main(){
    int k=gl_InstanceID;glyph=k;uv=st;
    vec4 box=bounds[k];
    vec2 center=box.xy+.5*box.zw;
    vec2 d=(st-.5)*box.zw*vec2(1.,.5625);
    float idx=float(k);
    bool top=k<3;
    float order=top?.081*idx:.168+.041*(idx-3.);
    float t=seconds-2.696-order;
    float u=ease(t,.0,.857,1.81);
    float v=ease(t,.056,.823,1.61);
    float fly=1.-u;
    float turn=1.-v;
    float aim=.67+.092*idx/9.-.063*float(top);
    float x=abs(center.x-.67);
    float fold=1.19*pow(turn,.94)+.81*sin(pi*turn);
    vec3 loc=vec3(d,.0);
    float curl=sin(pi*turn);
    loc.yz=rotate(-.83*turn-.19*curl)*loc.yz;
    float angle=fold+curl*(st.x-.5)*.51;
    loc.xz=rotate(angle)*loc.xz;
    loc.xy=rotate(-.29*fly+.038*curl*idx)*loc.xy;
    loc.z+=.38*fly+.019*(idx-3.)*fly;
    float zoom=1.86/(1.86+loc.z);
    vec2 base=mix(center,vec2(aim,.807-.056*float(top)),fly);
    base.y+=(top?-.217*x-.154:-.11*x-.035)*sin(pi*fly);
    base.x+=.035*sin(pi*turn);
    vec2 pt=base+loc.xy*vec2(1.,1.7777778)*zoom;
    openness=1.-turn;
    localPos=loc;
    paper=vec3(cos(angle),sin(angle),curl);
    float z=10.+loc.z+float(k)*.004;
    gl_Position=vec4((pt*2.-1.)*z,z*1.01-.12,z);
}
