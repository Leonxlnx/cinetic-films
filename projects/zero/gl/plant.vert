// Nelumbo nucifera. The form unfurls by changing the curvature of its
// midribs at nearly fixed arc length. u and v stay fixed to the tissue.
uniform int organ;
uniform ivec2 grid;
out vec3 worldPos;
out vec3 worldNormal;
out vec3 veinDir;
out vec2 st;
out vec4 species;

float phase(float id){
    float rank=clamp((id-4.)/23.,0.,1.);
    float begin=.006+.387*rank+.034*h1(id+13.);
    float end=.61+.37*rank-.039*h1(id+6.);
    if(id<4.) {begin=-.024;end=.492+.072*h1(id);}
    return smoothstep(begin,end,pose.x);
}

// Cross-section of a closed tepal. Four shorter outer sepals lie just
// outside the shared envelope. Closed longitude is a material coordinate,
// so the overlap unwinds without a painted-on seam.
float envelope(float h){
    float swell=pow(max(.0000001,sin(PI*h)),.72);
    return .106*(1.-h)+.254*swell*(1.12-.29*h)+.002;
}
vec2 arcAt(float a,float b,float t){
    float d=(b-a);
    if(abs(d)<.0008)return t*vec2(sin(a),cos(a));
    float angle=a+t*d;
    return vec2(cos(a)-cos(angle),sin(angle)-sin(a))/d;
}
float widthAt(float t,float id){
    float shape=pow(max(.0000001,sin(PI*t)),.624+.129*h1(id+2.42))*(1.09-.172*t);
    shape+=.221*(1.-smoothstep(.0,.25,t));
    shape*=1.-.172*smoothstep(.633,.982,t);
    shape*=1.+.014*sin(t*19.+id*13.)+.006*sin(37.*t+id*7.);
    return shape+.0007;
}
#include_exhibit

