uniform sampler2D work;
uniform sampler2D shadowMap;
uniform sampler2D paths;
uniform sampler2D parallel;
uniform sampler2D faces;
uniform sampler2D palette;
vec4 position(float t,int id){
    float s=clamp((t-408.)*4.,.0,1375.);
    return mix(texelFetch(paths,ivec2(id,int(s)),0),texelFetch(paths,ivec2(id,int(s)+1),0),fract(s));
}
vec3 startPoint(vec4 pos){
    return vec3(pos.xy*1536./(1536.-pos.z),1536./(1536.-pos.z));
}
float lineArt(vec2 pos,vec2 origin,vec2 halfsize,float glow){
    float d=unpackD(textureLod(parallel,(pos+origin)/vec2(816.,394.),0.).rg)*24.;
    float thick=.776*1080./size.y+glow;
    return ss(thick,-thick,d)*cover(sdBox(pos,halfsize),2.);
}
vec3 role(vec3 col,vec2 q,int id,float f,float tone){
    float side=float(2*id-1);
    float delay=3.1*float(id);
    float move=curve(565.,613.,f-delay,1.96);
    float exit0=ss(635.,663.,f-delay);
    if(exit0>.999)return col;
    vec3 anchor=startPoint(position(f,id));
    float horizontal=curve(580.,620.,f-delay*.4,2.1);
    vec2 destination=vec2(455.*side-(id==0?99.:109.),-332.);
    float lift=curve(559.,596.,f-delay*.8,1.58);
    vec2 offset0=vec2(horizontal,lift)*(destination-anchor.xy)+vec2(.0,-119.*sin(lift*PI));
    offset0+=exit0*vec2(id==0?196.:395.,-173.);
    q-=offset0;
    float u=1.;
    float ink0=ss(495.,504.,f-delay*.5);
    if(u<.004)return col;
    vec3 color=texelFetch(palette,ivec2(id==0?4:13,0),0).rgb;
    float zoom=position(f,id).z/1500.;
    float width=(116.+105.*ss(483.,505.,f)-45.*ss(518.,557.,f))*u*(1.+.62*zoom);
    float reveal=ss(496.,521.,f);
    width*=1.-.485*move;
    vec2 shift=vec2(0.,-13.*reveal);
    vec2 normal=(q-shift)/max(1.,width);
    int which=id==0 ? 4:13;
    vec2 offset=vec2(float(which%4),float(which/4));
    vec4 shape=textureLod(faces,(offset+.5+clamp(normal*.753,-.497,.497))/4.,0.);
    float d=.5*unpackD(shape.rg)*width;
    float mark=.2*unpackD(shape.ba)*width;
    float aa=.87*1080./size.y;
    float farAway=ss(.61,.55,max(abs(normal.x),abs(normal.y)));
    float coverage=ss(aa,-aa,d)*farAway;
    float star=ss(497.,508.,f-delay);
    float trail=1.-ink0;
    vec3 surface=color*(.997+.15*dot(normal,vec2(-.3,-1.)));
    surface+=vec3(.93,.99,.96)*airy(d+2.7,2.1)*max(.0,.04-dot(normal,vec2(.26,.65)));
    surface+=.113*bell(normal.y+.29,.115)*bell(normal.x+.17,.29);
    surface+=vec3(.1,.43,.45)*bell(normal.x+.63-.82*reveal,.14)*.48*(1.-reveal);
    surface=mix(surface,vec3(.997),ss(aa,-aa,mark));
    surface+=vec3(.29,.26,.23)*bell(d,7.)*(1.-reveal);
    float text=ss(518.,533.,f-delay);
    float sh=bell(length(q-vec2(.0,33.-17.*move)),93.-48.*move);
    vec3 base=col;
    col*=1.-.138*sh*ink0*tone;
    col=mix(col,surface,coverage*ink0);
    vec3 ink=mix(vec3(.982),vec3(.062,.066,.081),tone);
    float rad=HPI*curve(576.,611.,f-delay*.45,1.57);
    vec2 target=vec2((id==0?166.:193.)*pow(max(.0,sin(rad)),.735),152.*pow(max(.0,cos(rad)),.667));
    target.y+=.0+16.*(1.-text)-14.;
    vec2 cap=q-target;
    float label=lineArt(cap,vec2(id==0?202.:611.,326.),vec2(171.,50.),(1.-text)*7.);
    col=mix(col,ink,.96*text*label);
    return mix(col,base,exit0);
}
vec3 copyBlock(vec3 col,vec2 p,float f,float day) {
    float start=ss(521.,542.,f);
    float expand=curve(535.,563.,f,2.23);
    float end=ss(584.,605.,f);
    float scale=1.+.041*(1.-expand)-.137*ss(566.,593.,f)-.061*end;
    vec2 pt=p/scale;
    float xx=pt.x+193.*expand;
    float entry=ss(522.,537.,f-xx*.013)*ss(602.,586.,f-xx*.015);
    float aura=1.-entry;
    float left=lineArt(vec2(xx,pt.y+8.-19.*aura),vec2(408.,73.),vec2(188.,56.),9.*aura);
    float phase=ss(541.,558.,f-(pt.x-174.)*.021)*ss(600.,585.,f-(pt.x-174.)*.014);
    float trail=1.-phase;
    float right=lineArt(vec2(pt.x-174.-(1.-expand)*195.,pt.y+8.-19.*trail),vec2(408.,199.),vec2(209.,56.),11.*trail);
    vec3 ink=mix(vec3(.99),vec3(.046,.05,.058),day);
    return mix(col,ink,max(entry*left,phase*right));
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    float day=1.;
    vec2 anchor0=vec2(0.),anchor1=vec2(0.);
    vec3 col=vec3(.992,.989,.985);
    for(int k=0;k<2;k++){
        vec3 center=startPoint(position(f,k));
        float side=float(k)*2.-1.;
        vec2 q=p-center.xy;
        if(k==0)anchor0=q;else anchor1=q;
        vec3 tint=k==0?vec3(.174,.169,.003):vec3(.0,.18,.115);
        col-=tint*.45*ss(450.,484.,f)*gauss((q-vec2(163.*side,243.))/vec2(383.,362.));
    }
    float rack=curve(642.,688.,f,1.82);
    vec3 lavender=vec3(.959,.958,.985)-.097*vec3(.86,1.,.04)*gauss((p+vec2(256.,-356.))/vec2(739.,478.));
    lavender-=.087*vec3(.72,.99,.0)*gauss((p-vec2(631.,-182.))/vec2(810.,459.));
    lavender+=.092*gauss((p+vec2(84.,124.))/vec2(362.,301.));
    col=mix(col,lavender,rack);
    if(f>548.){
        float sh=textureLod(shadowMap,st-vec2(3.,24.)/vec2(1920.,1080.),.0).a;
        col-=vec3(.243,.187,.109)*sh*(.22+.78*ss(-164.,438.,p.x));
        col=baseLayer(col,textureLod(work,st,.0));
    }
    col=role(col,anchor0,0,f,day);
    col=role(col,anchor1,1,f,day);
    col=copyBlock(col,p,f,day);
    col+=.0097*(grain(gl_FragCoord.xy+f*.132)-.5);
    fragColor=vec4(col,1.);
}
