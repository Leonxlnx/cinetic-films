// An optical shutter printed into the two faces of a UI action.
// This plane has no extra backing shape. The message on one side and
// the approved button on the other share a single cut line.
#include <mail>
uniform sampler2D byhand;
uniform sampler2D decision;
uniform sampler2D deep;
uniform sampler2D middle;
uniform sampler2D nearPlate;
const vec3 ultramarine=vec3(.029,.356,.963);
const vec3 cyanBlue=vec3(.063,.44,1.);
const vec3 smoke=vec3(.039,.048,.083);
const vec3 pearl=vec3(.996,.996,.993);
const vec3 promptShade=vec3(.92549,.92549,.90980);
uniform float stepWidth;
float messageInk(vec2 local){
    vec2 span=vec2(192.,48.);
    vec2 uv=local/(span*2.)+.5;
    return unpackD(textureLod(byhand,uv,.0).rg)*9.;
}
float inkPlane(vec2 local,int i){
    vec2 uv=(local+vec2(320.,56.+112.*float(i)))/vec2(640.,224.);
    vec2 v=textureLod(decision,uv,.0).rg;
    return max(unpackD(v)*15.,sdBox(local,vec2(308.,51.)));
}
vec3 skyColor(vec2 p){
    return mix(ultramarine,cyanBlue,ss(55.,-55.,p.y));
}
float reverseFace(vec2 p,float aa){
    vec2 arrow=p-vec2(116.,1.);
    vec2 q=rot(.78539816)*arrow;
    float head=min(sdBox(arrow+vec2(.0,8.75),vec2(10.2,1.42)),sdBox(arrow-vec2(8.75,.0),vec2(1.42,10.2)));
    float stem=sdBox(q,vec2(12.,1.43));
    float arrowMark=cover(min(head,stem),aa);
    float text=inkAt(p-vec2(-19.,.5),vec2(188.,1121.),vec2(140.,40.),aa);
    return max(arrowMark,text);
}
vec3 whiteLayer(vec2 p,float aa,float f){
    float fix=ss(1690.,1711.,f);
    float slide=f-1704.-(p.x-76.)*.074;
    float blue=ss(.0,6.,slide)*ss(74.,78.,p.x);
    vec3 surface=mix(promptShade,one,fix);
    vec3 paint=mix(vec3(.07843),vec3(.02,.35,.98),blue);
    paint+=.163*ice*bell(slide-4.,1.72)*blue;
    float leave=ss(1719.,1732.,f+.043*p.x);
    return mix(surface,paint,(1.-leave)*cover(messageInk(p+vec2(.0,5.*leave)),aa+1.31*leave));
}
vec3 blueLayer(vec2 p,float aa,float f){
    vec3 color=skyColor(p);
    float pulse=win(1734.,1757.,1769.,1791.,f);
    color+=pulse*vec3(.036,.103,.119)*ss(43.,-21.,p.y);
    color-=pulse*vec3(.012,.087,.033)*ss(-17.,49.,p.y);
    color+=pulse*.147*ice*bell(p.x+.27*p.y-159.+364.*ss(1742.,1785.,f),34.);
    float open=ss(1742.,1755.,f+.052*p.x);
    return mix(color,one,open*reverseFace(p-vec2(.0,8.*(1.-open)),aa+.77*(1.-open)));
}
vec3 tubeReflect(vec3 n,vec3 r,vec2 p,float phase,float delta){
    vec3 sky=vec3(.009,.051,.172)+.275*ice*ss(-.8,.78,r.z);
    float cs=.793*r.x+.472*r.y-.229*r.z-.00571*p.y+.002*p.x;
    float top=.4*r.x-.853*r.z+.347*r.y;
    float side=.456*r.x+.306*r.z+.00034*p.y;
    vec3 light=vec3(.113,.39,1.)*airy(cs-.174,.257);
    light+=vec3(.09,.85,1.419)*airy(cs-.539,.067);
    light+=vec3(1.,1.16,1.32)*bell(cs-.512,.012);
    light+=vec3(.141,.764,1.439)*bell(cs+.722,.127);
    light+=ice*bell(cs+.729,.021);
    light+=vec3(.399,.528,.83)*bell(top-.742,.091);
    light+=vec3(.52,.92,1.34)*bell(top+.691,.044);
    light+=vec3(1.,1.,1.)*bell(side-.297-.0011*p.x,.006)*.65;
    vec3 metal=sky+light;
    float digit=nv(p*.112+vec2(11.,5.+phase*.213));
    float fringe=.066*nv(p*vec2(5.,.125));
    metal+=fringe*digit*ice;
    float slit=bell(delta,.312);
    return metal+vec3(.061,.517,1.05)*slit+.227*ice*bell(delta,.091);
}
float timing(vec2 p,float f){
    float position=p.x;
    return f-1723.4-.0634*abs(position-116.)-.01*abs(p.y);
}
vec3 turn(vec3 ground,vec2 point,vec3 ray,float aa,float f,float distance0,vec2 capsule){
    float count=stepWidth;
    float separation=338./count;
    float at=floor((point.x+169.)/separation);
    vec3 colour=ground;
    float depth=1e6;
    float mask=.0;
    float exposure=.0;
    float edgeLight=.0;
    float g=win(1717.,1723.,1759.,1766.,f);
    float drive=win(1719.,1734.,1740.,1756.,f);
    float aperture=win(1710.,1719.,1756.,1772.,f);
    float pMode=timing(point,f);
    float rnd=vec2(0.).x;
    if(abs(point.x)>199.||abs(point.y)>79.)return ground;
    if(g<.0004||pMode<-6.||pMode>24.){
        float shape=rr(point,vec2(169.,capsule.x),capsule.y);
        vec3 cover0=f<1715.||pMode<.0?whiteLayer(point,aa,f):blueLayer(point,aa,f);
        return mix(ground,cover0,cover(shape,aa));
    }
    float d=rr(point,vec2(169.,capsule.x),capsule.y);
    float band0=ss(-2.,6.,pMode)*ss(23.,17.,pMode);
    vec3 face=mix(whiteLayer(point,aa,f),blueLayer(point,aa,f),ss(6.,10.,pMode));
    vec3 base=mix(face,vec3(.008,.04,.161),band0*.987);
    base+=vec3(.068,.433,.827)*bell(pMode-8.19,3.98);
    colour=mix(ground,base,cover(d,aa));
    vec3 baseColor=colour;
    for(int s=-2;s<=2;s++){
        float k=at+float(s);
        if(k<.0||k>=count)continue;
        float slot=-169.+(k+.5)*separation;
        float progress=timing(vec2(slot,.0),f);
        float angle0=curve(.0,16.9,progress,1.543);
        float sign0=slot>118.?-1.:1.;
        float a=PI*angle0*sign0;
        float folded=abs(sin(a));
        float near0=win(-4.,5.,12.4,22.,progress);
        float lift=3.741*pow(folded,1.016);
        vec2 halfbox=vec2(.5*separation-.145*near0,.042+.71*near0);
        mat2 local=rot(-a);
        vec2 eye0=local*vec2(point.x-slot,-lift);
        vec2 dr=local*ray.xz;
        vec2 inv=sign(dr+1.e-12)/max(abs(dr),vec2(.0001));
        vec2 ti=-eye0*inv;
        vec2 width=abs(inv)*halfbox;
        vec2 front=ti-width,back=ti+width;
        float tNear=max(front.x,front.y);
        float tFar=min(back.x,back.y);
        if(tNear>tFar||tNear>depth+.07)continue;
        vec2 hit=eye0+tNear*dr;
        float hitY=point.y+tNear*ray.y;
        bool side=front.y<front.x;
        float signFace=hit.y>.0?1.:-1.;
        vec2 qs=vec2(slot+signFace*hit.x,hitY);
        float shape=rr(qs,vec2(169.,capsule.x),capsule.y);
        if(shape>aa)continue;
        depth=tNear;
        vec2 localN=side?vec2(sign(hit.x),0.):vec2(.0,signFace);
        vec2 w=abs(hit)-(halfbox-vec2(.411,.414));
        vec2 corner=sign(hit)*max(w,vec2(.0));
        if(length(corner)>.031)localN=normalize(mix(localN,normalize(corner),near0));
        vec2 effective=rot(a)*localN;
        vec3 n=vec3(effective.x,.0,effective.y);
        vec3 r=reflect(ray,n);
        float edge=min(halfbox.x-abs(hit.x),halfbox.y-abs(hit.y));
        float surface=side?halfbox.y-abs(hit.y):halfbox.x-abs(hit.x);
        vec3 mirror=tubeReflect(n,r,qs,f,surface)*.704;
        float glancing=1.-abs(dot(n,ray));
        float film=(side?1.:sat(1.25*folded+pow(glancing,3.)+airy(surface,.349)))*near0;
        float slope=1.-.52*folded;
        float smoothing=aa/max(.211,slope);
        vec3 tint=signFace>.0?whiteLayer(qs,smoothing,f):blueLayer(qs,smoothing,f);
        tint=mix(tint,mirror,film);
        float contact=airy(progress-8.25,4.2);
        // Light is guided by the edge of each actual strip.
        tint+=.207*ice*contact*airy(surface,1.17);
        tint+=vec3(.003,.051,.173)*near0*airy(-shape,1.47);
        tint+=vec3(.017,.113,.265)*near0*bell(-shape-2.,1.04);
        colour=mix(baseColor,tint,cover(shape,aa));
    }
    return colour;
}