vec3 tepal(vec2 q,float id){
    float a=2.*q.x-1.,t=q.y;
    float rank=clamp((id-4.)/23.,0.,1.);
    float blade=h1(id+14.2),wave=h1(id+8.66),hitch=h1(id+37.);
    float g=phase(id);
    float openPulse=sin(PI*g);
    bool sepal=id<4.;
    float len=mix(.984,.743,rank)+mix(-.031,.037,blade);
    float baseR=.127-.006*rank;
    float baseY=-.102+.113*rank;
    float theta0=.713-.121*rank;
    float theta1=-1.047+.132*rank;
    float angle=mix(.67,1.486,pow(max(.00001,1.-rank),.9))+.209*(wave-.45);
    float bowl=.48+.304*blade-.197*rank;
    float phi=id*GOLD+.094*(blade-.5);
    float halfWidth=mix(.388,.217,rank)*(1.+.134*(wave-.5));
    float petiole=.074-.017*rank;
    if(sepal){
        phi=.23+id*PI*.5+.09*(wave-.5);
        len=.531+.115*wave;
        baseR=.119;
        baseY=-.097;
        theta0=.986;
        theta1=-.781;
        angle=1.838+.193*(wave-.5);
        halfWidth=.228;
        bowl=.309;
        petiole=.077;
    }
    float sway=.011*sin(pose.w*1.17+id*2.)+.013*cos(.721*pose.w+id);
    angle+=sway+.036*openPulse*cos(.57*id);

    // Keep length along the midrib while the shoulder spreads, then
    // reverse curvature in the last fifth to curl the tip outward.
    #ifndef BROWSER
    float printing=exhibit.x>2.5?smoothstep(.068,.771,exhibit.y):0.;
    angle=mix(angle,1.51-.019*wave,printing);
    bowl=mix(bowl,.129+.039*blade,printing);
    #else
    const float printing=0.;
    #endif
    float split=.722+.122*wave;
    float start=mix(theta0,angle+bowl,g);
    float stop=mix(theta1,angle-bowl,g);
    float at=mix(start,stop,split);
    float curl=(.076+.923*hitch)*(.62+.38*(1.-rank))*g;
    curl*=1.-.827*printing;
    float tail=max(0.,(t-split)/(1.-split));
    vec2 meridian=arcAt(start,stop,min(t,split));
    meridian+=arcAt(at,stop+curl,tail)*(1.-split);
    float theta=mix(start,stop,t)+curl*tail;
    vec2 upright=arcAt(theta0,theta1,t);
    vec2 base=vec2(baseR+petiole*smoothstep(.0,.179,t),baseY);

    // Derive the closed pose from one compact egg-shaped envelope.
    float h=.84*t+.16*smoothstep(0.,1.,t);
    if(sepal)h*=.48+.131*wave;
    float profile=envelope(h);
    float shape=widthAt(t,id);
    float narrow=.073*rank*pow(max(.0001,sin(PI*h)),.79);
    float closedRadius=profile-narrow;
    closedRadius+=shape*(.008*(blade-.5)-.021*a-.009*a*a);
    closedRadius+=.0045*t*(wave-.37);
    if(sepal)closedRadius=profile+.027+.0063*shape*(.7-a)+.003*wave;
    float closedY=-.098+h*(.979-.109*rank)+.074*rank;
    closedY+=(blade-.43)*.021*t*t;
    vec2 wrapped=vec2(max(.0013,closedRadius),closedY);
    vec2 delta=wrapped-(base+len*upright);
    vec2 place=base+len*meridian+delta*sq(1.-g);
    float r=place.x;
    float y=place.y;

    float span=halfWidth*shape;
    float curvature=mix(.966,.612,g);
    float safeR=max(.005,r);
    float phiHalf=atan(span*curvature/safeR)/curvature;
    float arc=a*phiHalf;
    float drift=(.013*openPulse+.024*g+.007)*sin(t*3.5+id*2.35);
    // Each edge ripples along the arc while the tissue cups transversely.
    float edge=sq(sq(a));
    float chord=(.17+.12*blade)*(1.-.26*t)*a*a;
    chord+=(.09+.111*hitch)*a+.121*(wave-.5)*a*a*a;
    float lift=span*chord*g;
    lift+=.021*edge*shape*sin(t*9.+id*2.+a)*g;
    lift+=.0081*shape*edge*sin(t*21.+a*5.+id*19.)*(.22+.78*g);
    lift+=.0052*shape*sin(8.*a+2.*t+id*2.)*(.41+abs(a))*(.19+.81*g);
    lift+=.0033*shape*cos(a*14.+id*4.+.55*t)*sq(a)*(.23+.77*g);
    lift-=.027*sq(sq(t))*sin(TAU*(hitch+.09*t))*g;
    float twist=.022*sin(t*6.+wave*9.)*t+(.214*(hitch-.5))*t*t*g;
    float natural=g*SILK*(1.-printing);
    lift+=natural*(.028*pow(t,6.)*(hitch-.421)+.0067*shape*edge*sin(32.*t+7.*id+a));
    twist+=.028*natural*t*t*sin(2.71*id);
    lift*=1.-.511*printing;
    phi+=(drift+twist)*(1.-.641*printing);
    float opening=max(.0014,r-lift*cos(theta));
    vec3 axial=radial(phi);
    vec3 crosswise=vec3(-axial.z,0.,axial.x);
    float flatten=smoothstep(.057,.467,safeR)*g;
    vec3 curved=opening*radial(phi+arc);
    vec3 extended=opening*axial+span*a*crosswise;
    vec3 p=mix(curved,extended,flatten*.94);
    p.y=y+lift*sin(theta);
    p.y+=g*shape*(.023+.019*wave)*a*a*sin(theta);
    // Keep the sepal flanks below the first visible ring as they spread.
    if(sepal)p.y-=g*smoothstep(.00,.093,t)*(.018+.028*edge+.013*t);
    return p;
}

vec3 stem(vec2 q,float id){
    float a=q.x*TAU,t=q.y;
    float y=-2.72+3.683*min(t,.63)+1.159*max(0.,t-.63);
    float cap=smoothstep(-.277,-.074,y);
    float r=.032+.0037*sq(y)+.104*cap-.062*smoothstep(-.071,.024,y);
    r-=.032*smoothstep(-.116,-.024,y);
    r*=1.+.009*sin(a*13.+y);
    return radial(a)*r+vec3(.066*sin(y*1.25)*y,y,.042*sq(y));
}

