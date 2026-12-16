// The last line of the approval becomes the timestamp.
// One cap height for the thread and the digits in the transition.
uniform sampler2D eastern;
float reading(vec2 pos,vec2 origin,vec2 bounds,float aa) {
    if(any(greaterThan(abs(pos),bounds)))return .0;
    vec2 loc=(pos+origin)/vec2(256.,140.);
    float d=unpackD(textureLod(eastern,loc,.0).rg)*5.;
    return cover(d,aa);
}
float digit(vec2 p,float cc,float digit,float wh,float aa){
    return reading(p-vec2(cc,.0),vec2(10.+digit*19.,42.),vec2(wh,11.),aa);
}
float slideFigure(vec2 p,float at,float x,float y,float a,float aa){
    float y0=15.23*a;
    float soft=aa+1.031*sin(HPI*2.*a);
    float dim=ss(8.15,5.51,abs(p.y));
    return dim*max(digit(p+vec2(.0,y0),at,x,4.479,soft),digit(p+vec2(.0,y0-15.23),at,y,4.479,soft));
}
float minutes(vec2 p,float aa,float f){
    float tick0=curve(2140.,2148.,f,1.56);
    float tick1=curve(2154.,2163.,f,1.57);
    float tick2=curve(2170.,2178.,f,1.71);
    float tick3=curve(2173.,2181.,f,1.62);
    float tick4=curve(2176.,2184.,f,1.61);
    float hrs=slideFigure(p,4.23,8.,9.,tick4,aa);
    float sep=digit(p,10.81,10.,2.55,aa);
    float tens=slideFigure(p,17.29,5.,.0,tick3,aa);
    float singles=f<2150.?slideFigure(p,25.94,7.,8.,tick0,aa):
                   f<2167.?slideFigure(p,25.94,8.,9.,tick1,aa):slideFigure(p,25.94,9.,.0,tick2,aa);
    float am=reading(p-vec2(43.932,.599),vec2(230.,42.),vec2(12.,9.),aa);
    return max(hrs,max(sep,max(tens,max(singles,am))));
}
vec3 offTheClock(vec3 base,vec2 screen,float f,float scale,vec2 home) {
    float shift=curve(2095.,2124.,f,1.928);
    float addTime=curve(2111.,2136.,f,1.83);
    float day=ss(2136.,2201.,f);
    float dusk=ss(2199.,2223.,f);
    float z=1.-.037*day;
    float then=5.46-.115*ss(2042.,2102.,f);
    float zoom=mix(then,7.867,shift)*z;
    float aa=.769*1080./(size.y*zoom);
    vec3 col=base;
    vec2 original=(screen-vec2(.0,14.*then))/then;
    if(f<2116.){
        float out1=ss(2093.,2110.,f-.009*screen.x);
        float out2=ss(2093.,2110.,f+.009*screen.x);
        vec2 p1=original+vec2(8.76,9.1)*out1;
        vec2 p2=original+vec2(-8.76,9.1)*out2;
        float start=reading(p1,vec2(128.,14.),vec2(120.,10.),aa+1.29*out1)*ss(-23.,-25.,p1.x);
        float end0=reading(p2,vec2(128.,14.),vec2(120.,10.),aa+1.29*out2)*ss(40.,41.,p2.x);
        col=mix(col,vec3(.949),max(start*(1.-out1),end0*(1.-out2)));
    }
    float dx=mix(8.251*then,.0,shift)-zoom*31.61*addTime;
    float y=mix(14.*then,-23.,shift)-day*26.;
    vec2 pivot=vec2(dx,y);
    vec2 p=(screen-pivot)/zoom;
    float outgoing=ss(2210.,2221.,f-.005*screen.x);
    float text=reading(p+vec2(0.,6.2*outgoing),vec2(128.,70.),vec2(33.,12.),aa+1.71*outgoing);
    vec2 g=p-vec2(39.19,.0);
    float incoming=ss(2116.,2131.,f-.109*g.x);
    float time0=minutes(g-vec2(4.,4.)*(1.-incoming)+vec2(.0,6.2*outgoing),aa+1.21*(1.-incoming)+1.4*outgoing,f)*incoming;
    vec3 face=mix(vec3(.949),one,shift);
    vec3 numerals=mix(vec3(.713,.877,.992),vec3(.979,.997,1.),ss(2165.,2194.,f));
    col=mix(col,face,text*(1.-outgoing));
    col=mix(col,numerals,time0*(1.-outgoing));
    return col;
}
