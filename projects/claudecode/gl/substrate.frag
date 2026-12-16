#version 330
// Full-bleed macro of the insertion site, projected into exactly the same plane
// as its source text. The new row is a cut through the darker coating.
in vec2 vPoint;
out vec4 fragColor;
uniform vec3 uOrigin,uRight,uDown;
uniform vec4 uSlot;       // half width, emission, rise, matte
uniform vec4 uOptics;     // source offset, spill, entry light, strength
uniform vec3 uTop,uBottom,uInk,uFace;

float hash12(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
void main(){
    mat2 plane=mat2(uRight.xy-vPoint*uRight.z,uDown.xy-vPoint*uDown.z);
    vec2 p=inverse(plane)*(vPoint*uOrigin.z-uOrigin.xy);
    float px=max(.01,fwidth(p.y));
    float edge=(abs(p.y)-uSlot.x)/px;
    float grain=hash12(floor(vPoint+vec2(36.,21.)))-.5;
    float crossAt=p.x-uOptics.x;
    float wrist=exp2(-pow(abs((crossAt+.18*p.y)/505.),2.));
    float lamp=exp2(-pow(abs((crossAt+.33*p.y)/140.),2.));
    float side=sign(p.y);
    float nearEdge=max(0.,edge);
    float farEdge=max(0.,-edge);
    float line=exp2(-abs(edge-2.)*.38);
    float rim=exp2(-abs(edge-.6)*.18);
    float bounced=exp2(-nearEdge*.018);
    float textureA=hash12(floor(p*vec2(.031,.88)))-.5;
    vec2 centre=(vPoint-vec2(960.,540.))/vec2(1400.,1070.);
    float falloff=clamp(1.-dot(centre,centre)*.62,.0,1.);
    float field=smoothstep(.03,1.,.51+sin(.0024*(p.y+uSlot.z))*.11+wrist*.54-side*.052);
    vec3 graphite=mix(uInk,uFace,field)*(.69+falloff*.31);
    graphite+=wrist*vec3(.11,.097,.083)*uOptics.z;
    graphite+=vec3(.12,.061,.039)*bounced*(.35+.65*wrist)*uSlot.y;
    graphite+=line*(.3+wrist*.38+side*.13)*uOptics.w*vec3(.84,.5,.34);
    graphite+=uOptics.w*rim*lamp*vec3(.7,.5,.29);
    graphite+=(grain*.013+textureA*.009)*(1.-uSlot.w);
    float interior=smoothstep(-1.,1.,p.y/max(10.,uSlot.x));
    vec3 inner=mix(uTop,uBottom,interior);
    inner*=mix(1.,.7+.29*falloff,uSlot.y);
    inner+=vec3(.083,.074,.04)*lamp*uOptics.y;
    float shadow=exp2(-farEdge*.087);
    float deep=exp2(-farEdge*.016);
    inner*=1.-uOptics.w*clamp(shadow*(.54-.25*side)+deep*.24,.0,.93);
    inner+=vec3(.16,.095,.07)*rim*uOptics.w;
    inner+=grain*.018*(1.-uSlot.w);
    vec3 col=mix(inner,graphite,smoothstep(-.6,.6,edge));
    fragColor=vec4(col,1.);
}

