#version 430
in vec2 coord;
uniform float time;
uniform float spine;
uniform float count;
out vec2 uv;
out vec4 paper;
flat out int which;
float cubic(float p){p=clamp(p,0.,1.);return p*p*(3.-2.*p);}
void main(){
    int j=gl_InstanceID/2;
    float side=float(gl_InstanceID%2)*2.-1.;
    float k=float(j)/(count-1.);
    float x0=2.*spine-1.;
    float width=1.-side*x0;
    float x=coord.x;
    float v=coord.y;
    uv=vec2(.5*(1.+x0+side*x*width),v);
    float open=cubic((time-1.812-.487*k-.062*side+.032*(v-.5)*side)/.783);
    float delay=sin(3.14159265*open);
    float a=1.62*open;
    float b=delay*(1.-x)*.31;
    float theta=a+b+.086*delay*(v-.5)*side;
    float curl=sin(3.14159265*x)*delay;
    float dx=width*(1.-(1.-x)*cos(theta));
    float dz=width*(1.-x)*sin(theta)+.041*curl;
    float height=(.5-v)*1.125;
    float zoom=1.001+.031*cubic(time/.94)+.48*cubic((time-1.15)/1.28);
    zoom-=.015*cubic((time-.54)/.49);
    float target=x0*cubic((time-1.29)/1.05);
    float px=x0+side*dx-target;
    float py=height+.049*curl*(.5-v);
    float rot=.082*cubic((time-1.42)/1.1)-.006*cubic((time-.23)/.68);
    vec2 p=mat2(cos(rot),sin(rot),-sin(rot),cos(rot))*vec2(px,py);
    float z=1.975/zoom-dz+.0047*float(j);
    gl_Position=vec4(p.x*1.975,p.y*1.975*1.7777778,z*1.001-.024,z);
    paper=vec4(open,k,theta,x);
    which=j;
}
