#version 430
#include "lens.glsl"
uniform float row,bend,slide,passage;
uniform int overlay;
in vec2 st;
out vec2 uv;
out vec2 local;
out vec3 where;
out vec3 key;
flat out int slot;
float rise(float p){return smoothstep(0.,1.,p);}
void main(){
    float n=float(gl_InstanceID);
    bool swatch=overlay==1;
    float line=swatch?(n<4. ? 10.+n : 13.+n) : n+1.;
    slot=swatch?gl_InstanceID:-1;
    float y=(line-.5+st.y-row)*152.;
    float delta=line-row;
    float side=line<14.5 ? -1. : 1.;
    float rank=mod(n,4.);
    float lift=rise((4.5-abs(delta))/3.2)*passage;
    float wgt=rise(4.5-abs(delta));
    float phase=sin(clamp((delta+4.0)/8.0,0.,1.)*3.14159265);
    float left=464.;
    float x=swatch?left+st.x*2190.:st.x*2420.-280.;
    local=vec2(x,st.y);
    uv=vec2(x/1920.,(line-1.+st.y)/30.);
    float radius=1440.;
    float v=y/radius;
    float a=clamp(v,-1.36,1.36);
    float bow=sin(a)*radius+(v-a)*radius*.11;
    float z=(cos(a)-1.)*radius;
    z-=abs(v-a)*radius*.92;
    vec3 sheet=vec3(x,mix(y,bow,bend),z*bend);
    float roll=0.;
    if(swatch){
        // A hinged return starts after the last quote, so the hexadecimal
        // text keeps its exact original baseline in all eight bands.
        float hinge=1248.+78.*rank;
        float beyond=max(0.,x-hinge);
        float near=max(0.,x-left);
        float crown=clamp(near/(hinge-left),0.,1.);
        roll=lift*(.29+.10*rank);
        sheet.x+=rise(near/380.)*(36.-rank*16.)*lift;
        sheet.y+=lift*(-34.*sin(3.14159*crown)*side+28.*(rank-1.5));
        sheet.z+=.95+lift*(122.+152.*crown+41.*sin(crown*3.14159));
        float angle=lift*(.65+.21*rank);
        sheet.x+=beyond*(cos(angle)-1.);
        sheet.y+=beyond*(.49+.12*rank)*lift*side;
        sheet.z-=beyond*sin(angle);
        // Curl the ink along each long edge.
        sheet.y-=lift*(st.y-.5)*7.;
        sheet.z+=lift*14.*sin(3.14159*st.y);
        sheet.x+=lift*(st.y-.5)*37.*side;
        float phaseOut=rise((abs(delta)-2.4)/2.1);
        sheet.x+=phaseOut*130.*lift;
    }
    sheet.y+=540.;
    key=vec3(lift,wgt,smoothstep(1247.+78.*rank,1253.+78.*rank,x));
    where=sheet;
    gl_Position=project(sheet);
}
