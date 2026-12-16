in vec3 world;
in vec3 normal;
in vec2 disc;
in float relZ;
uniform sampler2D guides;
uniform vec3 spindle;
uniform float turn;
uniform float press;
uniform float shade;
uniform float flash;
uniform float show;
out vec4 color;
float credit(vec2 point){
    vec2 p=point-vec2(.0,1.216);
    vec2 base=point;
    vec2 tangent=vec2(atan(base.x,base.y)*1.26,length(base)-1.26);
    vec2 local=mix(p-vec2(.0,.044),tangent,surge.w)/vec2(1.078,1.);
    vec2 uv=(vec2(101.,528.4)+local*vec2(108.,-108.))/viewport;
    return textureLod(guides,uv,mix(3.2,1.73,press)).g;
}
vec3 sky(vec3 r){
    vec2 uv=vec2(.49+r.y*.46,.251-r.z*.662);
    vec3 image=textureLod(art,vec2(uv.x,1.-clamp(uv.y,.0,.349)),3.63).rgb;
    float sun=exp(-sq((r.z-.063)*12.2)-sq((r.y+.349)*7.5));
    float haze=exp(-sq((r.z-.079)*4.3)-sq((r.y+.349)*2.21));
    vec3 glow=mix(vec3(.39,.024,.021),image*vec3(1.05,.51,.26),.739)+.13*heavens(r.xzy,2.4);
    return glow+sun*vec3(6.72,4.27,1.476)+haze*vec3(.84,.186,.056);
}
void main(){
    vec3 r=norm(world-eye);
    float radius=length(disc);
    vec2 unit=disc/max(.0001,radius);
    vec2 seat=rotated(disc,-turn);
    vec3 N=norm(normal);
    if(dot(N,r)>.0)N=-N;
    // The groove pitch is approximately .21 mm at a 12-inch outside diameter.
    float spacing=radius*725.+.15915494*atan(seat.y,seat.x);
    float rate=max(length(vec2(dFdx(spacing),dFdy(spacing))),.0001);
    float micro=1.-smoothstep(.139,.437,rate);
    float macro=1.-smoothstep(.188,.472,rate*.0734);
    float visible=smoothstep(.367,.376,radius)*(1.-smoothstep(.963,.967,radius));
    float line=sin(spacing*2.*PI);
    vec4 stipple=texture(fields,seat*vec2(3.04,4.87));
    vec4 rough=texture(fields,seat*22.38);
    float medium=cos(spacing*.46115+stipple.x*.59)*macro;
    float ridge=visible*(mix(medium*.027,line*.162,micro)+.031*(rough.x-.5));
    N=norm(N+vec3(unit*ridge,.0));
    vec3 R=reflect(r,N);
    float facing=sat(-dot(N,r));
    float grazing=.036+.912*pow(1.-facing,3.8);
    float scratch=stipple.w;
    float shine=dot(unit,normalize(vec2(.873,.419)+r.xy*.42));
    float streak=exp(-sq(shine*7.9));
    float wedge=exp(-sq(shine*3.12));
    float cutLight=exp(-sq((shine-.11)*51.2));
    float lit=1.-smoothstep(.37,.84,abs(unit.y+.32*unit.x));
    float bands=.314+.54*stipple.g+.34*rough.x+.164*medium;
    float v=.58+.42*(1.-micro*.79);
    float glint=streak*(.341+.134*flash)+wedge*.376+cutLight*.091;
    float height=(.64+.313*line*micro+.060*medium);
    vec3 gap=vinyl(disc,turn,r);
    vec3 tint=mix(vec3(.97,.23,.073),vec3(.117,.273,.792),sat(.51+.64*unit.y));
    vec3 body=gap*.581+vec3(.002,.003,.008);
    body+=tint*glint*height*bands*.417;
    body+=vec3(.831,.952,1.)*cutLight*bands*.021;
    body*=1.-mix(.0,.41,micro)*sq(.5+.5*line)*visible;
    vec3 outside=sky(R);
    vec3 reflection=mix(vec3(.12,.137,.25),outside,shade);
    vec3 c=mix(body,reflection,grazing*(.5+.329*shade));
    c=mix(c,gap,1.-smoothstep(.325,.329,radius));
    c+=tint*.028*scratch;
    vec2 local=seat*1.681;
    vec2 aligned=rotated(r.xy,-turn);
    float extra=1.-press;
    float contact=credit(local-vec2(.027,-.052)*extra);
    float upright=credit(local+vec2(.005,-.011)*extra);
    float reflected=credit(local-aligned*(.096*extra/min(-.073,r.z)));
    float wall=smoothstep(.969,.995,radius);
    c*=1.-extra*.824*contact;
    c*=1.-extra*.33*upright;
    c+=vec3(.022,.016,.018)*reflected*surge.w*extra;
    float edgeLight=exp(-sq((radius-.991)*361.));
    c+=edgeLight*(.082+.47*streak);
    if(relZ<-.001){
        float cutting=exp(-sq((relZ+.023)*472.));
        c*=.56;
        c+=vec3(.115,.076,.056)*(cutting+.26*shine+.18)*(.72+rough.y*.38);
    }
    color=vec4(c*paperShade(world),show);
}
