#version 430
in vec3 pos;
in float depth;
in vec3 uvw;
flat in vec3 N;
flat in vec4 dimensions;
flat in vec4 state;
in vec3 shift;
in vec3 wetN;
uniform vec3 eye;
uniform float now,night,body,pulse,water,crest;
out vec4 outColor;
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float line(float d,float w,float aa){return 1.-smoothstep(w-aa,w+aa,d);}
float edge(float d,float w,float aa){return line(d,w,aa)*min(1.,w*1.6/max(aa,.0001));}
float sq(float v){return v*v;}
#include "wet.glsl"
void main(){
    float seed=state.x,kind=state.y,strength=state.z,level=state.w;
    if(strength<.004||night<.0001)discard;
    float ice=shift.x,morph=shift.y;
    bool flank=abs(N.x)>.5;
    float sw=flank?uvw.z:uvw.x;
    float span=flank?dimensions.y:dimensions.x;
    float across=flank?pos.z:pos.x;
    float high=pos.y-dimensions.w;
    float roof=dimensions.z-high;
    vec2 uv=vec2(across,high)/vec2(.041+.028*fract(seed*11.),.042+.03*seed);
    vec2 aa=clamp(.65*fwidth(uv),.012,.81);
    vec2 cell=floor(uv);
    vec2 q=abs(fract(uv)-.5);
    float strip=hash(vec2(cell.y,seed));
    float lamp=hash(cell+10.*seed);
    float lit=step(.51+.31*seed-.32*step(.91,strip),lamp);
    float window=line(q.x,.26+.1*fract(17.*seed),aa.x)*line(q.y,.157+.13*fract(7.*seed),aa.y);
    float edgeLight=edge(abs(roof-.033),.004,max(.002,.57*fwidth(high)));
    float lum=.09+2.25*pow(fract(lamp*3.13),7.);
    lum*=mix(.12,1.,smoothstep(.2,.82,strip));
    float band=mix(.17,window*lit,1.-smoothstep(.44,1.15,max(aa.x,aa.y)));
    vec3 tint=mix(vec3(1.,.24,.043),vec3(1.,.79,.52),smoothstep(.16,.88,seed));
    if(fract(67.*seed)<.13)tint=vec3(.69,.85,.99);
    float ground=exp(-pos.y*3.4);
    vec3 base=mix(vec3(.0005,.001,.002),vec3(.007,.008,.01),seed*.8+.17);
    base*=1.-abs(N.x)*.36-.24*max(0.,-N.z);
    base+=vec3(.027,.008,.001)*ground;
    vec3 col=base+tint*(lum*band+step(.71,fract(seed*9.))*edgeLight*.38);
    if(N.y>.5)col=vec3(.014,.015,.017)*(.4+seed);
    if(kind>.5)col=base*.71;
    if(kind>2.5&&roof<.035)col=vec3(3.2,.056,.003)*(.4+1.1*pow(.5+.5*cos(now*3.+seed*21.),7.));
    vec3 frost=mix(vec3(.08,.31,1.),vec3(.15,.83,1.),.5+.5*cos(pos.z*.63+now*1.04+pos.x*.32));
    frost=mix(frost,vec3(.32,.08,1.),sat(.19+.21*sin(pos.x*.86-now*.8)));
    if(ice>.001){
        float strike=pow(.5+.5*cos(pos.z*1.16+now*4.6-.61*abs(pos.x)),6.);
        float key=.26+.74*level;
        vec3 view=normalize(eye-pos);
        float glancing=pow(1.-abs(dot(N,view)),2.);
        float rim=min(sw,1.-sw)*span;
        float highlight=edge(rim,.007,max(.002,.53*fwidth(sw)*span));
        float crown=edge(abs(roof-.022),.009,max(.002,.56*fwidth(high)));
        vec3 shell=vec3(.002,.003,.008)+frost*(.023+.061*glancing+ground*.049);
        float optics=.25+.75*pow(.5+.5*sin(seed*174.+pos.z*.86-.41*now),2.);
        float roll=exp(-sq((sw-.16)*3.1));
        vec3 panel=shell*optics+frost*(.14*roll+.61*highlight)*(.27+.91*key);
        float movement=sin(high*18.+now*1.4+seed*3.)*.5+.5;
        panel+=frost*exp(-roof*6.)*(.06+.21*strike+.18*pulse);
        panel+=vec3(.64,.88,1.)*crown*(.21+1.73*strike+.4*key);
        panel+=frost*window*.04*movement;
        vec3 nightblue=shell*.52+frost*(lum*band*.77*key+.21*edgeLight+highlight*.068);
        nightblue+=frost*strike*(1.16*edgeLight+.083)*key;
        if(N.y>.5){
            vec2 top=abs(uvw.xz-.5);
            float border=min(.5-top.x,.5-top.y);
            float borderLight=edge(border,.023,max(.004,.45*length(fwidth(top))));
            panel=frost*(.21+level*.46+strike*1.36+pulse*.26)*(1.+borderLight);
            panel+=vec3(.63,.91,1.)*(.052+borderLight*.59+.33*strike);
            nightblue=shell*.35+frost*borderLight*(.056+.48*strike);
        }
        col=mix(col,mix(nightblue,panel,morph),ice);
    }
    float haze=1.-exp(-.027*max(0.,depth-4.));
    vec3 air=vec3(.029,.008,.0017)*exp(-.37*pos.y)+vec3(.002,.003,.006);
    air=mix(air,vec3(.002,.009,.041)*exp(-.21*pos.y),ice);
    col=mix(col,air,min(.992,haze));
    col*=night*strength*body;
    if(shift.z>.001){
        float melt=shift.z;
        float meltLight=smoothstep(.04,.8,melt);
        vec3 n=normalize(mix(N,normalize(wetN),smoothstep(.01,.53,melt)));
        vec3 v=normalize(eye-pos),r=normalize(reflect(-v,n));
        float f=.031+.969*pow(1.-sat(dot(v,n)),5.);
        vec3 lake=wet(r,.36,crest)*f;
        lake+=vec3(.0009,.006,.014)*.61;
        lake*=.85*(.83+.24*pulse);
        col=mix(col,lake,meltLight);
        if(N.y>.5){
            float glimmer=exp(-sq((melt-.49)*4.8))*(.27+.73*abs(n.y));
            col+=vec3(.083,.37,.87)*glimmer*(.41+.38*level);
            col+=vec3(.24,.74,1.)*exp(-sq((melt-.57)*18.))*.28;
        }
    }
    outColor=vec4(clamp(col,vec3(.00008),vec3(18.)),max(.01,depth));
}
