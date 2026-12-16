#include <bisque>
#include <letters>
vec3 sentence(vec2 film,float f,vec3 col,float gap){
    if(f<2433.||f>2530.)return col;
    float exit0=ss(2501.,2522.,f);
    float scale=.994+.038*ss(2445.,2522.,f);
    vec2 pt=film/scale;
    float splitX=51.97;
    float d=pt.x-splitX;
    float side=sign(d);
    vec2 q=pt-vec2(side*gap,.0);
    if(abs(d)<gap||q.x>528.||q.x< -538.)return col;
    // Calculate entry times at word boundaries only. The motion is a baseline correction.
    float step0=q.x< -407.?0.:(q.x< -162.?1.:(q.x<52.?2.:(q.x<137.?3.:(q.x<300.?4.:5.))));
    float t0=2433.27+step0*2.843;
    float entry=curve(t0,t0+19.65,f,1.81);
    float end=ss(2504.+step0,2521.+step0,f);
    float velocity=1.-entry+end;
    vec2 pos=q+vec2(.0,23.*(entry-1.)+23.*end);
    float a=caption(pos,9,velocity*6.13)*entry*(1.-end);
    return mix(col,vec3(.035,.037,.046),a);
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    float arrive=land(2418.,2459.,f,3.271);
    float handoff=curve(2517.,2541.,f,1.837);
    float tight=curve(2515.,2545.,f,1.718);
    float stack=ss(2509.,2527.,f);
    float shadow=ss(2559.,2531.,f);
    float scaleFinal=1.026;
    float mid=mix(51.97*arrive,-299.3*scaleFinal,handoff);
    float wide=528.-(.0);
    float pitch=135.2+(.0);
    float dx=mix(592.,pitch,arrive)*(1.-.266*stack-.564*handoff);
    float width=mix(wide,111.,arrive)+56.238*tight;
    width+=54.6*win(2513.,2531.,2534.,2551.,f);
    float edge=1.-arrive;
    float tilt=ss(2446.,2419.,f);
    float r=ss(2419.,2447.,f);
    float roll=-.094*edge;
    float luma=ss(2419.,2444.,f);
    float angle=(.21+.026*tilt)*tilt;
    float lift=win(2512.,2527.,2531.,2554.,f);
    float late=sin(PI*tight);
    float drift=.112*lift;
    float tilt1=.348*tilt-.36*lift;
    float tilt2=.286*tilt+.326*late;
    float gap=.5*(pitch*2.+111.)+26.+514.*pow(1.-arrive,1.228);
    float at=mid*(.994+.038*ss(2445.,2522.,f));
    float sx=mix(at,mid,tight);
    float edgeDia=width*(1.-.887*stack);
    Badge left=mount(-1,f,sx,edgeDia,dx+18.74*edge,.05,edge,-angle+tilt1,tilt2,roll);
    Badge right=mount(1,f,sx,edgeDia,dx-23.73*edge,.05,edge,-angle-tilt1,tilt2,roll);
    Badge launch=mount(0,f,sx,width,.0,.059,edge,-angle+lift*.503,tilt2,roll*.274);
    float clean=ss(2536.,2572.,f);
    float fog=gauss(p/vec2(729.,721.));
    vec3 warm=vec3(.976,.971,.969);
    vec3 paper=mix(vec3(.892,.928,.985),warm,ss(-.06,.43,st.x+.082*st.y));
    paper=mix(paper,one,fog*.695);
    paper=mix(paper,vec3(.991),.37*luma+.63*clean);
    float da=aoCorner(left,p,f,1.-stack);
    float db=aoCorner(right,p,f,1.-stack);
    float dc=aoCorner(launch,p,f,1.);
    vec3 tint1=vec3(.61,.71,.54)*da;
    vec3 tint2=vec3(.38,.72,.56)*db;
    vec3 tint3=vec3(.68,.53,.58)*dc;
    vec3 col=paper-(tint1+tint2+tint3)*shadow*(.65+.18*edge);
    col=sentence(p,f,col,gap);
    float blur=1.94*ss(2436.,2419.,f);
    col=renderBadge(left,p,f,paper,col,.0,.0,1.-stack,blur);
    col=renderBadge(right,p,f,paper,col,.0,.0,1.-stack,blur);
    float bore=ss(2541.,2556.,f);
    float foil=ss(2513.,2533.,f);
    col=renderBadge(launch,p,f,paper,col,bore,foil,1.,.0);
    float aa=.787*1080./size.y;
    if(f>=2530.){
        vec2 q=p/scaleFinal;
        vec2 letter=q-vec2(99.5,0.);
        float d=brandFace(q-vec2(-299.3,.0),163.);
        float u=ss(2555.,2570.,f);
        vec3 ink=vec3(.032,.035,.038);
        col=mix(col,mix(paper,ink,cover(d,aa)),u);
        float t=curve(2534.,2564.,f,1.817);
        float t2=curve(2543.,2575.,f,1.88);
        float first=fullInk(letter-vec2(33.*(1.-t),14.*(1.-t)),aa+(1.-t)*7.)*ss(45.,33.,letter.x-33.*(1.-t));
        float second=fullInk(letter-vec2(29.*(1.-t2),14.*(1.-t2)),aa+(1.-t2)*7.)*ss(46.,61.,letter.x-29.*(1.-t2));
        col=mix(col,ink,max(t*first,t2*second));
    }
    col+=.0091*(grain(gl_FragCoord.xy+min(f,2587.)*.041)-.5)*(1.-clean);
    fragColor=vec4(col,1.);
}
