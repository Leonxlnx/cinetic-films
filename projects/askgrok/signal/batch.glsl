#include <letters>
uniform sampler2D printroom;
void main(){
    vec2 p=(st-.5)*vec2(1920.,1080.);
    float f=frame;
    vec3 ink=textureLod(printroom,st,.0).rgb;
    float t=ss(1406.,1424.,f-p.x*.009)*(1.-ss(1477.,1494.,f-p.x*.006));
    float text=caption(p-vec2(.0,-91.+28.*(1.-t)),4,12.*(1.-t));
    vec3 black=vec3(.039,.042,.055);
    ink=mix(ink,black,text*t);
    ink+=.0097*(grain(gl_FragCoord.xy+f*.132)-.5);
    fragColor=vec4(ink,1.);
}
