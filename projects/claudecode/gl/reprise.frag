#version 330
// Preserve the player plot down to each individual acoustic interval. Integrate
// the two surfaces along that signed sample's route from zero to the crest.
in vec2 vPoint;
out vec4 fragColor;
uniform vec3 uOrigin,uRight,uDown;
uniform vec4 uBody; // half span, signed amplitude, elapsed, shutter interval
uniform vec4 uArt;  // stroke, angle, step, glint
uniform sampler2D uPast,uNew,uWave;
void main(){
    const vec2 size=vec2(1920.,1080.);
    vec2 uv=vPoint/size;
    vec3 plate=texture(uPast,uv).rgb;
    vec3 face=texture(uNew,uv).rgb;
    mat2 plane=mat2(uRight.xy-vPoint*uRight.z,uDown.xy-vPoint*uDown.z);
    vec2 p=inverse(plane)*(vPoint*uOrigin.z-uOrigin.xy);
    float h=p.x/uBody.x;
    float x=clamp(.5*h+.5,.0,.999999);
    int n=textureSize(uWave,0).x;
    int i=int(floor(x*float(n)));
    vec4 sound=texelFetch(uWave,ivec2(i,0),0);
    vec4 near=textureLod(uWave,vec2(x,.105),0.);
    vec4 bar=mix(near,sound,uArt.z);
    float tip=p.y<.0?bar.r:bar.g;
    float progress=abs(p.y)/(uBody.y*mix(.898,tip,.78)+.01);
    float signedX=h+uArt.y*p.y/uBody.y;
    float pulse=.088*(bar.b-.4)+.107*(bar.a-.41);
    float side=.131*signedX+.293*abs(signedX);
    float q=.61*min(1.47,progress)+uArt.x*side-pulse;
    q-=.117*exp2(-abs(signedX)*3.3)*exp2(-progress*.57);
    q+=.052*smoothstep(.03,.85,progress)*sign(p.y);
    q=clamp(q,-.13,1.249);
    float d=q-uBody.z;
    float lap=.021+uBody.w*.5;
    float amount=1.-smoothstep(-lap,lap,d);
    vec3 rgb=sqrt(mix(plate*plate,face*face,amount));
    float light=dot(rgb,vec3(.314,.59,.096));
    float coverage=smoothstep(.17,.33,light);
    float dielectric=exp2(-pow(abs(d/(lap*1.14)),2.));
    float accretion=exp2(-abs(d)*9.);
    float edge=exp2(-abs(1.-progress)*3.1);
    float reflection=(.28*dielectric+.22*accretion*edge+.09*accretion)*uArt.w;
    rgb+=coverage*reflection*vec3(1.,.844,.616);
    fragColor=vec4(rgb,1.);
}
