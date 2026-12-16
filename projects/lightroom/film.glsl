uniform float now,flip,density,selected,rollInk,developer;
uniform vec2 solar;
uniform sampler2D clouds;
const float pi=3.14159265359;
float grey(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float sat(float v){return clamp(v,0.,1.);}
float develop(vec2 p){
    float angle=rollInk;
    float x=dot(p-.5,vec2(cos(angle),sin(angle)))-flip;
    return smoothstep(-.075,.074,-x);
}
vec3 reversePlate(vec3 light,float mode){
    // Cool cyan silver salts sit above the warm dye in the negative.
    vec3 c=pow(max(light,0.),vec3(.45));
    float l=grey(c);
    vec3 dye=pow(max(vec3(.015),vec3(1.11,1.04,1.0)-mix(c.bgr,vec3(l),.53)),vec3(1.76));
    vec3 neg=mix(vec3(.0018,.0032,.029),vec3(.79,1.16,1.34),dye*vec3(.86,1.,1.1));
    neg+=vec3(.0,.015,.085)*exp(-55.*(l-.55)*(l-.55));
    return mix(light,neg,mode);
}
// Dense silver-halide negative and its moving developer line.
// The active boundary follows a common projected wave. Film density and
// depth decide when the different surfaces print through it.
float solvent(vec2 p,float depth){
    float sweep=.465*(p.x-.43)-.128*(p.y-.52);
    float meniscus=.018*sin(p.x*6.13+p.y*7.7)-.007*cos(p.y*11.54-p.x*6.33);
    return developer-(.333+.591*depth+sweep+meniscus);
}
vec3 developInk(vec3 c,vec2 p,float depth){
    if(developer<.0)return reversePlate(c,develop(p));
    if(developer>1.67)return c;
    float l=min(1.,sqrt(max(grey(c),0.)));
    float f=solvent(p,depth)-.024*(l-.62);
    float dark=1.-smoothstep(-.077,.084,f);
    vec3 cyan=reversePlate(c,1.);
    float optical=.42+.10*depth;
    cyan=vec3(.0015,.0029,.019)+pow(max(cyan,vec3(.0)),vec3(1.46,1.15,.88))*optical;
    float extra=exp(-92.*(f+.186)*(f+.186))*.88;
    float u=.34*l-f*.29+.28*depth+.16*p.x+.32;
    vec3 dye=.52+.48*cos(6.28318*(u+vec3(.0,.24,.43)));
    vec3 tint=mix(vec3(.016,.03,.21),vec3(.97,1.11,1.45),dye*vec3(.82,.95,1.));
    vec3 dyed=mix(cyan,tint*(.053+l*.082+cyan.g*.57),extra);
    float source=smoothstep(.35,1.21,grey(c))*smoothstep(.65,.94,depth);
    dyed=mix(dyed,vec3(.005,.004,.094),source*.93);
    float line=exp(-abs(f+.011)*94.);
    float edge=exp(-abs(f-.009)*39.);
    vec3 first=vec3(1.9,1.48,.70)*line+vec3(.018,.28,1.26)*edge;
    first*=(.28+.47*l+.82*cyan.r)*(1.-.86*smoothstep(.62,.95,depth));
    return mix(c,dyed,dark)+first;
}
vec3 atmosphere(vec2 p,float shift){
    vec2 ray=(p-solar)*vec2(1.,.5625);
    float r=length(ray);
    vec2 uv=vec2(.59937,.5791)+ray*vec2(.226,.90);
    // Flow is evaluated in cloud space. The measured sun stays fixed.
    vec2 wind=vec2(-.0058,.00175)*(now+shift)*(1.-exp(-r*r*68.));
    vec2 flow=textureLod(clouds,uv*vec2(.71,.91)+wind*.48,2.).rg;
    uv+=wind+flow*wind.y*.45;
    vec3 hdr=max(texture(clouds,uv).rgb,vec3(1.e-5));
    float value=grey(hdr);
    float light=log2(value+.03);
    float form=smoothstep(-1.32,.81,light);
    float upper=smoothstep(.86,.06,p.y);
    vec3 deep=mix(vec3(.034,.32,.71),vec3(.009,.058,.245),upper);
    vec3 ice=mix(vec3(.54,.83,.97),vec3(.092,.65,1.24),upper);
    vec3 col=mix(deep,ice,smoothstep(-2.,-.59,light));
    col=mix(col,vec3(.80,.963,1.12),form);
    col+=pow(max(0.,light+.06),1.25)*vec3(.17,.18,.21);
    col+=vec3(.29,.57,.97)*exp(-r*4.12);
    col+=vec3(1.,.83,.65)*(.14/(.024+r*r*70.)+.43*exp(-r*15.));
    col*=exp2(density);
    vec3 shade=mix(vec3(1.0),vec3(.29,.50,.92),upper*.93);
    col*=shade*mix(.68,1.1,smoothstep(.15,.83,p.y));
    vec3 red=mix(col,vec3(1.04,.033,.031),selected*.45);
    return developInk(red,p,.93+.06*form);
}
