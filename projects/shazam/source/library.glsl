uniform sampler2D guides;
uniform sampler2D library;
uniform vec4 droplet;
uniform vec4 hit;
const vec3 coal=vec3(.009,.009,.014);
const vec3 snow=vec3(2.16,2.14,2.19);
const vec3 focusBlue=vec3(.003,.128,1.34);
vec3 cut(vec2 p){
    vec3 plate=texture(guides,p/viewport).rgb;
    float offset=sat(fwidth(p.x)*.74);
    return smoothstep(vec3(mix(.266,.061,offset)),vec3(mix(.704,.966,offset)),plate);
}
vec3 record(vec3 c,vec2 p,vec2 center,float size,float radius,float w){
    vec2 l=p-center;
    vec2 uv=l/size+.5;
    float d=roundDistance(l,vec2(size*.5),radius);
    vec3 pressed=silk(uv,photograph(uv));
    return mix(c,pressed,safe(d,w));
}
vec3 recent(vec2 p,float w,vec3 layer){
    vec3 c=vec3(.006,mix(.128,.018,p.y/954.),1.073);
    float d=roundDistance(p-vec2(203.31,784.45),vec2(180.33,48.91),28.3);
    vec3 front=vec3(.034,.083,1.29);
    c=mix(c,front,safe(d,w));
    c+=vec3(.081,.123,.16)*exp(-sq(d/(.38+w)));
    vec3 type=p.y<741.?vec3(.68,.77,1.974):p.y<770.?vec3(.367,.543,.98):
            p.y<792.?snow:vec3(.741,.762,1.35);
    c=mix(c,type,layer.r);
    return record(c,p,vec2(71.5,784.5),62.,10.79,w);
}
vec3 pill(vec3 c,vec2 p,vec2 size,float w){
    float d=roundDistance(p,size,size.y-.01);
    float offset=roundDistance(p-vec2(.0,1.71),size,size.y-.01);
    c*=1.-.361*exp(-sq(offset*.167));
    c=mix(c,vec3(1.47,1.45,1.646),safe(d,w));
    c+=vec3(.621)*exp(-sq(d/(.47+w)));
    return c;
}
vec3 song(vec2 p,float w,vec3 layer){
    vec3 background=vec3(.906,.904,1.171);
    vec3 c=background;
    if(p.y<210.){
        c=pill(c,p-vec2(52.79,166.56),vec2(29.76,25.72),w);
        c=pill(c,p-vec2(160.1,166.56),vec2(64.07,25.72),w);
        c=pill(c,p-vec2(302.2,166.56),vec2(66.41,25.72),w);
        c=record(c,p,vec2(128.42,166.56),32.42,16.2,w);
        c=record(c,p,vec2(266.87,166.56),32.32,9.37,w);
        c=mix(c,coal,layer.b);
        vec2 cap=p-vec2(220.,32.6);
        float slot=safe(roundDistance(cap,vec2(70.4,20.36),20.31),w);
        c=mix(c,vec3(.005),slot);
        c=mix(c,vec3(.049,.044,.063),notch(cap,vec2(44.,.0),9.2,w));
    }
    float d=roundDistance(p-vec2(220.,325.93),vec2(203.23,61.46),28.47);
    c=mix(c,snow,safe(d,w));
    vec3 type=p.y<328.?coal:vec3(.106,.109,.138);
    c=mix(c,type,1.-pow(1.-layer.g,2.96));
    return record(c,p,vec2(79.41,325.93),87.633,12.41,w);
}
vec3 tabs(vec3 c,vec2 p,float w,vec3 layer){
    float action=marks.y;
    float mode=marks.w;
    float bounce=marks.z;
    vec2 group=p-vec2(180.9,895.22);
    float left=roundDistance(group,vec2(157.196,34.33),34.3);
    float search=length(p-vec2(381.65,895.22))-34.33;
    float d=min(left,search);
    float gloss=(.61+.39*sin(p.x*.02+1.6));
    vec3 tint=mix(vec3(.217,.303,1.417),snow,mode);
    vec3 button=tint+vec3(.018,.014,.006)*gloss;
    float sliding=81.72+action*99.01;
    vec2 spot=p-vec2(sliding,895.22);
    float press=1.-.071*bounce;
    float target=roundDistance(spot,vec2((53.18+11.*sin(3.14159*action)),29.77)*press,29.52*press);
    vec3 shade=mix(vec3(.119,.186,.824),vec3(.631,.657,.749),mode);
    button=mix(button,shade,safe(target,w));
    float sweep=exp(-sq((spot.x*.45+spot.y-12.481+hit.x*147.)*.072));
    float edgeLight=exp(-sq(target*.61));
    button+=vec3(.034,.081,.163)*sweep*edgeLight;
    c*=1.-.268*exp(-sq((d-1.49)*.16));
    c=mix(c,button,safe(d,w));
    c+=vec3(.423,.49,.569)*exp(-sq(d/(w+.523)))*(.55+gloss*.43);
    vec3 tone=mix(vec3(.006,.011,.044),coal,mode);
    vec3 selected=mix(vec3(.001,.036,.823),focusBlue,mode);
    bool isHome=p.x<131.;
    bool isLibrary=p.x>=131. && p.x<230.;
    vec3 ink=mix(tone,selected,isHome?1.-action:isLibrary?action:.0);
    vec2 icon=(p-vec2(81.72,887.42))/12.49;
    float mark=safe(length(icon)-1.,w*.08)*(1.-safe(logotype(icon*vec2(1.,-1.)),w*.08));
    vec2 l=p-vec2(180.73,887.42);
    float base=safe(roundDistance(l-vec2(.65,1.53),vec2(9.54,9.82),2.33),w*.778);
    base+=safe(roundDistance(l-vec2(.648,-10.51),vec2(6.91,.928),.891),w*.792);
    float note=safe(roundDistance(l-vec2(.463,.81),vec2(.916,4.27),.147),w*.783);
    note+=safe(roundDistance(l-vec2(2.16,-2.62),vec2(2.53,1.22),.343),w*.76);
    note+=safe(length((l-vec2(-.916,4.241))*vec2(.864,1.)) - 2.084,w*.773);
    float music=isLibrary?base*(1.-sat(note)):layer.b;
    vec2 badge=rotated(p-vec2(280.1,887.42),.78539);
    float ticket=safe(roundDistance(badge,vec2(12.,7.96),1.173),w);
    ticket*=1.-notch(abs(badge),vec2(12.,.0),2.483,w);
    if(abs(badge.x-4.237)<.754 && abs(fract(badge.y*.227)-.43)<.261)ticket=.0;
    float label=1.-pow(max(.0,1.-layer.r),mix(1.,3.23,mode));
    if(isLibrary){
        vec2 uv=(p-vec2(158.,899.))/vec2(47.,24.);
        label=smoothstep(.226,.741,texture(library,uv).r);
    }
    float paint=max(max(label,music),max(mark,ticket));
    return mix(c,ink,1.-pow(max(.0,1.-paint),1.93));
}
vec3 button(vec2 world,vec3 r,float width){
    vec2 p=device(world);
    vec2 wave=p-vec2(180.73,887.42);
    float t=hit.x;
    float front=length(wave)-124.75*max(.0,t);
    float wake=exp(-sq(front*.169))*smoothstep(-.013,.064,t)*(1.-smoothstep(.078,.39,t));
    p-=wave*wake*.097;
    float w=width*108.;
    vec3 layer=cut(p);
    bool hasTab=p.y>842.;
    vec3 homeColor=hasTab?vec3(.006,mix(.128,.018,p.y/954.),1.073):recent(p,w,layer);
    vec3 libraryColor=song(p,w,layer);
    vec3 c=mix(homeColor,libraryColor,marks.w);
    if(hasTab)c=tabs(c,p,w,layer);
    c+=vec3(.138,.214,.611)*wake;
    c*=1.-marks.z*exp(-sq(length(wave)*.046))*.27;
    return c;
}