vec3 carpel(float id){
    float scale=.88+.12*smoothstep(.2,.82,pose.x);
    float phi=id*GOLD+.134+CORE*.137*(h1(id+14.76)-.5);
    float radialDistance=.116*scale*sqrt((id+.45)/22.)+CORE*.0032*(h1(id+5.33)-.5);
    vec3 center=radial(phi)*radialDistance;
    center.y=.225-.32*sq(radialDistance)+.0023*h1(id+2.);
    center.y-=CORE*(.0081-.179*sq(radialDistance));
    return center;
}

vec3 heart(vec2 q,float id){
    float a=q.x*TAU,t=q.y;
    float b=smoothstep(.2,.82,pose.x);
    float rise=sat(t/.53);
    float cap=sat((t-.53)/.47);
    float r=mix(.064,.139,smoothstep(.0,.949,rise))+.003*sin(5.*a+.9)*sin(t*PI);
    r+=.039*(1.-smoothstep(.067,.234,t));
    float cuff=1.-smoothstep(.0,.089,abs(t-.53));
    r+=CORE*(.0011*sin(a*8.+.39)+.00139*cos(a*3.-.27))*cuff;
    r*=1.-cap;
    r*=.88+.12*b;
    float y=mix(-.087,.214,.62*rise+.38*smoothstep(0.,1.,rise));
    vec3 p=r*radial(a);
    p.y=y+.005*sin(PI*cap*.5)+.003*smoothstep(0.,.157,cap);
    p.y+=.00181*sin(7.*a)*smoothstep(.41,.54,t)*(1.-smoothstep(.547,.613,t));
    if(t>.515){
        float near=.1;
        for(int i=0;i<22;i++){
            vec2 d=p.xz-carpel(float(i)).xz;
            near=min(near,dot(d,d));
        }
        // A dished lid with a shallow rolled lip at every carpel.
        float pocket=1.-smoothstep(.00006-.000013*CORE,.00026+.00001*CORE,near);
        p.y-=.009*pocket;
        p.y+=.0018*(1.-smoothstep(.00027,.00047,near));
        float lip=1.-smoothstep(.0000,.000183,abs(near-.000216));
        p.y+=CORE*(.00163*lip+.00142*cuff*sin(a*4.+.72)-.0018*sq(cap));
        p.y+=CORE*r*.0035*cos(a*5.+cap*9.);
    }
    return p;
}

vec3 filament(vec2 q,float id){
    float a=q.x*TAU,t=filamentTime(q.y);
    float rank=id/207.;
    float bend=h1(id+7.);
    float s=h1(id+41.);
    float phi=id*GOLD+sin(id*12.354)*.019;
    float d=.11+.024*rank;
    float g=smoothstep(.21,.89,pose.x);
    float r=d+t*(.006+.012*(s-.5))+t*t*(.011+(.063+.052*rank)*g+.026*(s-.5));
    float tang=.011*t*sin(t*6.+id)+.017*t*(bend-.5);
    float h=(.256-.078*rank+.049*(s-.46))*t;
    h+=.012*sin(t*PI)*bend;
    float top=smoothstep(.53,.69,t)*(1.-smoothstep(.881,.966,t));
    float aw=(.0023+.0017*t+.0028*top)*(1.-.91*smoothstep(.958,1.,t));
    aw*=1.-.282*top*sq(cos(a));
    // Give each filament a separate paired anther and a curved, cream
    // appendage with a blunt tip. More of its samples lie at that tip.
    float capsule=smoothstep(.502,.63,t)*(1.-smoothstep(.823,.927,t));
    float crest=smoothstep(.879,.948,t);
    float appendage=(.00232+.00079*t+.00392*capsule+.00171*crest);
    appendage*=mix(.921,1.092,h1(id+.371));
    appendage*=1.-.919*smoothstep(.965,1.,t);
    appendage*=1.-.301*capsule*sq(cos(a+id));
    aw=mix(aw,appendage,CORE);
    float curl=(.004+.004*bend)*sin(PI*sat((t-.57)*2.32558));
    float hook=smoothstep(.796,1.,t)*(.0052+.018*abs(s-.5));
    tang+=.003*top+.007*(s-.5)*t;
    float cant=CORE*(h1(id+7.82)-.5);
    tang+=cant*(.017*smoothstep(.39,.852,t)+.024*crest);
    r+=CORE*(.009*crest*(bend-.151)+.003*top*sin(id*3.132));
    h+=CORE*(.0063*top*(bend-.28)-.005*crest*sq(s));
    return radial(phi)*(r+aw*cos(a)+curl-hook)+radial(phi+PI*.5)*(tang+aw*sin(a))+vec3(0.,h-.022,0.);
}

