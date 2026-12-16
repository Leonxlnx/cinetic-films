#include <mail>
float trackNow(float f){
    const float cues[7]=float[7](1200.,1235.,1262.,1281.,1296.,1309.,1322.);
    float t=.0;
    for(int k=0;k<7;k++){
        float len=k==0?25.:k==1?20.:k==2?16.:13.;
        t+=curve(cues[k]-len*.58,cues[k]+len*.42,f,1.69);
    }
    return t;
}
vec3 rowOfNames(vec3 c,vec2 p,float f,float aa,float t,float pop){
    if(f<1165.||f>=1362.)return c;
    // Address data moves on a physical rail just in front of the invitation.
    // The lower edge of the banner is clear so the recipient survives a hard cut.
    float full=ss(1180.,1196.,f)*ss(1341.,1323.,f);
    if(full<.003)return c;
    float alpha=full;
    float lot=408.;
    vec2 q=p-vec2(.0,6.+31.*(1.-full)+2.*pop);
    q.y+=12.*ss(1195.,1212.,f);
    for(int k=0;k<8;k++){
        float slide=float(k)-t+1.;
        float diff=abs(slide);
        if(diff>2.65)continue;
        float grade=ss(.0,1.4,diff);
        float tilt=1.-.093*grade;
        float standoff=24.*grade;
        float center=lot*slide*.978;
        vec2 uv=(q-vec2(center,standoff))/tilt;
        uv.x/=max(.63,1.-.081*grade);
        if(abs(uv.x)>214.||abs(uv.y)>74.)continue;
        float localAA=aa/tilt+4.1*grade+4.2*(1.-full);
        float rad=rr(uv,vec2(175.,41.),41.);
        float act=(1.-.031*grade)*alpha*ss(1.81,1.39,diff);
        float sh=rr(uv-vec2(.0,4.),vec2(175.,41.),41.);
        vec3 paper=one*(1.-.05*grade);
        paper=captionAddress(paper,uv,k,1.,localAA);
        paper=envelope(paper,uv-vec2(135.,.0),.55,localAA);
        paper=mix(paper,vec3(.63,.69,.8),.518*grade);
        c*=1.-.176*act*airy(max(sh,.0),13.);
        c=mix(c,paper,cover(rad,localAA)*act);
    }
    return c;
}
void main(){
    float f=frame;
    vec2 film=(st-.5)*vec2(1920.,1080.);
    float reveal=curve(1114.,1175.,f,1.933);
    float hand=ss(1118.,1151.,f);
    float parallax=win(1114.,1138.,1145.,1177.,f);
    float push=step(1181.,f);
    float slant=ss(1205.,1181.,f)*push;
    float track=trackNow(f);
    float roll=ss(1218.,1318.,f);
    float pop=sin(fract(track)*PI);
    float mag=mix(2.,1.042,reveal);
    mag=mix(mag,2.07,push)+.064*roll+.115*slant;
    vec2 aim=vec2(0.,-190.*(1.-reveal)+180.*push)+vec2(-14.,3.)*slant;
    float yaw=.277*parallax-.071*slant-.034*push+.071*roll;
    float pitch=-.119*parallax-.04*slant-.008*roll;
    float bank=.064*parallax-.016*slant;
    Sight view0=viewOn(film,aim,mag,yaw,pitch,bank,2440.);
    vec2 p=atZ(view0,.0);
    float px=1080./(mag*size.y);
    float aa=.791*px;
    vec2 screen0=film/vec2(960.,540.);
    float room=ss(1114.,1169.,f);
    vec2 pad=vec2(480.,460.);
    float frame0=rr(p,pad,36.*ss(1114.,1153.,f));
    float under=rr(p-vec2(-13.,17.),pad,32.);
    vec3 canvas=vec3(.945,.956,.979);
    canvas-=vec3(.024,.025,.02)*dot(screen0,screen0);
    canvas+=vec3(.041,.032,.029)*gauss((film+vec2(150.,137.))/vec2(916.,629.));
    float shadow=airy(max(.0,under),71.)*.143+airy(max(.0,under+1.),13.)*.116;
    canvas*=one-shadow*(.69+.23*hand);
    vec3 col=canvas;
    float level=log2(max(.991,px*2.));
    if(frame0<2.*px){
        vec2 portrait=p+vec2(.0,190.);
        float paper=ss(-aa,aa,p.y-80.);
        vec3 post=one;
        if(paper<1.)post=skyPrint(portrait,level);
        if(paper>.0){
            vec3 c=vec3(.996,.996,.993);
            float start=ss(1134.,1159.,f-.022*p.x);
            float show=ss(1148.,1170.,f);
            int i=int(floor(track));
            float phase=fract(track);
            vec4 r=measure(8);
            float before=i==0?r.x:measure(max(i-1,0)).w;
            float after=measure(i).w;
            float span=mix(before,after,phase);
            c=introInk(c,p,aa,i-1,phase,span,1.,1.-start);
            c=buttonMark(c,p-vec2(.0,338.+40.*(1.-show)),show,aa+5.*(1.-show));
            post=mix(post,c,paper);
        }
        // Glance of light across the paper as it comes off the press.
        float ridge=bell(p.x+.34*p.y-593.+1261.*hand,172.);
        post+=vec3(.064,.073,.069)*parallax*ridge;
        post-=vec3(.027,.024,.021)*parallax*ss(-191.,494.,p.x);
        post+=vec3(.095,.089,.092)*airy(frame0+1.55,1.35);
        col=mix(canvas,post,cover(frame0,aa));
    }
    col=rowOfNames(col,atZ(view0,22.),f,aa,track,pop);
    col+=.0097*(grain(gl_FragCoord.xy+f*.132)-.5);
    fragColor=vec4(col,1.);
}
