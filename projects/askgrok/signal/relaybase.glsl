uniform sampler2D message;
uniform sampler2D ground;
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    vec3 paper=textureLod(ground,st,.0).rgb;
    vec3 ink=textureLod(message,st,.0).rgb;
    float delay=8.15*(1.-min(abs(p.x)/470.,1.))+.53*clamp(p.y/94.4,-1.,1.)+1.4*ss(-11.,11.,p.x);
    float off=ss(451.,453.6,f-delay);
    float sh=win(452.,473.,489.,506.,f);
    float d=rr(p-vec2(.0,41.),vec2(490.,105.),77.);
    vec2 a=vec2(abs(p.x)-419.,p.y-84.);
    float shadow=.147*sh*(.49*bell(d,114.)+.619*gauss(a/vec2(248.,164.)));
    float grey=ss(448.,461.,f);
    float envelope=rr(p,vec2(470.,95.),84.);
    vec3 col=mix(ink,paper,mix(off,ss(450.,459.,f),ss(1.7,58.,envelope)));
    col-=vec3(.77,.74,.51)*shadow;
    fragColor=vec4(col,1.);
}
