in vec2 q;
uniform vec3 spindle;
uniform float turn;
uniform float press;
uniform float shade;
uniform float flash;
uniform float show;
out vec4 color;
vec3 table(vec2 p){
    vec2 st=p+vec2(.018,-.012)*progress;
    vec3 printRed=vec3(.895,.031,.011);
    vec3 paper=vec3(1.414,1.31,1.046);
    float crest=p.y+.223*p.x+.046*sin(p.x*3.1+progress*.93)+.71;
    float halfSky=smoothstep(-.05,.05,crest);
    vec3 c=mix(printRed,paper,halfSky);
    float ink=textureLod(fields,st*.997,1.2).r-.5;
    c*=.81+.22*ink;
    return c;
}
void main(){
    vec3 r=gaze();
    vec3 p=eye-r*eye.z/min(-.073,r.z);
    vec3 behind=table(p.xy);
    vec2 shadow=p.xy-spindle.xy-vec2(.083,-.066);
    float contact=length(shadow)-1.681;
    behind*=1.-.73*(1.-smoothstep(-.21,.153,contact))*show;
    behind*=1.-.18*exp(-sq(contact*3.2))*show;
    vec3 sky=heavens(r.xzy,1.8);
    float y=smoothstep(-.12,.31,r.z);
    vec2 uv=vec2(.49+r.y*.46,.251-r.z*.662);
    vec3 image=textureLod(art,vec2(uv.x,1.-clamp(uv.y,.0,.349)),3.93).rgb;
    vec3 near=mix(vec3(.394,.036,.056),vec3(1.316,.842,.637),y);
    float sun=exp(-sq((r.z-.063)*12.2)-sq((r.y+.349)*7.5));
    float haze=exp(-sq((r.z-.079)*4.3)-sq((r.y+.349)*2.21));
    vec3 glow=mix(vec3(.39,.024,.021),image*vec3(1.05,.51,.26),.739)+.13*sky;
    glow+=sun*vec3(6.72,4.27,1.476)+haze*vec3(.84,.186,.056);
    behind=mix(behind,glow,shade)*paperShade(p);
    color=vec4(behind,1.);
}
