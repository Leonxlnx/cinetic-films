#include <native>
#include <horizon>
uniform sampler2D prev;
uniform sampler2D enter;
vec3 sideAt(vec3 col,vec2 p,float f,float aa,float lod){
    col=nativeSidebar(col,p,f,aa,lod,false);
    return col;
}
vec3 post(vec3 col,vec2 p,float f,float aa,float lod){
    float show=ss(241.,272.,f);
    float lift=curve(415.,438.,f,1.76);
    float shift=51.*lift;
    p.y+=shift;
    float cap=ss(253.,277.,f);
    vec2 stamp=p-vec2(500.,72.);
    col=baseLayer(col,parts(stamp,vec2(384.,99.),vec2(58.,14.),lod,aa)*show);
    vec2 pic=p-vec2(613.,173.)-vec2(12.,6.)*(1.-cap);
    float d=bubble(pic,vec2(143.,80.),vec4(16.,16.,16.,6.));
    if(d<3.){
        vec3 blue=horizon(pic*1.12,285.,lod);
        vec4 title=parts(pic+vec2(.0,21.),vec2(384.,149.),vec2(120.,19.),lod,aa);
        vec4 time=parts(pic-vec2(.0,12.),vec2(384.,182.),vec2(105.,12.),lod,aa);
        blue=baseLayer(baseLayer(blue,title),time);
        blue+=.083*airy(d+.37,.36);
        col=mix(col,blue,cover(d,aa)*cap);
    }
    vec2 samplePt=p-vec2(644.,275.);
    vec3 dark=vec3(.067,.067,.062);
    float sent=bubble(samplePt,vec2(112.,18.),vec4(16.,6.,16.,16.));
    vec4 timer=parts(samplePt,vec2(384.,234.),vec2(104.,15.),lod,aa);
    col=mix(col,baseLayer(dark,timer),cover(sent,aa)*show);
    float inBeat=curve(271.,293.,f,1.69);
    vec2 reply=p-vec2(320.,327.)-vec2(-5.,11.)*(1.-inBeat);
    float bubble0=rr(reply,vec2(76.,18.),16.);
    vec3 gray=vec3(.948,.948,.946);
    vec4 agent=parts(reply,vec2(384.,280.),vec2(71.,15.),lod+1.12*(1.-inBeat),aa);
    col=mix(col,baseLayer(gray,agent),cover(bubble0,aa)*inBeat);
    // The new answer moves in with the transcript scroll. Its top follows the previous row.
    float send=curve(417.,440.,f,1.87);
    vec2 next=p-vec2(667.,379.)-vec2(9.,42.)*(1.-send);
    float last=rr(next,vec2(89.,18.),16.);
    vec4 result=parts(next,vec2(384.,404.),vec2(87.,15.),lod+.65*(1.-send),aa);
    col=mix(col,baseLayer(dark,result),cover(last,aa)*ss(417.,431.,f));
    return col;
}
vec3 composer(vec3 col,vec2 p,float f,float aa,float lod,float iconLOD){
    float t=ss(252.,279.,f);
    float focus=ss(329.,333.,f);
    float click=ss(406.,413.,f)*ss(425.,416.,f);
    float active0=ss(340.,344.,f)*ss(422.,418.,f);
    float flight=ss(416.,420.,f);
    float placeholder=1.-ss(337.,342.,f)+ss(422.,429.,f);
    vec2 pt=p-vec2(500.,403.5);
    vec3 edit=bar(col,pt,aa,lod,iconLOD,active0,click,false);
    vec2 content=pt+vec2(212.,.0);
    vec4 prompt=parts(content-vec2(98.,0.),vec2(342.,322.),vec2(104.,15.),lod,aa);
    edit=baseLayer(edit,prompt*placeholder);
    int take=int(clamp((f-330.)*4.,.0,323.));
    vec2 stroke=texelFetch(enter,ivec2(take,0),0).rg;
    float clip=cover(content.x-stroke.x,min(.24,aa))*ss(339.,341.,f);
    vec4 typed=parts(content+vec2(-98.,1.76*flight),vec2(342.,362.),vec2(104.,14.),lod,aa);
    edit=baseLayer(edit,typed*clip*(1.-flight));
    float cycle=1.-.994*ss(390.,392.,f);
    float cursor=rr(content-vec2(stroke.y,.0),vec2(.645,8.4),.574);
    edit=mix(edit,vec3(.047,.496,.972),cover(cursor,aa)*cycle*focus*(1.-flight));
    return mix(col,edit,t);
}
void main(){
    float f=frame;
    vec2 film=(st-.5)*vec2(1920.,1080.);
    float space=curve(245.,288.,f,2.01);
    float closeup=curve(311.,345.,f,2.25);
    float angle=win(225.,255.,256.,298.,f);
    float micro=win(282.,299.,302.,341.,f);
    float flee=curve(434.,452.,f,1.81);
    float drift=win(324.,366.,375.,415.,f);
    vec2 aim=vec2(112.,222.);
    aim=mix(aim,vec2(388.,219.),space);
    aim=mix(aim,vec2(500.,281.),closeup);
    float mag=mix(5.28,2.368,space)+.381*angle;
    mag=mix(mag,3.253,closeup);
    mag+=.065*drift;
    aim=mix(aim,vec2(667.,328.),flee);
    mag=mix(mag,5.28,flee);
    float yaw=.112*angle+.012*micro+.017*drift;
    float pitch=-.034*angle-.014*micro-.019*drift;
    float roll=.019*angle+.004*micro-.003*drift;
    Sight cam=viewOn(film,aim,mag,yaw,pitch,roll,2123.);
    vec2 p=atZ(cam,.0);
    vec2 p1=p-.5*windowSize;
    float aa=.76*1080./(mag*size.y);
    float level=log2(max(.99,6.*1.34*aa));
    float iconLOD=log2(max(.99,11.*1.34*aa));
    float spot=ss(206.,224.,f);
    float cal=ss(222.,239.,f);
    float coverFrame=ss(219.,232.,f);
    vec3 base=vec3(.961);
    if(f<225.)base=textureLod(prev,st,.0).rgb;
    float dist=rr(p1,windowSize*.5,19.);
    float under=rr(p1-vec2(.0,3.),windowSize*.5,19.);
    vec3 neutral=vec3(.913,.916,.928);
    neutral-=.117*airy(max(.0,under),14.)+.083*airy(max(.0,under-1.),3.);
    vec3 bg=mix(base,neutral,cal);
    float wall=p.x-224.;
    vec3 app=mix(canvas,pale,ss(-aa,aa,wall));
    app-=.144*cover(abs(wall+.26)-.26,aa);
    app=mix(base,app,coverFrame);
    if(f<225.)app=mix(app,base,cover(sdBox(p-vec2(38.,239.),vec2(28.,93.)),1.));
    if(p.x<224.){
        float softness=ss(314.,333.,f);
        app=sideAt(app,p,f,aa+1.1*softness,level+2.42*softness);
    }
    if(p.x>=224.&&f>235.){
        float barIn=ss(235.,270.,f);
        vec3 dialog=post(app,p,f,aa,level);
        dialog=mix(dialog,pale,ss(358.,380.,p.y));
        app=mix(app,dialog,ss(49.,57.,p.y));
        app=headerPill(app,p-vec2(500.,29.),aa,level,barIn);
        app=composer(app,p,f,aa,level,iconLOD);
    }
    vec3 col=mix(bg,app,cover(dist,aa));
    if(f>321.){
        float trim=ss(318.,336.,f);
        float edge=max(max(225.-p.x,p.x-769.),p.y-432.);
        col=mix(col,pale,ss(-1.,1.,edge)*trim);
    }
    if(f>434.){
        // The entire conversation remains in place. The selected reply takes focus.
        float isolate=ss(435.,450.,f);
        vec2 contact=p-vec2(667.,328.);
        float d=rr(contact,vec2(89.,18.),16.);
        float mask=cover(d,aa);
        vec3 paper=vec3(.992,.989,.985);
        col=mix(col,paper,(1.-mask)*isolate);
    }
    col+=.0047*(grain(gl_FragCoord.xy)-.5);
    vec2 nearest=p-vec2(667.,379.-51.*curve(415.,438.,f,1.76))-vec2(9.,42.)*(1.-curve(417.,440.,f,1.87));
    float keep=cover(rr(nearest,vec2(89.,18.),16.)-1.6*aa,1.27*aa);
    fragColor=vec4(col,(f>431.&&f<450.)?keep:1.);
}
