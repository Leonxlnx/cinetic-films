// Public desktop demo. Vector icons and glyph runs are in premultiplied atlases.
// Dimensions are in points. The active0 selection and messages remain separate planes.
uniform sampler2D marks;
uniform sampler2D docket;
uniform sampler2D appicons;
uniform sampler2D roles;
const vec3 steel=vec3(.03922);
const vec3 pale=vec3(.9882353);
const vec3 canvas=vec3(.9607843);
const vec2 windowSize=vec2(776.,438.);
vec4 parts(vec2 centered,vec2 origin,vec2 span,float lod,float aa){
    float cut=cover(sdBox(centered,span),aa);
    if(cut<=.0)return vec4(.0);
    return textureLod(docket,(centered+origin)/vec2(544.,448.),lod)*cut;
}
vec4 pictogram(vec2 p,float id,float lod){
    vec2 uv=vec2(id*32.+16.,16.)+clamp(p,vec2(-15.8),vec2(15.8));
    return textureLod(appicons,uv/vec2(128.,32.),lod);
}
vec3 nativeBot(vec3 col,vec2 p,int id,float w,float aa,float opacity){
    vec2 q=.753*p/w;
    if(max(abs(q.x),abs(q.y))>.486)return col;
    vec2 uv=(vec2(float(id%4),float(id/4))+.5+q)*.25;
    vec4 ink=textureLod(marks,uv,.0);
    float head=unpackD(ink.rg)*.5;
    float cut=unpackD(ink.ba)*.2;
    vec3 fill=texelFetch(roles,ivec2(id,0),0).rgb;
    fill=mix(fill,one,cover(cut*w,aa));
    return mix(col,fill,opacity*cover(head*w,aa));
}
vec3 nativeSidebar(vec3 col,vec2 p,float f,float aa,float lod,bool dark){
    float loaded=ss(219.,236.,f);
    float active0=rr(p-vec2(112.,181.),vec2(100.,27.),10.);
    vec3 base=dark?vec3(.142):vec3(.909804);
    float fill=ss(-25.,21.,-18.+267.*curve(221.,242.,f,1.71)-p.x);
    col=mix(col,base,cover(active0,aa)*fill);
    col=baseLayer(col,parts(p-vec2(111.,75.),vec2(111.,75.),vec2(111.,74.),lod,aa)*loaded);
    col=baseLayer(col,parts(p-vec2(111.,384.),vec2(111.,384.),vec2(111.,57.),lod,aa)*loaded);
    for(int j=0;j<3;j++){
        float y=181.+58.*float(j);
        vec2 q=p-vec2(133.,y);
        float enter=ss(218.,235.,f-float(j)*2.1);
        vec2 dir=vec2(17.,.0)*(1.-enter);
        vec4 type=parts(q-dir,vec2(133.,y),vec2(77.,25.),lod+(1.-enter)*1.31,aa);
        col=baseLayer(col,type*enter);
        if(f>=225.)col=nativeBot(col,p-vec2(38.,y),j==0?1:j==1?4:13,33.05,aa,1.);
    }
    return col;
}
vec3 headerPill(vec3 col,vec2 point,float aa,float lod,float opacity){
    return baseLayer(col,parts(point,vec2(384.,38.),vec2(138.,37.),lod,aa)*opacity);
}
vec3 bar(vec3 col,vec2 pt,float aa,float lod,float iconLOD,float active0,float click,bool dark){
    vec2 dim=vec2(256.,22.5);
    float border=rr(pt,dim,22.5);
    vec3 shell=dark?vec3(.12157):one;
    vec3 key=dark?vec3(.942):vec3(.06667,.06667,.06274);
    vec3 plus=dark?vec3(.173):vec3(.965,.965,.961);
    float shadow=rr(pt-vec2(.0,1.2),dim,22.5);
    vec3 back=col*(1.-(dark?.154:.033)*airy(max(shadow,.0),3.7));
    vec3 rim=mix(shell,dark?one:steel,dark?.133:.113);
    vec3 paper=mix(rim,shell,cover(border+.58,aa));
    vec2 left=pt+vec2(234.,.0);
    vec2 right=pt-vec2(234.,.0);
    float down=1.-.127*click;
    float mic=1.-.42*active0;
    float arrow=.58+.42*active0;
    paper=mix(paper,plus,cover(length(left)-14.,aa));
    paper=baseLayer(paper,pictogram(left,.0,iconLOD));
    paper=mix(paper,key,cover(length(right)-14.*down,aa));
    if(active0>=.5)paper=baseLayer(paper,pictogram(right/(down*arrow),2.,iconLOD));
    else paper=baseLayer(paper,pictogram(right/(down*mic),1.,iconLOD));
    return mix(back,paper,cover(border,aa));
}
// Asymmetric corner radius joins consecutive turns from one sender.
float bubble(vec2 p,vec2 halfsize,vec4 radius){
    float r=p.y<.0?(p.x<.0?radius.x:radius.y):(p.x<.0?radius.z:radius.w);
    return rr(p,halfsize,r);
}
