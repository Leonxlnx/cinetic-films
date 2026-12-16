// Time becomes optically solid. Each glyph has its own moving basis.
// Through paths are solved in the same model coordinates as the front face.
uniform sampler2D room;
uniform sampler2D depthField;
uniform sampler2D daylight;
uniform vec3 lamp;
uniform vec4 centre0;
uniform vec4 centre1;
uniform vec4 centre2;
uniform vec4 centre3;
uniform vec4 turn0;
uniform vec4 turn1;
uniform vec4 turn2;
uniform vec4 turn3;
uniform int polish;
const float VIEW=2180.;
const float Z=.096;
const float ROUND=.023;
const float WIDTH=1032./780.;
const float INF=12000.;
const float MINMARCH=.00028;
struct Object{mat3 basis;vec3 pos;float unit;float index;float strength;};
struct Surface{float range;float aa;float id;vec3 q;vec3 normal;vec3 rd;mat3 basis;float unit;float edge;float strength;};
Object model(vec4 code,vec4 turn,float index){
    vec3 ca=cos(turn.xyz),sa=sin(turn.xyz);
    mat3 x=mat3(1.,0.,0.,0.,ca.x,sa.x,0.,-sa.x,ca.x);
    mat3 y=mat3(ca.y,0.,-sa.y,0.,1.,0.,sa.y,0.,ca.y);
    mat3 z=mat3(ca.z,sa.z,0.,-sa.z,ca.z,0.,0.,0.,1.);
    mat3 r=z*y*x;
    vec3 center=vec3(code.xy,VIEW)*code.w/VIEW;
    return Object(r,center,code.z*code.w/VIEW,index,turn.w);
}
float silhouette(vec2 q,float id){
    if(id==1.)return abs(length(q)-.4335)-.0825;
    vec2 p=q/WIDTH+.5;
    p.x=(p.x+id)/3.;
    return textureLod(depthField,p,0.).x;
}
float field(vec3 q,float id){
    float side=silhouette(q.xy,id);
    vec2 k=vec2(side,abs(q.z)-Z)+ROUND;
    return min(max(k.x,k.y),0.)+length(max(k,vec2(0.)))-ROUND;
}
vec3 normalAt(vec3 q,float id){
    const vec2 e=vec2(.003763,0.);
    vec2 grad=vec2(silhouette(q.xy+e.xy,id)-silhouette(q.xy-e.xy,id),
                   silhouette(q.xy+e.yx,id)-silhouette(q.xy-e.yx,id));
    float l=length(grad);
    vec2 n=grad/max(.0001,l);
    float side=silhouette(q.xy,id);
    vec2 k=vec2(side,abs(q.z)-Z)+ROUND;
    vec2 w=max(k,vec2(.0));
    if(max(w.x,w.y)<.00001)w=k.x>k.y?vec2(1.,0.):vec2(0.,1.);
    float rounded=.173*exp(-abs(side)*25.);
    vec2 bend=q.xy*vec2(.039,.042);
    return normalize(vec3(n*(w.x+w.y*rounded)+bend*w.y,sign(q.z)*w.y));
}
vec2 interval(vec3 p,vec3 r){
    vec3 bounds=vec3(.547,.551,Z+.006);
    vec3 a=(-bounds-p)/r;
    vec3 b=(bounds-p)/r;
    vec3 lo=min(a,b);vec3 hi=max(a,b);
    return vec2(max(max(lo.x,lo.y),lo.z),min(min(hi.x,hi.y),hi.z));
}
void trace(inout Surface best,Object obj,vec3 ray){
    if(obj.strength<=.001)return;
    vec3 o=(-obj.pos*obj.basis)/obj.unit;
    vec3 rd=ray*obj.basis;
    vec2 slab=interval(o,rd);
    float t=max(0.,slab.x);
    if(t>slab.y||t*obj.unit>best.range)return;
    float px=1.27*t/VIEW*(1920./size.x);
    float d=1.;
    vec3 p;
    float nearEdge=1.;
    float previous=1.;
    for(int j=0;j<20;j++){
        p=o+t*rd;
        d=field(p,obj.index);
        nearEdge=min(nearEdge,d);
        if(d<MINMARCH||d>previous&&d<px*.64)break;
        previous=d;
        t+=max(d*.949,MINMARCH);
        if(t>slab.y+.00012)return;
    }
    if(t*obj.unit>best.range||d>px*.72)return;
    vec3 N=normalAt(p,obj.index);
    float depth=dot(N,-rd);
    float aa=sat(.49+depth*4.4-d/max(.00038,px));
    if(aa<=.012)return;
    best=Surface(t*obj.unit,aa,obj.index,p,N,rd,obj.basis,obj.unit,silhouette(p.xy,obj.index),obj.strength);
}
vec3 environment(vec3 dir,float lod){
    vec2 st=vec2(atan(dir.z,dir.x)/TAU+.738,asin(clamp(dir.y,-.999,.999))/PI+.435);
    vec3 light=pow(textureLod(daylight,st,lod).rgb,vec3(2.42))*1.63;
    float edge=gaussian((dir.y-.24*dir.x+.16)*10.);
    float slit=gaussian((dir.x+.34*dir.y-.16)*26.);
    float bright=gaussian((dir.x+.34*dir.y-.16)*4.);
    float band=progress(.05,.074,abs(dir.y+.26*dir.x-.09));
    float panel=progress(.12,.23,abs(fract((dir.x+dir.y*.31)*3.)-.5));
    float floorLight=progress(-.4,.74,dir.y);
    vec3 inside=vec3(.003,.008,.019)*(.54+floorLight);
    vec3 glass=light*vec3(.51,.68,.863)*(.22+.89*panel)*band;
    vec3 tone=inside+glass;
    tone+=vec3(.83,.94,1.08)*(.91*edge+.41*floorLight+bright*.35);
    tone+=vec3(1.,.58,.22)*1.58*slit;
    return tone;
}
vec3 sampleRoom(vec2 at,float lod){
    vec2 limit=.5-abs(at-.5);
    float clean=progress(-.21,.01,min(limit.x,limit.y));
    return mix(vec3(.016,.039,.096),textureLod(room,at,lod).rgb,clean);
}
vec3 through(Surface s,vec3 inray,out float distance,out float fres,out vec3 outDir){
    float eta=1.538;
    float t=.0013;
    vec3 e=s.q+inray*t;
    float d=0.;
    for(int j=0;j<13;j++){
        d=-field(e,s.id);
        if(d<.00053)break;
        t+=max(.00052,d*.962);
        e=s.q+inray*t;
    }
    vec3 n=normalAt(e,s.id);
    vec3 outside=refract(inray,-n,eta);
    bool bounce=dot(outside,outside)<.1||dot(inray,n)<0.;
    if(bounce){
        outside=reflect(inray,n);
        t*=1.46;
    }
    distance=t;
    fres=bounce?1.:pow(1.-max(0.,dot(inray,n)),4.9);
    outDir=s.basis*outside;
    vec3 original=s.basis*s.rd;
    vec2 slope=outDir.xy/max(.35,outDir.z)-original.xy/max(.25,original.z);
    vec2 offset=(s.basis*(inray-s.rd)).xy*t*s.unit;
    vec2 at=uv+(slope*460.+offset)/gate;
    vec2 ca=(at-uv)*.032;
    float gloss=bounce?4.7:1.55;
    vec3 image=vec3(sampleRoom(at-ca,gloss).r,sampleRoom(at,gloss).g,sampleRoom(at+ca,gloss).b);
    if(bounce)image=mix(image,environment(outDir,4.52),.87);
    return image;
}
vec3 shade(Surface s,vec3 bg,vec3 ray){
    vec3 n=s.basis*s.normal;
    vec3 ri=reflect(ray,n);
    vec3 r=refract(s.rd,s.normal,1./1.53);
    float incidence=sat(dot(n,-ray));
    float f=.042+.958*pow(1.-incidence,4.82);
    vec3 env=environment(ri,3.8);
    float path,backF;
    vec3 outDir;
    vec3 optic=through(s,r,path,backF,outDir);
    vec3 tint=vec3(.073,.25,.49);
    vec3 absorption=exp(-path*vec3(11.62,6.1,2.1));
    float side=1.-abs(s.normal.z);
    vec3 origin=s.range*ray;
    vec3 sun=vec3(lamp.xy-centre,VIEW)*1.224;
    vec3 source=normalize(sun-origin);
    float backLight=sat(-dot(n,source));
    float rim=exp(-abs(s.edge)*49.);
    float glint=gaussian((s.edge+.0145)*359.);
    float distance=length(uv*gate-lamp.xy);
    float strength=gaussian((distance-lamp.z)/(.84*lamp.z));
    float spark=gaussian((distance-lamp.z)/(.2*lamp.z));
    float shine=pow(max(0.,dot(source,outDir)),103.);
    float burn=max(0.,dot(n,normalize(vec3(.82,-.97,.31))));
    float scan=gaussian((s.q.y-s.q.x*.68+.41*sin(4.05*time+s.id*.42))/.16);
    float bevel=side*.79+glint+rim*.27;
    vec3 deep=vec3(.003,.014,.029);
    vec3 rgb=optic*absorption*(.76+.59*backF);
    rgb=mix(rgb,env,f);
    rgb+=deep*(1.-absorption)+vec3(.09,.145,.218)*(.24*backLight+.35*scan);
    rgb+=vec3(.45,.65,.866)*bevel*(.16+.38*scan+.31*incidence);
    vec3 sunlight=vec3(1.,.626,.276);
    rgb+=sunlight*bevel*(.176*strength+.64*spark+.42*burn);
    rgb+=sunlight*(.67*shine+.051*strength+.12*spark);
    if(polish==2){
        vec3 ivory=mix(vec3(.36,.43,.524),vec3(.895,.719,.493),sat(.51-.67*s.q.y));
        float film=(.73+.26*scan+.14*sin(time+s.q.x*3.));
        rgb=mix(rgb,ivory*film+env*.18,.83*progress(.75,.988,abs(s.normal.z)));
    }
    if(polish==3){
        vec3 frost=vec3(.39,.622,.859)*(.49+.33*scan+.17*strength);
        rgb+=frost*abs(s.normal.z);
    }
    if(polish>=4){
        // The soft extinction in the body of this filter is strongest in blue.
        // Narrow bands of reflected sky appear along the polished shoulders.
        float v=.58+(.41*s.q.x+.73*s.q.y);
        float shift=.11*sin(1.23*time+.39*s.id);
        vec3 amber=vec3(1.,.452,.139);
        vec3 cream=vec3(.923,.772,.634);
        vec3 ink=vec3(.018,.014,.026);
        vec3 gas=vec3(.079,.118,.165);
        float graze=exp(-abs(s.edge)*22.);
        float corner=progress(-.051,-.017,s.edge);
        float sweep=gaussian((v+.3*graze-1.727*(time-11.48)+.17*s.id+shift)*7.4);
        float sheen=progress(.017,.42,v+shift*.183+.16*s.normal.x);
        float strip=gaussian((v+.146+.6*glint+.16*shift)*5.45)+.39*gaussian((v-.712+shift)*12.);
        float frontNorm=abs(s.normal.z);
        vec3 wet=optic*exp(-path*vec3(5.2,6.31,7.88));
        vec3 metal=gas*(.46+.47*sheen)+cream*(.034+.21*strip);
        vec3 patina=vec3(.64,.795,1.);
        vec3 rimLight=mix(patina,amber,progress(.091,.664,strength+.22*burn))*(.23+1.62*glint+.28*shine);
        float selected=progress(.63,.98,frontNorm);
        vec3 layers=env*(.117+.54*f+.23*graze)+wet*(1.12+.43*backF);
        vec3 facets=mix(ink+layers*.27,metal+layers*.61,selected);
        facets+=rimLight*(.34*graze+.41*glint+.12*sweep+.11*side);
        facets+=amber*(.054*strength+.111*spark+.31*shine+.07*corner);
        facets+=cream*sweep*(.046+.041*selected);
        if(polish==5){
            float opacity=sat(.67-.36*strength+.24*sheen-.26*strip);
            vec3 moonlight=mix(vec3(.481,.388,.312),vec3(.702,.628,.576),sheen);
            facets=mix(facets,moonlight*opacity+facets*.27,.716*selected);
        }
        rgb=facets;
    }
    return mix(bg,rgb,s.strength*s.aa);
}
vec3 caustic(vec2 q,vec4 center,vec4 pose,float id){
    vec2 v=(q-center.xy)/center.z;
    vec2 sun=lamp.xy-centre;
    vec2 offset=normalize(center.xy-sun+vec2(.01,-.16));
    v-=.047*offset+vec2(.006,.078);
    v=turn(v,-pose.z);
    v.x*=1.+.45*abs(pose.y);
    v.y*=1.+.43*abs(pose.x);
    if(max(abs(v.x),abs(v.y))>.64)return vec3(0.);
    float d=silhouette(v,id);
    float shadow=progress(.062,-.083,d);
    float lines=gaussian((d+.036)*47.);
    float wash=gaussian((d+.041)*14.);
    float scatter=pow(.5+.5*cos(v.y*7.9+time*3.6+v.x*9.),2.1);
    float streak=(.065*lines+.025*wash)*scatter;
    vec3 caustics=vec3(.96,.529,.233)*streak-vec3(.004,.007,.012)*shadow;
    return caustics*pose.w;
}
void main(){
    vec2 q=(uv-.5)*gate;
    vec3 ray=normalize(vec3(q,VIEW));
    Surface s;s.range=INF;
    trace(s,model(centre0,turn0,0.),ray);
    trace(s,model(centre1,turn1,1.),ray);
    trace(s,model(centre2,turn2,0.),ray);
    trace(s,model(centre3,turn3,2.),ray);
    float breathe=progress(11.116,11.502,time)*(1.-progress(12.387,12.941,time));
    float r=length(uv*gate-lamp.xy)/lamp.z;
    float off=progress(.88,1.37,r)*breathe;
    float blur=off*max(0.,4.91+log2(size.x/1920.));
    vec3 base=sampleRoom(uv,blur);
    vec3 matte=vec3(.004,.012,.026)*(.45+.77*uv.y);
    vec3 bg=mix(base,matte,.73*off);
    bg+=vec3(.157,.084,.032)*exp(-abs(r-1.)*3.)*breathe;
    if(polish>=4){
        vec3 ca=caustic(q,centre0,turn0,0.)+caustic(q,centre1,turn1,1.)+
             caustic(q,centre2,turn2,0.)+caustic(q,centre3,turn3,2.);
        bg+=ca*breathe;
    }
    if(s.range<INF)bg=shade(s,bg,ray);
    if(polish>=4){
        float event=gaussian((time-11.634)*7.75);
        vec2 delta=uv*gate-lamp.xy-lamp.z*vec2(-.561,-.825);
        bg+=glassFlare(delta,67.)*.36*event;
        bg+=vec3(.128,.071,.032)*gaussian(length(delta)/193.)*event;
    }
    pixel=vec4(bg,1.);
}
