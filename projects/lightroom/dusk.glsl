// Coordinates use one camera height as the unit and positive y down.
uniform vec3 field,origin;
uniform vec2 res;
uniform int fillKey;
uniform mat3 lens,startLens;
uniform float time,energy,quiet;
uniform sampler2D original,banks,actors,edges,concealed,current;
const vec2 aspect=vec2(1.,.5625);
const float focal=.75;
const float pi=3.14159265359;
const float tau=6.28318530718;
vec3 cameraRay(vec2 screen){
    vec2 p=field.xy+(screen-.5)*field.z;
    return lens*vec3((p-.5)*aspect,focal);
}
vec3 skyRay(vec2 p){return startLens*vec3((p-.5)*aspect,focal);}
vec2 capture(vec3 r){
    vec3 local=transpose(startLens)*r;
    return .5+focal*local.xy/(local.z*aspect);
}
vec4 emitPosition(vec3 p){
    vec3 eye=transpose(lens)*(p-origin);
    vec2 shift=(.5-field.xy)*eye.z;
    vec2 uv=2.*(shift+focal*eye.xy/aspect)/field.z;
    return vec4(uv,eye.z*1.00012-.049,eye.z);
}
vec3 light(vec3 c){
    return mix(c/12.92,pow(max((c+.055)/1.055,vec3(.0)),vec3(2.4)),step(vec3(.04045),c));
}
float sat(float v){return clamp(v,.0,1.);}
float square(float v){return v*v;}
float bell(float x,float s){return exp(-square(x/s));}
// Two soft masks for the reflected light. Like the sky exposure earlier,
// they keep the contrast of the photographed rock under the actual sky.
float flashExposure(){
    return smoothstep(5.47,6.37,time)*(1.-smoothstep(8.271,9.382,time));
}
vec3 revealSky(vec3 c,vec2 p,float sky){
    if(fillKey==0)return c;
    float spot=bell(p.x-.283,.386)*bell(p.y-.127,.246);
    float f=flashExposure()*sky*spot;
    if(fillKey==2)return c*exp2(-2.089*f);
    if(fillKey==3){
        vec3 light=vec3(.317,.285,.239);
        float bounce=1.-smoothstep(.10,.51,max(c.r,c.g));
        return c*exp2(.303*f)+light*f*(.12+.295*bounce);
    }
    return c*exp2(.591*f)+f*vec3(.044,.045,.036);
}
vec3 revealLake(vec3 c,vec2 p){
    if(fillKey==0)return c;
    float spot=bell(p.x-.487,.341)*bell(p.y-.718,.206);
    float light=smoothstep(5.98,6.75,time)*(1.-smoothstep(8.345,9.292,time));
    float protect=smoothstep(.058,.17,c.g);
    float f=spot*light*protect;
    vec3 glow=fillKey==3?vec3(.102,.084,.056):vec3(.083,.088,.071);
    return c*exp2(.236*f)+glow*f*(1.-smoothstep(.341,.77,c.g));
}
vec3 aerial(vec2 p,float blur){
    vec4 chip=textureLod(original,p,blur);
    float right=smoothstep(.57,.94,p.x);
    float sky=chip.a;
    vec2 shift=vec2(.0027+.0041*right,-.00059);
    float t=time-10.;
    float drift=t*smoothstep(.015,.87,time);
    vec2 wind=shift*drift*(.49+.51*right);
    vec4 moving=textureLod(original,p+wind,blur);
    vec3 lit=mix(chip.rgb,moving.rgb,smoothstep(.968,.999,moving.a)*sky);
    vec3 col=light(lit);
    float scale=.93+.072*cos(.42*time-.66);
    float dusk=smoothstep(.01,.36,p.y);
    vec3 blue=vec3(.53,.73,1.11);
    vec3 pink=vec3(1.02,.92,.986);
    vec3 shadow=mix(vec3(.52,.63,1.18),vec3(.68,.75,1.),dusk);
    vec3 tint=mix(shadow,mix(blue,pink,right*.687+.2*dusk),sky);
    float ray=bell(p.x*.57+p.y-.547-.035*sin(.66*time),.175);
    vec3 graded=col*tint*scale+ray*vec3(.003,.004,.007);
    return mix(col,graded,energy);
}
