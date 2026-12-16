#include <letters>
uniform sampler2D release;
uniform sampler2D single;
uniform sampler2D softNear;
uniform sampler2D softFar;
vec3 navy(vec2 p,float f){
    float adjust=ss(2257.,2319.,f);
    float trail=ss(2334.,2393.,f);
    float twilight=ss(2405.,2432.,f);
    vec3 midnight=vec3(.014,.02,.045)+vec3(.032,.118,.332)*gauss(p/vec2(813.,571.));
    vec3 after=vec3(.009,.013,.028)+vec3(.05,.119,.23)*gauss((p+vec2(.0,84.))/vec2(743.,378.));
    after+=vec3(.006,.061,.164)*gauss((p-vec2(764.,-387.))/vec2(879.,381.));
    vec3 black=vec3(.022,.024,.038)+vec3(.019,.046,.071)*gauss(p/vec2(807.,648.));
    vec3 raw=mix(midnight,after,adjust);
    return mix(raw,black,trail*.76+twilight*.24);
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    float rate=1080./size.y;
    vec3 base=navy(p,f);
    vec3 col=base;

    if(f<2338.){
       vec4 a=textureLod(release,st,0.);
       vec4 b=textureLod(softNear,st,0.);
       vec4 c=textureLod(softFar,st,0.);
       vec3 mist=b.rgb*.139+c.rgb*.544;
       float alive=win(2251.,2278.,2314.,2335.,f);
       col=base*(1.-a.a)+a.rgb;
       col+=vec3(.516,.771,1.)*mist*(1.-.641*a.a)*alive;
       if(f<2262.){
           vec4 foreground=textureLod(single,st,0.);
           float door=2248.82+lin(136.,-136.,p.x)*10.4-1.11*p.y/96.;
           float keep=ss(door+1.,door-4.,f)*cover(rr(p,vec2(136.,96.),23.9),8.);
           col=mix(col,foreground.rgb,keep);
       }
    }
    float squeeze=curve(2335.,2365.,f,2.137);
    float expand=ss(2289.,2344.,f);
    float s=mix(5.711-1.11*expand,1.139-.0432*ss(2353.,2418.,f),squeeze);
    float releaseLine=.0;
    vec2 off=vec2(339.791748*s,4.)*(1.-squeeze);
    vec2 pt=(p-off-vec2(.0,-28.*releaseLine))/s;
    vec2 ink=pt;
    float after=-207.659;
    if(pt.x<after&&f>2304.){
        float at=2313.+ss(-464.,-229.,pt.x)*13.2;
        float arrive=ss(at,at+10.,f);
        float m=trueType(p-off+vec2(.0,28.*releaseLine),8,s,releaseLine*4.15);
        float shine=bell(ink.x+490.-(f-2314.)*12.474-ink.y*.364,36.);
        vec3 toner=mix(vec3(.756,.897,1.),one,ss(2318.,2343.,f));
        vec3 type=mix(toner,one,shine);
        col=mix(col,mix(base,type,m),arrive*(1.-releaseLine)+releaseLine);
    }else if(pt.x>after&&f>2341.){
        float gap=pt.x<258.?0.:1.;
        float at=2353.+gap*5.7+.0064*(pt.x+200.);
        float on=land(at,at+16.,f,2.3);
        float y=18.41*(1.-on);
        float m=trueType(p-off+vec2(.0,28.*releaseLine-y),8,s,releaseLine*4.15+(1.-on)*8.71);
        col=mix(col,one,m*on*(1.-releaseLine));
    }
    if(f>2407.)col=mix(col,base,releaseLine);
    col+=.0091*(grain(gl_FragCoord.xy+f*.026)-.5);
    fragColor=vec4(col,1.);
}
