#version 430
in vec3 plate;in vec3 rgb;in vec3 rank;in float grain;
uniform vec2 resolution;
uniform sampler2D profile;
uniform vec4 box;
uniform float time,opacity,brightness,detour;
uniform int shape;
out vec3 dye;
out float textureMix;
float ramp(float a,float b,float t){return smoothstep(a,b,t);}
float bell(float a,float b,float x){float q=(x-a)/b;return exp(-q*q);}
mat2 rotation(float a){float si=sin(a),co=cos(a);return mat2(co,si,-si,co);}
void main(){
    int c=gl_InstanceID;
    float t=time+(grain-.5)*.0083;
    vec2 uv=plate.xy;
    float air=smoothstep(8.06,9.82,plate.z);
    float x=rgb[c];
    float lum=dot(rgb,vec3(.2126,.7152,.0722));
    float brightnessPhase=lum*.17+air*.097;
    float stagger=.082*sin(12.*uv.x+2.6*uv.y)+.11*uv.x+.14*uv.y+.025*grain;
    float separation=ramp(.1,.79,t-stagger*.74);
    float rise=ramp(.044,.54,t-stagger*.61);
    float curved=ramp(.23,.89,t);
    float turn=ramp(.21,1.66,t);
    float settle=ramp(1.09,2.1,t-stagger*.47);
    float blend=ramp(.48,1.96,t-stagger*.5);
    float seal=ramp(1.75,2.34,t);
    float phase=3.14159265*turn;
    float stretch=sin(phase);
    float tone=mix(lum,x,separation);
    vec3 v=vec3(uv-.5,0.);
    v.y*=.5625;
    float ridge=(tone-.5)*.78+.106*air;
    float roll=sin(6.*uv.x+2.*tone-.81)*.102;
    v.z=rise*((.40+.60*curved)*ridge+roll*(1.-curved));
    float phi=2.24*uv.x+1.876*uv.y+1.15*tone;
    float plane=sin(phi+3.1*t);
    float spread=air*(.87+.28*uv.x)+(1.-air)*(.54+tone*.08);
    float drift=sin(3.14159*separation);
    float key=float(c)-1.;
    if(shape==1){
        float curl=1.66*sin(uv.y*3.12+3.3*t-uv.x*2.6)*stretch;
        v.xz=rotation(curl*.60)*v.xz;
        v.zy=rotation(curl*.56)*v.zy;
    }
    v.y-=rise*(1.-blend)*(.122*air+.056*tone);
    v.y+=stretch*(.076*sin(uv.x*6.+t*4.)+.06*key+.048*plane);
    v.x+=rise*(1.-turn)*(.041*key-.056*spread*plane)*detour;
    v.z+=stretch*.097*sin(4.*uv.y+1.66*uv.x+1.9*t+key*1.21);
    float driftTime=clamp(.27+(1.-uv.y)*.36+.19*tone+.12*grain,.0,1.);
    float arcs=sin(3.14159265*clamp((turn-driftTime*.2)*1.3,0.,1.));
    float dist=pow(abs(uv.x-.5)*2.,2.);
    v.y+=arcs*.064*sin(7.*tone+4.42*uv.x+3.6*t);
    v.z+=arcs*arcs*(.026+.025*dist)*key;
    // A brightness bin is the final depth of a colored sample.
    float hx=(x*255.+grain)/256.;
    float profileValue=textureLod(profile,vec2(hx,.5),0.)[c];
    float rankY=rank[c];
    float bucket=.5-rankY*profileValue;
    v.z=mix(v.z,box.z*(hx-.5),ramp(.68,1.72,t-stagger*.36));
    v.y=mix(v.y,box.w*.5625*bucket,settle);
    v.x*=1.-seal;
    float twist=turn*1.57079633;
    v.xz=rotation(-twist)*v.xz;
    float axis=stretch*(.13-.4*curved);
    v.yz=rotation(axis)*v.yz;
    v.xy=rotation(-.43*stretch)*v.xy;
    float focus=1.54;
    float perspective=focus/max(.1,focus+v.z*(1.-settle));
    float zoom=1.+(.33*drift+.255*stretch)*detour;
    vec2 spot=v.xy*vec2(1.,1.7777778)*perspective*zoom+mix(vec2(.5),box.xy,seal);
    gl_Position=vec4((spot-.5)*2.,0.,1.);
    float scarcity=.61+1.05*grain*grain;
    float scale=resolution.x/512.;
    float diameter=scale*mix(2.42,1.29,rise)*mix(1.,scarcity,rise)*(1.+.22*stretch)*sqrt(perspective);
    float flatten=ramp(1.6,2.27,t);
    diameter=mix(diameter,max(scale*.80,1.8),flatten);
    gl_PointSize=clamp(diameter,1.17,8.);
    float compensation=pow(diameter/gl_PointSize,2.);
    vec3 channel=c==0?vec3(1.,.0,.0):(c==1?vec3(.0,1.,.0):vec3(.0,.0,1.));
    vec3 pigment=c==0?vec3(1.,.085,.024):(c==1?vec3(.023,.87,.61):vec3(.035,.21,1.25));
    vec3 cobalt=vec3(.019,.22,.59)*mix(.42,1.5,tone);
    vec3 color=mix(cobalt,pigment,.12+.88*blend);
    if(shape==1)color=mix(color,pigment,.83);
    float detail=.45+.94*pow(lum,1.17);
    float glint=pow(max(0.,(grain-.85)/.15),5.);
    float lumGain=detail*(.19+glint*3.45)*mix(.30,1.,drift);
    lumGain*=1.22+.64*stretch;
    vec3 latent=color*lumGain;
    vec3 transferred=mix(channel*pow(x,2.24)*.655,latent,rise);
    dye=opacity*brightness*compensation*transferred;
    dye*=mix(1.,.13,settle);
    textureMix=mix(1.,.0,rise);
}
