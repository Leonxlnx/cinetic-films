// Orthographic-like macro projection of a wet film, then a magnified view
// of both interfaces. 1 model unit = film radius. theta=pose, roll=squeeze.
// control: nanometres, interface exaggeration, wave front in radius units,
//          collimated beam strength. extra: wire, graphic energy, incidence,
//          background key. World +z is toward the camera. Local +z points
//          from the lower interface through the upper one.

struct View {vec3 o; vec3 v; float aspect; float pr; float h;};
struct Surface {float inside;float along;vec3 p;vec3 n;float r;};

const float focus=5.5;
float axisInc(){return extra.z>.1?extra.z:.755;}
View setup(vec2 xy){
    vec2 scr=rotate(-squeeze)*(xy-center)/radius;
    float s=sin(pose),c=cos(pose);
    vec3 cam=vec3(0.,focus*s,focus*c);
    vec3 dir=normalize(vec3(scr.x,scr.y*c,scr.y*-s)-cam);
    float h=.0004+control.y*(control.x/650.)*.348;
    return View(cam,dir,c,pixel/radius,h);
}
float ripple(vec2 q){
    float r=length(q);
    float tether=sat(1.-r*r);
    float a=sin(5.*q.x-4.*q.y+time*.8)+.53*cos(4.4*q.x+8.1*q.y-time*1.1);
    float b=.36*sin(16.6*q.x-4.1*q.y+time*.43)*sin(2.6*q.y+1.);
    float ring=exp(-22.*abs(1.-r));
    return (.016*(a+b)*tether+.019*ring)*(1.-.88*control.y);
}
Surface membrane(View q,float z,float k){
    float along=(z-q.o.z)/min(-.002,q.v.z);
    vec3 p=q.o+q.v*along;
    if(length(p.xy)>1.18)return Surface(0.,100.,p,vec3(0.,0.,k),2.);
    for(int j=0;j<2;j++){
        along=(z+ripple(p.xy)-q.o.z)/min(-.002,q.v.z);
        p=q.o+q.v*along;
    }
    float r=length(p.xy);
    float pix=q.pr*(1.+abs(p.y)*.65)/(.7+.3*q.aspect);
    float mask=stepSoft(1.+.66*pix,1.-.66*pix,r);
    vec2 e=vec2(.002,0.);
    vec2 slope=.25e3*vec2(ripple(p.xy+e.xy)-ripple(p.xy-e.xy),
                               ripple(p.xy+e.yx)-ripple(p.xy-e.yx));
    vec3 n=normalize(vec3(-slope,1.))*k;
    return Surface(mask,along,p,n,r);
}
vec3 skybox(vec3 r){
    r.xy=rotate(-.27+light)*r.xy;
    float band1=pow(sat(dot(normalize(vec3(-.6,.47,.86)),r)),3.);
    float band2=pow(sat(dot(normalize(vec3(.71,.64,-.47)),r)),8.);
    float band3=pow(sat(dot(normalize(vec3(-.12,-.36,1.)),r)),6.);
    // Broad silk, a warmer kick and two long white tubes.
    vec3 a=vec3(.132,.195,.276)+vec3(.56,.74,.78)*band1+vec3(.47,.55,.72)*band2+vec3(.91,.83,.72)*band3;
    a+=card(r,vec3(-.5,.4,.7),vec2(.35,.8),.21,.06)*vec3(.61,.74,.79);
    a+=card(r,vec3(.24,.91,-.52),vec2(1.055,.052),.15,.016)*vec3(1.,.98,.97)*1.46;
    a+=card(r,vec3(.41,.83,-.63),vec2(.89,.018),.18,.006)*vec3(.83,.94,1.)*2.7;
    return a;
}
vec3 wall(View q,Surface s,float front){
    if(s.inside<=0.)return vec3(0.);
    vec2 p=s.p.xy;
    float cosine=abs(dot(q.v,s.n));
    vec2 v=body(p,time*.65);
    float d=504.+352.*p.y+42.*v.y+22.*sin(4.5*p.x+v.y*3.)+31.*flowA(v*.71).x;
    d+=.101*depthNm(p,v)-50.;
    d-=shift;
    float notch=p.y+.33+.12*flowA(v*.47).x+.044*flowA(v).y;
    d=mix(d,3.8,(1.-stepSoft(-.14,.28,notch))*dark);
    d=mix(d,control.x,uniformity);
    d=clamp(d,1.1,1360.);
    vec3 R=lut(d,cosine);
    vec3 lamp=skybox(reflect(q.v,s.n));
    float noBlack=stepSoft(0.,69.,d);
    vec3 response=(R+.009*noBlack)*lamp*(1.63-.1*front);
    float arc=atan(p.y,p.x);
    float grazing=.4+.53*sin(arc*6.92+.83)*cos(arc*3.06-.18);
    float edgeLight=bell((1.-s.r-.011)/.007)+.53*bell((1.-s.r-.024)/.0093);
    response+=vec3(.59,.83,.9)*(.023+.11*grazing)*edgeLight;
    // The light foreground rim is an actual edge, brightest where it sees
    // the bank. Reduce the visual weight of the top interface in cutaway.
    float meniscus=bell((s.r-.997)/max(.0023,q.pr*1.3));
    float key=clamp(.4+.57*sin(arc*6.2-light)+.56*cos(arc*4.74+1.24),0.,1.);
    vec3 line=vec3(.33,.56,.63)*meniscus*(.37+key*1.53);
    vec3 medium=vec3(.021,.048,.057)*(1.+.38*sin(arc*4.1))*pow(s.r,3.);
    vec3 through=(response*.61+medium)*(.32+.45*front)+line;
    return mix(response+line,through,control.y);
}
// Curvature, hard reflected highlights and a narrow rim under the liquid.
// Use toroidal signed distance and ray marching only near the silhouette.
vec4 wire(View q){
    float w=.018*extra.x;
    if(w<.0005)return vec4(0.);
    float z=q.h*.5;
    float t=(z-q.o.z)/q.v.z;
    vec3 pos=q.o+t*q.v;
    if(abs(length(pos.xy)-1.)>w*1.5/max(.1,q.aspect))return vec4(0.);
    float along=t-w*1.15/max(.1,q.aspect);
    float nearD=1.;
    vec3 best=pos;
    for(int i=0;i<20;i++){
        vec3 hit=q.o+q.v*along;
        float ds=length(vec2(length(hit.xy)-1.,hit.z-z))-w;
        if(ds<nearD){nearD=ds;best=hit;}
        if(ds<q.pr*.11||along>t+2.*w/q.aspect)break;
        along+=max(.00007,.9*ds);
    }
    vec3 normal=normalize(best-vec3(normalize(best.xy),z));
    vec3 r=reflect(q.v,normal);
    vec3 metal=skybox(r);
    float spec=pow(sat(dot(r,normalize(vec3(-.57,-.41,.84)))),8.);
    float lights=1.6*box1(r.z-.53,.085,.014)+1.2*box1(r.z-.29,.028,.004)+.62*box1(r.z+.72,.075,.035);
    lights*=.22+.78*sq(cos(atan(r.y,r.x)*2.1));
    float seedN=noise(vec2(atan(best.y,best.x)*310.,normal.z*32.),1.);
    metal=vec3(.83,.95,1.)*(metal*.075+vec3(.039)+spec*.74+lights)*(1.+.11*seedN);
    float a=1.-stepSoft(.08*q.pr,.84*q.pr,nearD);
    return vec4(metal,a);
}
vec4 crossSection(View q,Surface top,Surface low){
    float A=dot(q.v.xy,q.v.xy),B=dot(q.o.xy,q.v.xy),C=dot(q.o.xy,q.o.xy)-1.;
    float discr=B*B-A*C;
    if(discr<0.||A<.0001)return vec4(0.);
    float arc=sqrt(max(0.,discr));
    vec3 f=q.o+q.v*((-B-arc)/A);
    vec3 g=q.o+q.v*((-B+arc)/A);
    vec2 z=vec2(f.z-ripple(f.xy),g.z-ripple(g.xy));
    float a=box1(z.x,q.h*.5,1.38*q.pr);
    float b=box1(z.y,q.h*.5,1.38*q.pr);
    if(a+b<.001)return vec4(0.);
    vec3 n=normalize(vec3(f.xy,0.));
    float edge=pow(1.-abs(dot(q.v,n)),4.);
    float angle=atan(n.y,n.x);
    float u=.5+z.x/max(q.h,.0002);
    float spec=bell((u-.04)/.028)+.77*bell((u-.98)/.018);
    float gloss=(.21+.46*sq(cos(angle*4.9+time*.19))+edge);
    float rim=1.1*pow(sat(1.-abs(dot(q.v,n))),6.);
    float spot=pow(sat(cos(angle*4.1-time*.13)),14.);
    vec3 water=vec3(.014,.047,.061)*(1.15+1.6*spot+.1*sq(sin(u*PI)));
    water+=vec3(.72,.91,.98)*(spec*.42+rim*.58)*gloss;
    float back=.41*box1(z.y-q.h*.494,.0017,.0021)+.72*bell((z.y+q.h*.48)/.0048);
    water+=vec3(.09,.24,.31)*back*b;
    return vec4(water,a*.83+b*.168);
}
// A finite shaft and its specular core are integrated along the sightline.
// The pulses propagate in optical path units. q.v points away from the lens.
struct Beam {float core;float glow;float along;float nearCamera;};
Beam lineLight(View q,vec3 point,vec3 dir,float rayLen,float age,float idx,float signT,float extent){
    float dotV=dot(q.v,dir);
    vec3 rel=q.o-point;
    float x=(dot(dir,rel)-dotV*dot(q.v,rel))/(1.-dotV*dotV);
    float tView=x*dotV-dot(q.v,rel);
    vec3 lateral=rel+q.v*tView-dir*x;
    float d=length(lateral);
    float width=extent*(1.+.032*abs(x));
    float dt=.0025+q.pr;
    float profileMask=stepSoft(-dt,dt,x)*stepSoft(rayLen+dt,rayLen-dt,x);
    float arrival=age-signT*idx*x;
    float widthFactor=stepSoft(-.10,.06,arrival)*profileMask;
    float pulse=bell((arrival-.022)/.07);
    float profile=bell(d/width);
    float shoulder=bell(d/(3.1*width));
    float body=sqrt(profile)*.15+.73*profile+.55*bell(d/(width*.32));
    float lace=.7+.3*cos(x*68.+d*35.-time*32.);
    body*=1.+.1*sin(x*39.-time*24.)+.17*lace;
    return Beam(body*widthFactor*(.61+1.44*pulse),
                shoulder*widthFactor*(.061+.17*pulse)+.011*bell(d/(9.*width))*widthFactor,x,tView);
}
float dotGlow(View q,vec3 p,float w){
    vec3 rel=q.o-p;
    float d=length(rel-dot(q.v,rel)*q.v);
    return .94*bell(d/w)+.31*bell(d/(w*2.4))+.095*bell(d/(w*4.61));
}
vec3 rays(View q,Surface top,Surface low){
    if(control.w<=0.)return vec3(0.);
    const float ior=1.334;
    float ci=cos(axisInc()),si=sin(axisInc());
    float st=si/ior,ct=sqrt(1.-st*st);
    float offset=q.h*st/ct;
    float lengthV=q.h/ct;
    float phase=control.z;
    vec3 a=vec3(-offset,.086,q.h*.5);
    vec3 b=vec3(.0,.086,-q.h*.5);
    vec3 c=vec3(offset,.086,q.h*.5);
    vec3 incident=vec3(si,0.,-ci);
    vec3 outDir=vec3(si,0.,ci);
    vec3 inner=vec3(st,0.,-ct);
    vec3 innerUp=vec3(st,0.,ct);
    Beam entry=lineLight(q,a,-incident,2.4,phase,1.,-1.,.018);
    Beam pass=lineLight(q,b,incident,2.4,phase-lengthV*ior,1.,1.,.018);
    Beam inside=lineLight(q,a,inner,lengthV,phase,ior,1.,.014);
    Beam bounce=lineLight(q,b,innerUp,lengthV,phase-lengthV*ior,ior,1.,.013);
    Beam first=lineLight(q,a,outDir,2.4,phase,1.,1.,.019);
    Beam second=lineLight(q,c,outDir,2.4,phase-2.*lengthV*ior,1.,1.,.019);
    vec3 result=vec3(.93,.95,.94)*(entry.core*2.59+entry.glow*2.1);
    result+=vec3(.68,.92,1.)*(inside.core*1.27+inside.glow*1.45+bounce.core*.68+bounce.glow*.81);
    vec3 response=lut(control.x,ci);
    float weighted=stepSoft(1.,31.,control.x);
    // Difference in phase after a round trip. In overlap, use the spectral
    // response of the full cavity. The front beam has the phase reversal.
    float sum=first.core+second.core;
    float mixTerm=2.*sqrt(max(0.,first.core*second.core));
    float halo=first.glow+second.glow;
    float crossHalo=2.*sqrt(max(0.,first.glow*second.glow));
    vec3 spec=vec3(.83,.96,1.)*(sum-mixTerm+halo-crossHalo)+min(vec3(2.),response*12.)*(mixTerm+crossHalo);
    result+=spec*.79;
    // Through light survives cancellation at the reflecting surfaces.
    result+=(vec3(1.)-response)*vec3(.59,.83,.91)*(pass.core+pass.glow)*1.03;
    float g1=dotGlow(q,a,.022)*stepSoft(-.08,.02,phase);
    float g2=dotGlow(q,b,.016)*stepSoft(-.08,.02,phase-lengthV*ior);
    float g3=dotGlow(q,c,.017)*stepSoft(-.08,.02,phase-2.*lengthV*ior);
    result+=vec3(.88,.96,1.)*(g1*1.54+g2*.84+g3*.65)*(.12+.88*weighted);
    return result*control.w;
}
vec3 shadeSheet(vec2 xy){
    View q=setup(xy);
    Surface a=membrane(q,q.h*.5,1.);
    Surface b=membrane(q,-q.h*.5,-1.);
    vec3 base=abyss(xy);
    vec3 top=wall(q,a,1.);
    vec3 low=wall(q,b,0.);
    vec4 edge=crossSection(q,a,b);
    vec4 ring=wire(q);
    vec3 lightRays=rays(q,a,b);
    vec3 col=top*a.inside+low*b.inside*(.1+.72*control.y);
    col=mix(col,col*.36+edge.rgb,edge.a*control.y);
    col=mix(col,ring.rgb,ring.a);
    col+=lightRays;
    vec3 outc=transfer(col);
    return base+(1.-base)*outc;
}
void main(){
    vec2 xy=world;
    vec3 outc=vec3(0.);
    int n=(quality>=2)?2:1;
    for(int j=0;j<n;j++){
        vec2 aaShift=(n==2)?(float(j)-.5)*vec2(.32,.54)*pixel:vec2(0.);
        outc+=shadeSheet(xy+aaShift);
    }
    fragColor=vec4(dither(outc/float(n),gl_FragCoord.xy),1.);
}
