#version 430
in vec2 st;
out vec2 uv;
out vec3 localPos;
out float face,open;
flat out int plate;
uniform float time;
const float pi=3.14159265359;
float ease(float x,float a,float b,float power){
    float u=clamp((x-a)/(b-a),0.,1.);
    return pow(u,power)/(pow(u,power)+pow(1.-u,power));
}
mat2 turn(float x){return mat2(cos(x),sin(x),-sin(x),cos(x));}
void main(){
    plate=gl_InstanceID;uv=(st-.5)*vec2(1.64,2.34)+.5;
    float j=float(plate);
    float t=time-(2.-j)*.093;
    float peel=ease(t,.04,.913,1.66);
    float pull=ease(t,.082,1.067,1.92);
    open=peel;
    float entry=sin(pi*peel);
    vec3 loc=vec3((uv-.5)*vec2(1.,.5625),0.);
    float edgeSpeed=1.+.42*loc.x;
    float wave=sin(pi*peel)*(.24*sin(st.x*3.6-st.y*2.7+.3*j)+.34);
    float bend=entry*(-.684-.31*st.y+wave*.623);
    float lip=entry*pow(st.y,2.)*.133;
    loc.yz=turn(bend)*loc.yz;
    loc.z-=.21*entry+.048*entry*j;
    loc.z-=lip;
    loc.xz=turn(.39*entry)*loc.xz;
    loc.xy=turn(.074*entry+.042*entry*(j-1.))*loc.xy;
    loc.y-=1.297*pull*(.881+.089*st.x);
    loc.x+=.043*entry+.114*entry*(j-1.);
    float d=1.5+loc.z;
    vec2 shift=loc.xy*vec2(1.,1.7777778)*1.5;
    localPos=loc;
    face=wave+lip;
    gl_Position=vec4(shift*2.,.0,d);
}