vec3 decisionType(vec3 ground,vec2 film,float f,float scale,vec2 center){
    float enter=ss(1778.,1791.,f-.006*film.x);
    if(enter<.002)return ground;
    vec2 p=(film-center)/scale;
    float aa=.769*1080./(size.y*scale);
    float change=curve(1802.,1849.,f,1.774);
    // Exact match. Y, o, and u occupy the same cap height and advance in both sentences.
    vec2 pt=p-vec2(7.77536*change,-18.*(1.-enter));
    float stem=inkPlane(pt,0);
    float left=ss(-157.1,-163.,pt.x);
    float lap=ss(1801.,1818.,f-.014*pt.x);
    float lower=ss(1815.,1837.,f-.021*pt.x);
    vec3 col=ground;
    float legibility=aa+3.548*(1.-enter);
    vec3 instruction=mix(smoke,vec3(.034,.371,.943),ss(1807.,1830.,f));
    col=mix(col,instruction,enter*left*cover(stem,legibility));
    vec2 before=pt+vec2(.0,43.*lap);
    float tail=inkPlane(before,0);
    vec3 c0=mix(smoke,vec3(.141,.325,.758),ss(150.,162.,pt.x));
    float trim=ss(62.,32.,abs(pt.y));
    col=mix(col,c0,trim*(1.-left)*(1.-lap)*enter*cover(tail,legibility+6.32*lap));
    vec2 after=pt-vec2(7.77536,41.*(1.-lower));
    float text=inkPlane(after,1);
    float keep=ss(-149.,-146.,after.x);
    col=mix(col,smoke,keep*lower*trim*cover(text,aa+5.33*(1.-lower)));
    return col;
}
void main(){
    float f=frame;
    vec2 film=(st-.5)*vec2(1920.,1080.);
    float lift=curve(1688.6,1716.,f,1.923);
    float light=ss(1716.,1763.,f);
    float act=win(1711.,1731.,1736.,1762.,f);
    float scan=ss(1716.,1751.,f);
    float emphasis=sin(PI*lift);
    float accent=win(1718.,1736.,1740.,1766.,f);
    float head=curve(1760.,1802.,f,1.925);
    float leave=curve(1795.,1828.,f,1.798);
    float home=ss(1808.,1856.,f);
    float roll=-.021*emphasis+.102*act;
    float yaw=.097*emphasis-.314*accent;
    float pitch=-.104*emphasis+.351*act;
    vec2 aim=vec2(14.-12.*scan,-2.)*act;
    vec2 spot=vec2(175.5,92.)*3.109*(1.-lift);
    float zoom=mix(3.109*80.5/169.,3.18,lift);
    zoom=mix(zoom,4.483,accent);
    zoom=mix(zoom,1.58,head);
    zoom*=1.-.12*leave;
    spot+=vec2(.0,99.7*head+58.*leave);
    float blade=win(1721.,1735.,1738.,1752.,f);
    pitch+=.269*blade;
    roll-=.027*blade;
    yaw+=.54*blade;
    zoom+=.133*blade;
    vec2 capsule=mix(vec2(18.,16.)*(169./80.5),vec2(44.,44.),ss(1694.,1723.,f));
    Sight cam=viewOn(film-spot,aim,zoom,yaw,pitch,roll,2389.);
    vec2 point=atZ(cam,.0);
    vec3 ray=normalize(cam.ray);
    float aa=.778*1080./(size.y*zoom);
    vec3 field=vec3(.071,.071,.071);
    if(f<1713.){
        vec2 uv=st+vec2(.014,.019)*lift;
        vec3 previous=textureLod(nearPlate,uv,.0).rgb;
        previous=mix(previous,textureLod(middle,uv,.0).rgb,ss(1688.,1696.,f));
        previous=mix(previous,textureLod(deep,uv,.0).rgb,ss(1695.,1703.,f));
        field=mix(previous,field,ss(1694.,1713.,f));
    }
    vec2 q=film/vec2(960.,540.);
    float coat=sm(1715.,1732.,f+q.y*1.1+q.x*2.7);
    float bg=win(1704.,1718.,1719.,1737.,f);
    vec3 casting=vec3(.111,.148,.221);
    vec3 light0=mix(vec3(.941,.96,.993),pearl,head);
    vec3 air=vec3(.116,.169,.261)*gauss((film-spot)/vec2(738.,274.));
    field=mix(field,light0,coat);
    field=mix(field,casting*(.667+.168*q.x)+air*.294,bg*.471);
    vec3 gleam=skyPrint(vec2(.0,149.)+(film-spot)/7.98,3.8);
    field+=gleam*win(1702.,1724.,1737.,1759.,f)*.047;
    float sd=rr(point,vec2(169.,capsule.x),capsule.y);
    float shade=rr(point-vec2(.0,3.8),vec2(169.,capsule.x),capsule.y);
    float cover0=ss(1705.,1688.,f);
    float g=win(1698.,1722.,1752.,1785.,f);
    float falloff=airy(max(.0,sd),28.)*.091+airy(max(.0,shade),6.)*.097;
    field*=1.-g*falloff;
    float phase=timing(point,f);
    field+=bg*airy(max(.0,sd),14.)*bell(phase-9.,5.3)*vec3(.0,.107,.319);
    vec3 result=field;
    if(f<1829.){
        vec3 surface=turn(field,point,ray,aa,f,sd,capsule);
        result=mix(result,surface,ss(1813.,1798.,f+.018*point.x));
    }
    float tx=mix(1.58,1.52,home);
    vec2 titlePos=vec2(.0,-104.1*(1.-leave)-85.*(1.-head));
    result=decisionType(result,film,f,tx,titlePos);
    result+=.0081*(grain(gl_FragCoord.xy+f*.08)-.5);
    fragColor=vec4(result,1.);
}
