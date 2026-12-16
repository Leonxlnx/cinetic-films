// A single continuous camera move. The leftmost point of the bright horizon becomes
// the upper shoulder of the 'o' in the original Demo Day heading.
#include <dawn>
#include <letters>
uniform sampler2D etched;
uniform sampler2D bowl;
uniform sampler2D sourceSky;
const vec2 focusO=vec2(9.15,.709);
float titleDistance(vec2 point){
    vec2 gap=abs(point)-vec2(406.,102.);
    if(max(gap.x,gap.y)>.0)return 21.+max(gap.x,gap.y);
    vec2 local=point-focusO;
    if(abs(local.x)<47.16&&abs(local.y)<56.){
        return unpackD(textureLod(bowl,.5+local/128.,.0).rg)*25.;
    }
    return unpackD(textureLod(etched,.5+point/vec2(816.,208.),.0).rg)*32.;
}
vec2 gradientTitle(vec2 point){
    vec2 local=point-focusO;
    if(abs(local.x)<47.16&&abs(local.y)<56.){
        vec2 v=vec2(.48,.0);
        vec2 n=vec2(titleDistance(point+v.xy)-titleDistance(point-v.xy),titleDistance(point+v.yx)-titleDistance(point-v.yx));
        return n/max(length(n),.005);
    }
    vec2 v=vec2(.34,.0);
    vec2 g=vec2(titleDistance(point+v.xy)-titleDistance(point-v.xy),titleDistance(point+v.yx)-titleDistance(point-v.yx));
    return g/max(.005,length(g));
}
vec3 glass(vec2 pt,float h,float f,float margin,float d,float depth,float t){
    vec2 n=gradientTitle(pt);
    float theta=atan(n.y,n.x);
    float r=ss(-.97,.2,d);
    float flank=ss(.045,.5,h);
    vec3 surface=normalize(vec3(n*max(.0001,max(flank,r)),1.-max(flank,r)));
    float a=dot(surface,normalize(vec3(.13,-.63,.88)));
    float inner=ss(1.33,.12,abs(d));
    float warm=ss(1024.,1058.,f+pt.x*.029);
    vec3 cyan=vec3(.417,.841,1.);
    vec3 blue=vec3(.066,.241,.439);
    vec3 steel0=vec3(.594,.726,.885);
    float wind=curve(1003.,1051.,f,1.533);
    float center=2.*(pt.x-.527*pt.y)+106.-218.*wind;
    float key=bell(center,48.);
    float rim=airy(h-.32,.42)+.95*airy(h-depth,.59);
    float inc=sin(3.*theta+f*.092)+.16*cos(11.*theta-1.42);
    vec3 wall=mix(vec3(.011,.041,.117),vec3(.302,.613,.814),.27+.25*inc+.11*a);
    wall+=.52*cyan*rim+.095*one*airy(h-.33*depth,.091);
    wall+=.318*one*bell(n.y-.539,.057)*(.681+.319*key);
    wall+=(.51*cyan+vec3(.034,.145,.076))*bell(inc-.818,.23);
    wall+=.12*one*bell(inc+.65,.054);
    float pr=ss(-180.,173.,pt.x+231.*(1.-t)+41.*sin(f*.14));
    float sheen=bell(pt.x-219.+332.*ss(1010.,1047.,f),28.);
    float matte=.18+.49*pr+.23*key+.18*sheen;
    vec3 paper=mix(vec3(.19,.397,.588),vec3(.859,.968,1.),matte);
    paper+=.141*one*bell(center+36.,18.);
    float tr=sin(pt.x*.043+pt.y*.037-f*.126);
    paper+=.079*cyan*tr;
    float highlight=airy(d+.52,.242)*(.26+.36*key);
    float ridge=airy(d+.91,.18);
    float rail=airy(d+2.01,.087);
    paper+=cyan*(highlight+.2*ridge+.085*rail);
    vec3 white=vec3(.99,.994,1.);
    vec3 iceFace=mix(vec3(.048,.194,.385),paper,ss(1010.,1027.,f));
    iceFace+=.426*cyan*airy(d+.23,.53);
    iceFace+=.39*cyan*airy(d+.0,.08);
    iceFace+=.19*one*bell(d+2.6,.084)*ss(1033.,1011.,f);
    iceFace+=.117*one*bell(d+13.6,.18)*ss(1041.,1010.,f);
    vec3 body=mix(iceFace,wall,flank);
    return mix(shoulder(body),white,warm);
}
vec3 printTitle(vec3 bg,Sight cam,vec2 film,float f,float mag,float tilt){
    vec2 q=atZ(cam,.0);
    float d=titleDistance(q);
    float px=1080./(size.y*mag);
    float phase=ss(1014.,1056.,f);
    float tracking=ss(1021.,1051.,f);
    float lens=.059*abs(q.y+31.+.126*q.x)*tilt;
    float aa=.84*px+.58*lens;
    float fade=ss(1005.,1019.,f);
    float rear=1.-ss(1040.,1061.,f);
    float dim=ss(1011.,1033.,f);
    float depth=(1.03+6.78*tilt)*rear;
    float h=.0;
    float mind=d;
    vec2 pt=q;
    if(d>.0&&d<depth*1.6+aa&&rear>0.){
        vec2 slope=-cam.ray.xy/cam.ray.z;
        float len=max(.01,length(slope));
        // Newton step clamped by the thickness. A small oblique fallback
        // close to a tangency keeps the surface smooth in the near field.
        float incline=dot(gradientTitle(q),slope);
        h=min(depth,max(.0,d/max(.04,-incline)));
        for(int i=0;i<4;i++){
            pt=q+h*slope;
            d=titleDistance(pt);
            float cosine=dot(gradientTitle(pt),slope);
            if(cosine>-.0002)break;
            float temp=h-d/cosine;
            h=clamp(temp,.0,depth);
        }
        pt=q+h*slope;d=titleDistance(pt);
        // Keep the side solid all the way to its last visible pixel.
        mind=min(mind,min(titleDistance(q+depth*slope),d+min(.0,h-depth)*len));
        if(d>aa&&h<depth-.001)mind=d;
    }
    float mask=cover(mind,aa);
    float foot=mix(.0,.52,1.-phase);
    vec3 col=bg;
    float l=max(.0,mind);
    float ir=airy(l,4.73)*.19+airy(l,.758)*.47;
    float eye=bell(f-1021.,9.);
    if(mind<26.){
        vec3 electric=vec3(.178,.74,1.);
        col+=electric*ir*(.51+.49*eye)*rear*.74*ss(15.,10.,l);
        col-=vec3(.091,.018,.02)*bloom(l,1.)*tilt*ss(15.,10.,l);
    }
    if(mask>0.){
        vec3 face=glass(pt,h,f,aa,d,depth,phase);
        col=mix(col,face,mask);
    }
    float lit=ss(1006.,1016.,f);
    return mix(bg,col,lit);
}
vec3 invitationArt(vec3 s,vec2 p,float f){
    float clear=ss(1034.,1060.,f);
    float t=curve(1012.,1067.,f,1.62);
    float relax=ss(1068.,1145.,f);
    float go=ss(1004.,1058.,f);
    float tilt=win(1013.,1030.,1034.,1066.,f);
    float yaw=.192*tilt;
    float pitch=-.373*tilt;
    float roll=-.147*tilt;
    float mag=mix(33.52,1.234,1.-pow(max(.0,1.-t),2.48))-.055*relax;
    float lock=curve(1014.,1057.,f,1.62);
    vec2 anchor=mix(vec2(.0,214.),vec2(.0,-190.)+vec2(.0,1.)*(-47.31*mag),lock);
    anchor+=vec2(.0,13.)*relax;
    vec2 aim=vec2(9.15*(1.-lock),-47.31);
    vec2 focus=p-anchor;
    Sight cam=viewOn(focus,aim,mag,yaw,pitch,roll,2816.);
    // The camera is centered on the outside of the counter. Subsequent lines retain
    // a stable title baseline with respect to the image, never the film gate.
    float g0=ss(1005.,1059.,f);
    float h0=ss(971.,1025.,f);
    vec2 sight=mix(p/(1.074-.117*h0)+vec2(55.,49.+64.*h0),p,g0);
    // Keep the sky on a single plane as the letter rises in front of it.
    vec3 plate=shoulder(nearDawn(sight,mix(f,1098.,g0),1.,1080./size.y,1.));
    float b=win(1017.,1031.,1033.,1051.,f);
    plate=mix(plate,vec3(.024,.074,.148)+vec3(.0,.115,.243)*gauss((p-vec2(.0,282.))/vec2(667.,290.)),b*.852);
    plate=mix(s,plate,ss(1005.,1012.,f));
    vec3 out0=printTitle(plate,cam,p,f,mag,tilt);
    float slot=ss(1060.,1092.,f);
    float time0=ss(1062.,1088.,f-.022*p.x);
    float rim=1.-time0;
    float type=trueType((p-vec2(.0,37.+11.*relax+23.*rim)),3,1.004-.033*relax,4.*rim);
    out0=mix(out0,vec3(.822,.958,1.),time0*type);
    return out0;
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    vec3 past=textureLod(sourceSky,st,.0).rgb;
    vec3 col=invitationArt(past,p,f);
    col+=.0097*(grain(gl_FragCoord.xy+f*.132)-.5);
    fragColor=vec4(col,1.);
}