vec3 stigma(vec2 q,float id){
    float a=q.x*TAU,t=q.y;
    float axis=.013*(.83+.18*h1(id));
    vec3 bulb=radial(a)*axis*sin(t*PI)+vec3(0.,-.0082*cos(t*PI)+.0018*h1(id*3.),0.);
    float r=axis*(.61+.39*smoothstep(.038,.37,t));
    float cup=smoothstep(.52,1.,t);
    r*=1.-cup;
    r*=1.+.063*sin(3.*a+id*13.8)+.086*cos(2.*a-id*4.44);
    float take=smoothstep(.0,.64,t);
    float h=mix(-.0107,.0053,take)+.0018*sin(PI*cup)-.00187*sq(cup);
    h+=.0007*(1.-cup)*cos(3.*a+id)*take;
    vec3 lip=radial(a)*r+UP*h;
    return mix(bulb,lip,CORE)+carpel(id);
}

vec3 dew(vec2 q,float id){
    float blade=4.+floor(h1(id+2.02)*20.);
    float a=q.x*TAU,t=q.y*PI;
    vec2 uv=vec2(.124+.762*h1(id+8.),.36+.493*h1(id+15.));
    float r=.0026+.016*pow(h1(id+2.7),3.);
    vec3 p=tepal(uv,blade);
    vec3 d=normalize(tepal(uv+vec2(.001,0.),blade)-p);
    vec3 v=normalize(tepal(uv+vec2(0.,.001),blade)-p);
    vec3 n=normalize(cross(d,v));
    if(id<18.)n=-n;
    return p+n*.47*r+(radial(a)*sin(t)+UP*cos(t))*r;
}

#include_collect

vec3 pointAt(vec2 q,float id){
    q=clamp(q,vec2(0.),vec2(1.));
    #ifndef BROWSER
    if(exhibit.x>.5&&exhibit.x<2.5)return exhibitPoint(q,id);
    #endif
    vec3 point;
    if(organ==0)point=tepal(q,id);
    else if(organ==1)point=stem(q,id);
    else if(organ==2)point=heart(q,id);
    else if(organ==3)point=filament(q,id);
    else if(organ==4)point=stigma(q,id);
    else point=dew(q,id);
    #ifdef BROWSER
    return lean(point);
    #else
    return collectBlade(point,id);
    #endif
}

void main(){
    float id=float(gl_InstanceID);
    vec2 uv=vec2(gl_VertexID%(grid.x+1),gl_VertexID/(grid.x+1))/vec2(grid);
    st=uv;
    vec3 p=pointAt(uv,id);
    worldPos=p;
    #if defined(SUN_PASS)
    gl_Position=vec4(toLight(p),1.);
    #else
    vec2 dx=vec2(.0007,0.),dy=vec2(0.,.0007);
    vec3 d=pointAt(uv+dx,id)-pointAt(uv-dx,id);
    vec3 v=pointAt(uv+dy,id)-pointAt(uv-dy,id);
    worldNormal=normalize(cross(d,v)+vec3(0.,1.e-10,0.));
    veinDir=normalize(v+vec3(0.,1.e-8,0.));
    species=vec4(id,h1(id+73.),phase(id),max(0.,id-4.)/23.);
    if(exhibit.x>.5&&exhibit.x<2.5&&organ==0)species=vec4(id+8.,h1(id+71.),.96,.14);
    gl_Position=project(p);
    #endif
}
