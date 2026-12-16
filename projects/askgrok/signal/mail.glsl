// The same layout at hero size and in delivery. All text sampled in ink space.
// The master is 960 by 920. Its header runs from y=-460 to 80.
uniform sampler2D banner;
uniform sampler2D inkSheet;
uniform sampler2D nameRows;
vec4 measure(int i){return texelFetch(nameRows,ivec2(i,0),0);}
vec4 swatch(int i){return texelFetch(nameRows,ivec2(i,1),0);}
float inkAt(vec2 local,vec2 origin,vec2 dim,float aa){
    if(any(greaterThan(abs(local),dim)))return .0;
    float d=unpackD(textureLod(inkSheet,(origin+local)/vec2(752.,1180.),.0).rg)*16.;
    return cover(d,aa)*ss(16.,11.,aa);
}
float glyphAt(vec2 local,int id,int lane,float aa){
    float x=lane==0?174.:lane==1?352.:543.;
    float width=lane==0?128.:lane==1?32.:112.;
    return inkAt(local,vec2(x,177.+118.*float(id)),vec2(width,55.),aa);
}
vec3 skyPrint(vec2 p,float lod){
    return textureLod(banner,p/vec2(960.,540.)+.5,lod).rgb;
}
vec3 envelope(vec3 c,vec2 p,float a,float aa){
    vec2 h=vec2(13.,10.);
    float d=abs(rr(p,h,3.8))-.93;
    float flap=abs(p.y+.106-(3.15-.682*min(11.9,abs(p.x))))-1.11;
    flap=max(flap,abs(p.x)-11.97);
    return mix(c,vec3(.039,.047,.093),cover(min(d,flap),aa)*a);
}
vec3 captionAddress(vec3 c,vec2 p,int id,float a,float aa){
    if(a<.002)return c;
    vec4 pigment=swatch(id);
    vec2 avatar=p+vec2(132.,.0);
    float circle=length(avatar)-26.;
    vec3 fill=mix(pigment.rgb,one,glyphAt(avatar*1.204,id,1,aa*1.204));
    c=mix(c,fill,cover(circle,aa)*a);
    float who=glyphAt(p-vec2(-91.+pigment.w,.0),id,2,aa);
    return mix(c,vec3(.039,.047,.07),who*a);
}
vec3 buttonMark(vec3 bg,vec2 p,float a,float aa){
    vec2 pt=p;
    float boundary=rr(pt,vec2(169.,44.),44.);
    vec3 ink=vec3(.034,.063,.133);
    float button=inkAt(pt-vec2(-19.,.5),vec2(188.,1121.),vec2(140.,40.),aa);
    vec2 arrow=pt-vec2(116.,1.);
    vec2 q=rot(.78539816)*arrow;
    float head=min(sdBox(arrow+vec2(.0,8.75),vec2(10.2,1.42)),sdBox(arrow-vec2(8.75,.0),vec2(1.42,10.2)));
    float stem=sdBox(q,vec2(12.,1.43));
    float arrowMark=cover(min(head,stem),aa);
    vec3 fill=mix(ink,one,max(button,arrowMark));
    return mix(bg,fill,cover(boundary,aa)*a);
}
vec3 strokeName(vec3 col,vec2 p,int id,float mix0,float aa){
    float delta=abs(mix0);
    vec4 code=measure(id);
    vec4 dye=swatch(id);
    vec2 pt=p-vec2(code.x+code.z,code.y+mix0*78.);
    float blur=3.13*bell(delta-.48,.16)+aa;
    float focus=ss(.79,.19,delta);
    float window=cover(abs(p.y)-44.,4.);
    float print0=glyphAt(pt,id,0,blur)*ss(19.,23.,p.x);
    vec3 ink0=mix(dye.xyz*.815,vec3(.043,.061,.099),ss(39.,8.,p.x));
    return mix(col,ink0,print0*focus*window);
}
vec3 introInk(vec3 col,vec2 local,float aa,int first,float u,float width,float show,float off){
    vec4 metrics=measure(8);
    float l=metrics.x;
    vec2 greeting=local-vec2(l-width,209.+31.*off);
    float title=inkAt(greeting,vec2(376.,59.),vec2(273.,54.),aa+7.*off);
    // Keep a structured primary read. Recipient changes occupy just the trailing name.
    col=mix(col,vec3(.039,.048,.083),title*(1.-off));
    vec2 p=greeting-vec2(l,.0);
    float comma=glyphAt(p-vec2(measure(0).x+measure(0).z,measure(0).y),0,0,aa);
    comma*=ss(18.,13.,p.x)*(first<0?ss(.11,.48,u):1.);
    col=mix(col,vec3(.039,.048,.083),comma);
    if(first>=0&&first<8)col=strokeName(col,p,first,-u,aa);
    if(first<7)col=strokeName(col,p,first+1,1.-u,aa);
    return col;
}
vec3 flatMail(vec3 col,vec2 p,int id,float aa,float level){
    if(p.y<80.)return skyPrint(p+vec2(.0,190.),level);
    vec3 paper=vec3(.996,.996,.993);
    paper=introInk(paper,p,aa,id,.0,measure(id).w,1.,.0);
    return buttonMark(paper,p-vec2(.0,338.),1.,aa);
}
