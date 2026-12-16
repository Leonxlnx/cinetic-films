#include <native>
#include <anchored>
#include <mail>
uniform sampler2D courtesy;
uniform sampler2D revision;
uniform sampler2D finder;
const vec3 nightPaper=vec3(.070588);
const vec3 nightSidebar=vec3(.054902);
const vec3 nightReply=vec3(.13058);
const vec3 nightUser=vec3(.92549,.92549,.90980);
vec4 smallType(vec2 p,vec2 origin,vec2 span,float lod,float aa){
    float crop=cover(sdBox(p,span),aa);
    if(crop<=.0)return vec4(.0);
    return textureLod(courtesy,(p+origin)/vec2(308.,576.),lod)*crop;
}
vec4 readRow(vec2 p,float y,float halfWidth,float lod,float aa){
    return smallType(p,vec2(154.,y),vec2(halfWidth,14.),lod,aa);
}
vec3 desktopArrow(vec3 c,vec2 offset,float press,float focus,float mag,float opacity){
    float cursorScale=mix(1.307,1.053,ss(3.,7.1,mag));
    vec2 samplePt=offset/((1.-press*.106)*cursorScale)+vec2(6.,4.);
    if(min(samplePt.x,samplePt.y)<.0||samplePt.x>26.||samplePt.y>32.)return c;
    float level=log2(max(.99,14.*1080./(size.y*mag*cursorScale)));
    vec4 ink=textureLod(finder,samplePt/vec2(26.,32.),level+focus*1.33);
    return baseLayer(c,ink*opacity);
}
vec3 action(vec3 c,vec2 p,bool schedule,float hot,float press,float lod,float aa,float use){
    vec2 origin=vec2(schedule?59.75:150.5,96.);
    vec2 q=(p-origin)/(1.-.048*press);
    vec2 dim=vec2(schedule?45.75:37.,14.);
    float d=rr(q,dim,14.);
    if(d>aa)return c;
    vec3 fill=vec3(.94117-.101*hot-.08*press);
    if(!schedule){
        vec3 shell=vec3(.1706)+.067*hot+.06*press;
        vec3 line=mix(shell,one,.133);
        fill=mix(shell,line,cover(-d-.625,aa));
    }
    vec4 type=smallType(q,origin,dim-vec2(4.,2.),lod,aa);
    fill=baseLayer(fill,type);
    return mix(c,fill,cover(d,aa)*use);
}
vec3 approvalCard(vec3 c,vec2 p,float aa,float lod,float hover,float press,bool schedule,float opacity){
    vec2 q=p-vec2(112.,62.);
    vec2 halfbox=vec2(112.,62.);
    float d=rr(q,halfbox,16.);
    if(d>20.)return c;
    float shade=rr(q-vec2(.0,1.52),halfbox,16.);
    vec3 behind=c*(1.-.391*airy(max(.0,shade),4.));
    vec3 surface=vec3(.1295);
    surface+=.012*win(.0,4.,120.,124.,p.y)*bell(p.x-112.,84.);
    vec3 border=mix(surface,one,.114);
    vec3 rgba=mix(surface,border,cover(-d+.08,aa));
    vec2 at=vec2(112.,40.);
    rgba=baseLayer(rgba,smallType(p-at,at,vec2(105.,36.),lod,aa));
    rgba=action(rgba,p,true,schedule?hover:.0,schedule?press:.0,lod,aa,1.);
    rgba=action(rgba,p,false,schedule?.0:hover,schedule?.0:press,lod,aa,1.);
    return mix(c,mix(behind,rgba,cover(d-.5,aa)),opacity);
}
vec3 correct(vec3 col,vec2 p,float f,float aa,float lod,float iconLOD){
    vec2 pt=p-vec2(500.,403.5);
    float press=win(1663.,1668.,1670.,1675.,f);
    float ready=win(1607.,1611.,1671.,1676.,f);
    float switched=ss(1670.,1675.,f);
    vec3 c=bar(col,pt,aa,lod,iconLOD,ready,press,true);
    vec2 local=pt+vec2(212.,.0);
    vec4 hint=parts(local-vec2(98.,0.),vec2(342.,322.),vec2(104.,15.),lod,aa);
    c=baseLayer(c,hint*(1.-win(1603.,1608.,1676.,1681.,f)));
    int take=int(clamp((f-1590.)*4.,.0,359.));
    vec2 caret=texelFetch(revision,ivec2(take,0),0).rg;
    float on=cover(local.x-caret.x,min(aa,.46))*win(1607.,1608.,1670.,1674.,f);
    vec4 typed=smallType(local+vec2(-72.,1.82*switched),vec2(88.,180.),vec2(79.,14.),lod,aa);
    c=baseLayer(c,typed*on);
    float light=rr(local-vec2(caret.y,.0),vec2(.654,8.35),.601);
    float pulse=win(1594.,1597.,1661.,1663.,f);
    c=mix(c,vec3(.11,.55,1.),cover(light,aa)*pulse);
    return c;
}
vec3 reply(vec3 c,vec2 p,float halfWidth,float y,float op,float aa,float lod,bool user){
    float d=rr(p,vec2(halfWidth,18.),16.);
    if(d>aa)return c;
    vec4 text=readRow(p,y,halfWidth-4.,lod+.88*(1.-op),aa);
    return mix(c,baseLayer(user?nightUser:nightReply,text),op*cover(d,aa));
}
vec3 preview(vec3 c,vec2 origin,float aa,float f,float size0,float adjusted){
    float scale=size0/960.;
    vec2 p=origin/scale;
    float s=aa/scale;
    float dist=rr(p,vec2(480.,460.),36.);
    if(dist>s*2.)return c;
    float lod=log2(max(.98,2.67*s));
    vec3 ink=flatMail(one,p,0,s,lod);
    if(adjusted>.0) {
        vec2 face=p-vec2(.0,338.);
        float d=rr(face,vec2(169.,44.),44.);
        float preserve=ss(.42,.91,ink.r);
        vec3 blue=mix(vec3(.029,.356,.963),vec3(.063,.44,1.),ss(55.,-55.,face.y));
        ink=mix(ink,blue,adjusted*cover(d,s)*(1.-preserve));
    }
    return mix(c,ink,cover(dist,s));
}
vec3 threadView(vec3 c,vec2 p,float aa,float m,float f,float lod,float fine,
                float hover,float press,bool schedule){
    float edit=curve(1583.,1606.,f,1.65)*(1.-ss(1769.,1825.,f));
    float confirmation=curve(2027.,2044.,f,1.93);
    float proffer=curve(1502.,1524.,f,1.73);
    float move=win(1669.,1689.,1814.,1854.,f);
    float load=ss(1511.,1533.,f)*ss(1907.,1931.,f);
    if(!schedule)load=ss(1511.,1533.,f);
    float reveal=ss(1501.,1522.,f);
    float ready=ss(2033.,2047.,f);
    float shift=88.*edit-50.*move;
    vec2 b=p-vec2(.0,shift);
    // Latest right-hand turn. The earlier words remain in their exact bubble.
    if(schedule)c=reply(c,b-vec2(675.5,71.),80.5,216.,proffer*ss(1914.,1924.,f),aa,fine,true);
    else{
        vec2 message=b-vec2(667.,71.)-vec2(19.,2.)*(1.-proffer);
        float d=rr(message,vec2(89.,18.),16.);
        vec4 type=parts(message,vec2(384.,404.),vec2(87.,15.),lod,aa);
        c=mix(c,baseLayer(nightUser,type),cover(d,aa)*proffer);
    }
    vec2 invite=b-vec2(318.,165.);
    if(f>=1522.){
        // Isolate the approval surface on the hard cut. The clipped edge of the
        // attachment returns with the rest of the live thread on release.
        float isolate=step(1971.,f)*ss(2039.,2028.,f);
        c=mix(preview(c,invite,aa,f,148.,schedule?1.:.0),c,isolate);
    }
    vec2 paper=p-vec2(244.,242.)-vec2(.0,11.)*(1.-load);
    float release=curve(1582.,1604.,f,1.65)*(1.-ss(1736.,1800.,f));
    paper.y-=137.*max(release,confirmation);
    float shrink=1.-.048*max(release,confirmation);
    paper=(paper-vec2(108.,124.))/shrink+vec2(108.,124.);
    c=approvalCard(c,paper,aa,fine,hover,press,schedule,load*(1.-release)*(1.-confirmation));
    if(!schedule){
        float ask=win(1595.,1607.,1750.,1839.,f);
        c=reply(c,b-vec2(357.,259.)-vec2(.0,14.)*(1.-ask),113.,144.,ask,aa,fine,false);
        if(f<1689.)c=reply(c,b-vec2(675.5,311.)-vec2(14.,42.)*(1.-move),80.5,216.,move,aa,fine,true);
    }
    if(schedule&&ready>.0){
        vec2 posted=p-vec2(379.,260.)-vec2(-5.,5.)*(1.-ready);
        if(f<2091.)c=reply(c,posted,135.,252.,ready,aa,fine,false);
        else c=mix(c,nightReply,cover(rr(posted,vec2(135.,18.),16.),aa));
    }
    return c;
}
void main(){
    float f=frame;
    vec2 film=(st-.5)*vec2(1920.,1080.);
    bool schedule=f>1802.;
    vec2 center=vec2(388.,219.);
    float zoom=2.344;
    vec2 target=vec2(405.,347.);
    float walk=curve(1542.,1575.,f,1.813);
    float press=win(1577.,1582.,1584.,1590.,f);
    float hover=win(1567.,1573.,1587.,1595.,f);
    float opacity=win(1538.,1554.,1589.,1600.,f);
    vec2 path=vec2(-28.,15.)*sin(PI*walk)+vec2(278.,-116.)*(1.-walk);
    float shoulder=win(1539.,1560.,1579.,1605.,f);
    float pitch=.023*shoulder;
    float yaw=.059*shoulder;
    float roll=-.003*shoulder;
    if(!schedule){
        float slide=curve(1530.,1564.,f,2.13);
        float inputShot=curve(1581.,1614.,f,1.96);
        center=mix(center,vec2(356.,281.),slide);
        zoom=mix(zoom,5.35,slide);
        center=mix(center,vec2(500.,283.),inputShot);
        zoom=mix(zoom,3.514,inputShot);
        zoom+=.041*win(1609.,1667.,1673.,1694.,f);
        center+=vec2(.0,1.1)*win(1612.,1667.,1673.,1694.,f);
        float fly=curve(1669.,1690.,f,2.);
        center=mix(center,vec2(500.,257.),fly);
        zoom=mix(zoom,3.109,fly);
        if(f<1522.){pitch=.0;yaw=.0;roll=.0;}
    }
    else{
        center=scopeOfEdit(f);
        zoom=station(f);
        float a=step(1971.,f);
        float b=curve(2024.,2054.,f,1.781);
        float wait=ss(2042.,2102.,f);
        center=mix(center,vec2(356.,304.65),a);
        center=mix(center,vec2(379.,246.),b);
        zoom=mix(zoom,7.216+.083*ss(1971.,2023.,f),a);
        zoom=mix(zoom,5.46-.115*wait,b);
        float move=win(1970.,1971.,1980.,2046.,f);
        float drag=win(1992.,2014.,2031.,2054.,f);
        pitch=-.026*move+.009*drag;
        yaw=-.047*move;
        roll=.004*move;
        target=vec2(321.7,346.27);
        walk=curve(1949.,2015.,f,1.451);
        path=vec2(293.,-37.)*(1.-walk)+vec2(-57.,16.)*sin(PI*walk);
        press=win(2018.,2024.,2026.,2032.,f);
        hover=win(1996.,2010.,2027.,2042.,f);
        opacity=win(1942.,1954.,2028.,2042.,f);
    }
    vec2 cursor=target+path;
    Sight cam=viewOn(film,center,zoom,yaw,pitch,roll,2182.);
    vec2 p=atZ(cam,.0);
    float aa=.76*1080./(zoom*size.y);
    float lod=log2(max(.99,6.*1.34*aa));
    float iconLOD=log2(max(.99,11.*1.34*aa));
    float fine=log2(max(.99,7.*1.34*aa));
    float line=p.x-224.;
    vec2 pane=p-windowSize*.5;
    float dist=rr(pane,.5*windowSize,19.);
    float shadow=rr(pane-vec2(.0,4.),.5*windowSize,19.);
    vec3 physical=vec3(.205,.217,.240);
    physical+=vec3(.031,.062,.083)*gauss((film-vec2(-752.,-470.))/vec2(780.,410.));
    physical-=.153*airy(max(.0,shadow),21.)+.086*airy(max(.0,shadow-1.),3.);
    vec3 col=mix(nightSidebar,nightPaper,ss(-aa,aa,line));
    float panelProgress=1.;
    if(schedule)panelProgress=ss(1912.,1926.,f+.0021*film.x-.004*film.y);
    col+=.081*cover(abs(line+.26)-.26,aa);
    if(line<.0){
        col=mix(vec3(.070588),nativeSidebar(col,p,f,aa,lod,true),panelProgress);
        float state=ss(2029.,2042.,f);
        if(state>.0){
            vec2 fragment=p-vec2(133.,191.);
            col=mix(col,vec3(.142),cover(sdBox(fragment,vec2(74.,11.)),aa)*state);
            col=baseLayer(col,smallType(fragment,vec2(133.,360.),vec2(73.,11.),fine,aa)*state);
        }
    }
    else{
        vec3 dialogue=threadView(col,p,aa,zoom,f,lod,fine,hover,press,schedule);
        col=mix(col,dialogue,ss(46.,52.,p.y)*(1.-ss(365.,380.,p.y)));
        col=mix(col,headerPill(col,p-vec2(500.,29.),aa,lod,1.),panelProgress);
        col=mix(col,correct(col,p,f,aa,lod,iconLOD),panelProgress);
    }
    col+=.163*cover(abs(dist+.31)-.28,aa);
    col=mix(physical,col,cover(dist,aa));
    // The camera is now inside the conversation. Extend its canvas to
    // the frame boundary rather than exposing fragments of another row.
    float insideChat=schedule?ss(1971.,1980.,f):ss(1538.,1551.,f);
    if(!schedule)col=mix(col,nightPaper,win(1541.,1557.,1588.,1604.,f)*ss(371.,378.,p.y));
    if(line<1.6)col=mix(col,nightPaper,insideChat*ss(1.6,.6,line));
    if(p.x>769.||p.y>431.)col=mix(col,nightPaper,insideChat*ss(.0,3.,max(p.x-769.,p.y-431.)));
    float focus=bell(walk-.48,.224);
    col=desktopArrow(col,p-cursor,press,focus,zoom,opacity);
    col+=.0052*(grain(gl_FragCoord.xy)-.5);
    fragColor=vec4(col,1.);
}
