// Magnified cutaway from the crest of the actual sphere. A moving, wet
// meniscus is left along the cutting plane. Both reflected paths use the
// local surface normals and Snell's law, with measured reflected power.
//
// local x = right, y = down, z = out of screen. Radius is one. An oblique
// camera peers down across the split in the sphere. The front cap z > 0 is
// cut away. In the first beat move that cut toward the observer to close it.
//
// control.x = thickness in nm, .y = radial exaggeration,
//         .z = first wavefront position, .w = studio beam intensity
// extra.x = lit surface, .y = thickness ripple,
//       .z = incidence (radians), .w = distance of the cut
// center   = optical tangent at the top pole; pose = view pitch.
uniform float azimuth,polish;
#define finesse sat(polish)
#define airy sat(polish-1.)
const vec3 C=vec3(0.,1.,0.);
const float nWater=1.334;
struct View {vec3 o;vec3 v;vec2 scr;float pix;float h;};
View setup(vec2 xy){
    vec2 scr=rotate(-squeeze)*(xy-center)/radius;
    float s=sin(pose),c=cos(pose);
    float cut=max(0.,extra.w);
    float ca=cos(azimuth),sa=sin(azimuth);
    float x=(scr.x-cut*sa)/ca;
    float y=(scr.y-(-x*sa+cut*ca)*s)/c;
    vec3 cam=vec3(x,y,cut);
    vec3 dir=vec3(sa*c,s,-ca*c);
    float h=.000002+control.y*(control.x/620.)*.084;
    return View(cam,dir,scr,pixel/radius,h);
}
vec2 roots(vec3 o,vec3 d,float r){
    vec3 a=o-C;
    float b=dot(a,d);
    float det=b*b+r*r-dot(a,a);
    float q=sqrt(max(.0,det));
    return vec2(-b-q,-b+q);
}
vec2 project(vec3 p){
    float ca=cos(azimuth),sa=sin(azimuth);
    return vec2(p.x*ca+p.z*sa,p.y*cos(pose)+(-p.x*sa+p.z*ca)*sin(pose));
}
float rough(vec2 p,float t){
    return .54*sin(16.1*p.x+11.7*p.y+t*.81)+.23*sin(24.8*p.x-52.*p.y-t*.61)+.106*sin(73.7*p.x+29.7*p.y-t*.52)+.052*sin(137.8*p.x-45.5*p.y+t*.39);
}
vec3 silk(vec3 r,float key){
    float angle=light;
    r.xz=rotate(angle)*r.xz;
    float direct=pow(sat(dot(normalize(vec3(-.25,-.6,-.65)),r)),3.);
    float edge=pow(sat(dot(normalize(vec3(-.2,-.8,.07)),r)),5.);
    float lamp=card(r,vec3(-.34,-.19,-.88),vec2(.31,.125),.43,.026);
    float strip=card(r,vec3(-.16,-.6,-.7),vec2(.58,.018),.21,.009);
    float back=card(r,vec3(.001,-.15,-.93),vec2(.85,.024),.017,.014);
    float rim=card(r,vec3(.21,-.47,-.84),vec2(.068,.27),.56,.016);
    vec3 env=vec3(.049,.073,.092);
    env+=vec3(.81,.85,.96)*direct*.50+vec3(.39,.64,.78)*edge*.64;
    env+=vec3(.84,.93,.95)*(lamp*1.25+strip*3.1+back*.81+rim*1.11);
    return env*(.65+.35*key);
}
vec3 heroLight(View q,vec3 n){
    vec3 ray=reflect(q.v,n);
    vec3 r=vec3(project(ray),-dot(q.v,ray));
    r.xz=rotate(light+.043*sin(time*.47))*r.xz;
    float key=pow(sat(dot(normalize(vec3(-.72,-.44,.38)),r)),2.44);
    float side=pow(sat(dot(normalize(vec3(.82,.07,.45)),r)),3.);
    float base=pow(sat(dot(normalize(vec3(-.16,.83,-.35)),r)),2.);
    float slit=card(r,vec3(-.86,-.4,-.54),vec2(.031,.72),.31,.0078);
    float slit2=card(r,vec3(-.92,-.34,-.67),vec2(.011,.53),.29,.004);
    float panel=card(r,vec3(-.635,-.45,.58),vec2(.319,.17),-.375,.015);
    float rail=card(r,vec3(.89,.01,-.72),vec2(.038,.7),-.34,.026);
    float rail2=card(r,vec3(.82,.14,-.99),vec2(.009,.69),-.36,.004);
    float bank=card(r,vec3(.3,-.67,-.44),vec2(.31,.44),-.74,.28);
    vec3 env=vec3(.071,.109,.137);
    env+=vec3(.91,.97,.99)*key*2.97+vec3(.81,.94,1.)*side*1.39;
    float bounce=pow(sat(dot(normalize(vec3(.028,-.48,.78)),r)),3.);
    env+=vec3(.77,.93,.97)*bounce*.34;
    env+=vec3(.73,.88,.97)*base+.76*vec3(.78,.89,.97)*bank;
    env+=vec3(.94,.99,1.)*(slit*10.+slit2*3.1+panel*5.4);
    env+=vec3(.78,.91,.98)*(rail*4.44+rail2*7.71);
    return env;
}
vec3 terrain(View q,vec3 w,vec3 n,float tongue){
    // Use material coordinates across the curved back half of the film.
    vec2 chart=vec2(w.x,w.z)*(1.12/(.84+.28*abs(n.y)));
    vec2 u=rotate(.79+shift*.001)*chart*1.12+vec2(.27,.071*time);
    u+=vec2(.1*pose,-.064*n.y);
    vec2 p=body(u,time*.64);
    float calibrated=stepSoft(.01,.37,length(n.xz));
    float d=control.x+(depthNm(u,p)-507.)*extra.y*calibrated;
    d=clamp(d,1.3,1360.);
    float cosAir=abs(dot(n,q.v));
    float thin=stepSoft(1.,84.,d);
    vec3 R=lut(d,cosAir);
    // Extremely sheared, subpixel contours average optically. The density
    // remains advected. This local footprint limits abrupt color reversal.
    if(style==0&&polish>0.){
        float spread=clamp(fwidth(d)*.313,0.,176.);
        vec3 neighbors=.5*(lut(max(1.,d-spread),cosAir)+lut(min(1394.,d+spread),cosAir));
        R=mix(R,neighbors,.61*finesse);
    }
    vec2 roughness=flowA(p*2.7)*.006+flowB(u*.92)*.004;
    if(style==0&&polish>0.){
        vec2 gentle=flowA(u*1.41+vec2(.031*time,.017*time))*.0052;
        gentle+=flowB(u*.93+vec2(.018*time,.013*time))*.00117;
        gentle+=flowA(p*.97)*.00077*extra.y;
        roughness=mix(roughness,gentle,finesse);
    }
    n=normalize(n+vec3(roughness.x,0.,roughness.y));
    vec3 lamp=silk(reflect(q.v,n),thin);
    if(style>0)lamp=mix(lamp,heroLight(q,n),.87);
    float gray=pow(1.-cosAir,5.);
    float grad=1.-.85*gray;
    vec3 color=lamp*(R*1.26+(style>0?.019:.0044)*thin)*grad;
    // Keep the crest bright where the top interface catches the silk.
    if(style==0&&polish>0.){
        // Narrow daylight reflection from the flags on the back of the stage.
        float a=bell((tongue-.067)/.052)*bell((q.o.x-.103)/.44);
        vec3 silver=vec3(.77,.951,1.)*luma(color);
        color=mix(color,silver,.087*finesse+.081*airy);
        color*=1.-.154*finesse-.092*airy;
        color+=a*thin*vec3(.029,.042,.046)*(.6+.4*finesse);
    }
    color+=vec3(.078,.14,.15)*gray*thin;
    float highlight=bell((tongue-.014)/.016);
    color+=vec3(.034,.071,.085)*highlight*thin;
    color+=vec3(.19,.34,.41)*bell((tongue-.005)/.0025)*thin;
    float feather=spots(p,55.,.09,q.pix);
    float closed=stepSoft(.91,1.04,extra.w);
    vec3 darkKey=vec3(.045,.12,.17)*(.41+.59*thin);
    color+=darkKey*bell((cosAir-.095)/.022);
    return color*(1.-.24*feather)*extra.x;
}
vec3 edgeWater(View q,float a,float b,float outerR,float innerR){
    // Front cut has a gently moving meniscus. Its body transmits the dark
    // studio except where bundles of light are refracted by surface ripples.
    float x=q.o.x,pr=q.pix;
    float upper=a,lower=b;
    float u=sat(upper/max(q.h,.00001));
    float phase=time*.23;
    float kink=rough(vec2(x,.51*u),phase*1.63);
    vec2 fil=vec2(1.63*x+.04*time,.36*u+.024*time);
    vec2 bend=flowA(fil)*.127+flowB(fil*1.21)*.015;
    vec2 warped=flowB(fil+bend);
    float cat=bell((warped.x*.82+warped.y*.4+.23*sin(5.*x*PI+.5*time))/.127);
    float cat2=bell((warped.x*.82+warped.y*.4+.23*sin(5.*x*PI+.5*time))/.035);
    float bank=pow(sat(cos(8.*x+phase)),2.);
    float glow=pow(sat(cos(15.7*x-2.2*phase)),8.);
    float refl=pow(sat(cos(21.*x+1.4*phase)),14.);
    float wall=(.19+.44*sq(sin(5.*x+1.78))+.46*bank);
    vec3 tint1=vec3(.037,.132,.157)*(.37+.64*bank);
    vec3 tint2=vec3(.0056,.011,.014)*(.61+glow*.52);
    vec3 tint=mix(tint1,tint2,stepSoft(-.11,.69,u+kink*.07));
    vec3 refractive=vec3(.015,.095,.105)*(cat*.68+cat2*.86)*(.39+.61*refl);
    refractive+=vec3(.014,.031,.042)*(.5+.5*warped.y);
    float lowerH=bell((lower+.001)/.0048);
    float upperH=bell((upper-.001)/.0059);
    vec3 shine=vec3(.39,.72,.83)*(lowerH*(.065+.21*glow)+upperH*.27)*wall;
    tint+=refractive*(.11+.69*(1.-u))+.18*refractive*bank+shine;
    float ff=noise(vec2(120.*x,28.*u),1.);
    tint*=1.+.09*ff;
    return tint;
}
vec3 boundary(View q,float dist,float intensity,float t){
    float x=q.o.x;
    float sil=cos(x*29.4+.68*t+.053*sin(25.*x));
    float sp=pow(sat(sil),12.);
    float low=pow(sat(cos(x*11.4-1.6*.57*t)),4.);
    float gradient=.13+.87*sq(sin(x*13.4-.31*t));
    float thin=bell(dist/max(q.pix*.88,.00031));
    float broad=bell(dist/max(q.pix*2.5,.00112));
    return intensity*(vec3(.62,.84,.93)*(thin*(.41+gradient*.86)+broad*.19)*(1.+sp*2.1)+vec3(.11,.29,.34)*low*bell(dist/.0044)*.35);
}
vec3 shell(View q){
    float x=q.o.x,pr=q.pix;
    float perturb=.00117*extra.y*rough(vec2(x,.5),time*.93);
    float dr=.00094*extra.y*rough(vec2(x+.52,.16),time*.89);
    float outer=1.+perturb;
    float inner=outer-q.h+dr*stepSoft(0.,.04,q.h);
    float r=length(q.o-C);
    float dist=outer-r,below=inner-r;
    float visible=.91+.09*stepSoft(.04,.44,abs(x));
    float slope=max(.091,length((q.o-C).xy)*(.5+.5*cos(pose)));
    float aa=pr*slope;
    float inA=stepSoft(-.84*aa,.84*aa,dist);
    float inB=stepSoft(-.84*aa,.84*aa,below);
    vec3 color=vec3(0.);
    // The projected silhouette is a circle one radius above its origin.
    vec2 w0=q.scr-project(C);
    float crest=outer-length(w0);
    float edge=stepSoft(-.64*pr,.64*pr,crest);
    float periphery=stepSoft(.003,.084,crest);
    if(edge>0.&&inA<1.){
        vec2 rootsU=roots(q.o,q.v,outer);
        vec3 surf=q.o+q.v*max(0.,rootsU.x);
        vec3 n=normalize(surf-C);
        if(dot(q.o-C,q.v)<0.){
            float slip=extra.w-surf.z;
            float visibleLip=stepSoft(1.02,.91,extra.w);
            color=terrain(q,surf,n,mix(.16,slip,visibleLip))*edge*(1.-inA);
        }
    }
    float thin=stepSoft(1.,135.,control.x);
    if(inA>0.&&inB<1.){
        color+=edgeWater(q,dist,below,outer,inner)*(inA-inB)*visible;
    }
    if(style==1&&inB>0.){
        // The far side is still present through the open half-sphere.
        // Falloff of its reflected light leaves the cut readable.
        float t=roots(q.o,q.v,inner).y;
        vec3 end=q.o+q.v*t;
        vec3 n=normalize(C-end);
        vec2 uv=vec2(-n.x,n.z)*1.17+vec2(.61,.092*time);
        vec2 war=body(uv,.67*time);
        float nm=clamp(control.x+extra.y*(depthNm(uv,war)-481.),4.,1290.);
        float ci=abs(dot(n,q.v));
        vec3 R=lut(nm,ci);
        vec3 lamp=heroLight(q,n);
        float rim=bell((below-.029)/.090);
        float surf=.16+.64*rim;
        vec3 back=(R+.009)*lamp*vec3(.71,.95,1.)*.37*surf;
        back+=vec3(.007,.017,.024)*(.29+.71*rim);
        color+=back*inB*extra.x*(.12+.88*stepSoft(.0,.91,extra.w));
    }
    // Live, sharp interfaces bracket the clear portion. A diffuse echo
    // falls into the interior rather than closing the shape like a puck.
    float cutActive=1.-stepSoft(.993,1.017,extra.w);
    float bevel=style==1?.7:1.;
    color+=boundary(q,dist,.47+.63*thin,time)*(.57+.43*sat(extra.x))*cutActive*bevel;
    color+=boundary(q,below,.42+.14*thin,time+.79)*stepSoft(0.,.003,q.h)*cutActive*bevel;
    color+=vec3(.012,.029,.035)*bell((below-.009)/.013)*inB*cutActive;
    float intact=stepSoft(-3.*pr,3.*pr,dot(C-q.o,q.v));
    color+=vec3(.071,.159,.18)*bell(crest/max(pr,.00093))*(.5+.64*thin)*intact;
    return color;
}
struct Lobe { float strength;float halo;float large;float x; };
Lobe shaft(View q,vec3 origin,vec3 dir,float rayLen,float age,float idx,float signT,float W,float softness){
    vec2 a=project(origin),dirp=project(dir);
    float lift=length(dirp);
    vec2 b=dirp/lift;
    vec2 uv=q.scr-a;
    float x=dot(b,uv)/lift;
    float d=dot(vec2(-b.y,b.x),uv);
    float width=W*(1.+.068*abs(x));
    float dt=width+.00065+q.pix;
    float dtH=width*3.+q.pix;
    float dtL=width*9.+q.pix;
    float endMask=stepSoft(-dt,dt,x)*stepSoft(rayLen+dt,rayLen-dt,x);
    float end2=stepSoft(-dtH,dtH,x)*stepSoft(rayLen+dtH,rayLen-dtH,x);
    float end3=stepSoft(-dtL,dtL,x)*stepSoft(rayLen+dtL,rayLen-dtL,x);
    float t=age-signT*idx*x;
    float tight=.47*finesse+.11*airy;
    float lead=stepSoft(-.028*(1.-tight),.018*(1.-tight),t);
    float front=lead*endMask;
    float pulse=bell((t-.003)/.011);
    float broad=stepSoft(-.061*(1.-tight),.026,t);
    float diff=stepSoft(-.13*(1.-tight),.052,t);
    float accent=bell((t-.012)/(.031*(1.-.38*tight)));
    float m=d/width;
    // A soft bundle focused through a slit. Filaments stay parallel to
    // each path and align in phase as the two optical paths coincide.
    float striation=noise(vec2(m*22.+22.,x*.53+1.23*time),.37);
    float detail=noise(vec2(m*58.+2.,x*1.93+.47*time),.46);
    float lace=.58+.42*sq(sin(m*3.67-.19*time));
    float fretting=.78+.22*sin(m*17.+.9*striation+.056*time);
    float core=bell(m*2.1)*.92+bell(m*.97)*.47+bell(m*6.28)*.52;
    float apron=bell(m*.39)*.07+bell(m*.78)*.11;
    float band=mix(1.,(.97+striation*.94+detail*.38)*lace*fretting,softness);
    core*=1.-.047*finesse;
    // Slit-lit filaments. Focus near each return without widening the path.
    if(polish>0.){
        float edge=bell((m-.87)/.088)+.61*bell((m+.69)/.127);
        float lane=.29*edge+.37*bell(m/.16);
        core+=lane*finesse;
        float modulation=.82+.17*sin(m*7.42+x*2.06-.305*time);
        band=mix(band,.43+.57*modulation,finesse*.63);
    }
    float roll=.61+.73*accent+1.74*pulse;
    float echo=(.54+.73*accent)*(1.-.19*finesse-.23*airy);
    float peak=bell(m*3.2)*pulse;
    float onaxis=bell(m*.78)*accent;
    return Lobe(core*front*roll*band+endMask*(peak+onaxis),apron*broad*end2*echo,diff*end3*bell(m*.137)*.019,x);
}
float glimmer(View q,vec3 pt,float width){
    vec2 v=q.scr-project(pt);
    float y=length(v);
    float h=bell(v.y/(.24*width))*bell(v.x/(3.91*width));
    return .64*bell(y/(.53*width))+.29*bell(y/(1.61*width))+.094*bell(y/(3.7*width))+.07*h;
}
float footprint(View q,vec3 spot,vec3 n,float r){
    vec2 toward=normalize(project(vec3(n.y,-n.x,0.)));
    vec2 v=q.scr-project(spot);
    float u=dot(toward,v);
    float w=dot(vec2(-toward.y,toward.x),v)+.42*u*u;
    float inside=bell(u/(r*3.1))*bell(w/(.16*r+q.pix));
    float lobe=bell(u/(5.2*r))*bell(w/(.51*r+q.pix));
    return .69*inside+.18*lobe;
}
vec3 illuminate(View q){
    if(control.w<=0.)return vec3(0.);
    float angle=(extra.z>.1?extra.z:.822);
    float ci=cos(angle),si=sin(angle);
    float phi=control.z;
    vec3 a=vec3(0.);
    vec3 incoming=vec3(si,ci,0.);
    vec3 n1=vec3(0.,-1.,0.);
    vec3 reflected1=reflect(incoming,n1);
    vec3 wet=refract(incoming,n1,1./nWater);
    float L=roots(a,wet,1.-q.h).x;
    vec3 b=a+wet*L;
    vec3 n2=normalize(b-C);
    vec3 wet2=reflect(wet,n2);
    float L2=roots(b,wet2,1.).y;
    vec3 c=b+wet2*L2;
    vec3 n3=normalize(c-C);
    vec3 reflected2=refract(wet2,-n3,nWater);
    vec3 through=refract(wet,n2,nWater);
    float width=.0084*pow(2220./radius,.43)*(1.-.191*finesse-.089*airy);
    Lobe incident=shaft(q,a,-incoming,1.82,phi,1.,-1.,width,1.);
    Lobe first=shaft(q,a,reflected1,1.82,phi,1.,1.,width,1.);
    Lobe second=shaft(q,c,reflected2,1.82,phi-(L+L2)*nWater,1.,1.,width,1.);
    Lobe inner1=shaft(q,a,wet,L,phi,nWater,1.,width*.79,.39);
    Lobe inner2=shaft(q,b,wet2,L2,phi-L*nWater,nWater,1.,width*.79,.39);
    Lobe forward=shaft(q,b,through,1.82,phi-L*nWater,1.,1.,width*.94,1.);
    vec3 R=lut(control.x,ci);
    vec3 incidentC=vec3(1.,.959,.913);
    vec3 innerC=vec3(.54,.91,1.);
    vec3 glintC=vec3(.72,.93,1.);
    float raw=first.strength+second.strength;
    float dot12=2.*sqrt(max(0.,first.strength*second.strength));
    float soft1=first.halo+first.large,soft2=second.halo+second.large;
    float softDot=2.*sqrt(max(0.,soft1*soft2));
    vec3 together=vec3(.74,.91,1.)*(raw-dot12+soft1+soft2-softDot)+min(vec3(1.43),R*8.3)*(dot12+softDot);
    // Specular extinction is evaluated in the overlap of the two bundles.
    // The material uses the spectral cavity response. Small spurious
    // residuals left by exaggerated separation are restrained near zero.
    // In the near-dark thin-film limit both reflected lobes coincide.
    // Tiny illustrative offsets in the exaggerated geometry must not
    // produce spurious energy in the tails of the nearly cancelled rays.
    if(polish>0.){
        vec3 pathTint=mix(vec3(.638,.897,1.),vec3(.995,.951,.86),
                           sat((first.strength+soft1)/(raw+soft1+soft2+1.e-7)));
        vec3 rays=pathTint*(raw-dot12+soft1+soft2-softDot);
        vec3 overlapping=min(vec3(1.43),R*8.3)*(dot12+softDot);
        together=mix(together,.89*(rays+overlapping),finesse);
    }
    together*=stepSoft(2.,39.,control.x);
    vec3 col=incidentC*(incident.strength*1.36+incident.halo*.92+incident.large*.87);
    col+=.88*together;
    col+=innerC*(inner1.strength*.92+inner2.strength*.47+inner1.halo+inner2.halo);
    col+=(vec3(1.)-.8*R)*vec3(.71,.91,1.)*(forward.strength*.82+forward.halo+forward.large*.7);
    float m1=glimmer(q,a,.008)*stepSoft(-.027,.007,phi);
    float m2=glimmer(q,b,.007)*stepSoft(-.027,.007,phi-L*nWater);
    float m3=glimmer(q,c,.007)*stepSoft(-.027,.007,phi-(L+L2)*nWater);
    float k1=bell(phi/.023),k2=bell((phi-L*nWater)/.023),k3=bell((phi-(L+L2)*nWater)/.023);
    col+=glintC*((1.+2.8*k1)*m1+(.84+1.94*k2)*m2+(.71+1.81*k3)*m3)*(.24+.76*stepSoft(1.,97.,control.x));
    if(polish>0.){
        float a1=footprint(q,a,n1,.013)*(.12+1.14*k1)*stepSoft(-.014,.004,phi);
        float b1=footprint(q,b,n2,.010)*(.09+1.39*k2)*stepSoft(-.014,.004,phi-L*nWater);
        float c1=footprint(q,c,n3,.011)*(.06+1.24*k3)*stepSoft(-.014,.004,phi-(L+L2)*nWater);
        float sustain=stepSoft(.65,128.,control.x);
        vec3 textureLight=vec3(.89,.94,1.)*a1+vec3(.47,.871,1.)*(b1+c1);
        col+=textureLight*(.59*finesse+.84*airy)*sustain;
    }
    return col*control.w;
}
vec4 frontCap(vec2 xy){
    // Material retained on the observer's side of the cutting plane. The
    // near root has negative parameter exactly when the ray pierced that
    // cap on its way to the cut. In the lower silhouette, both roots may
    // lie before the plane, so testing a projected disc would be incorrect.
    View q=setup(xy);
    float cut=extra.w;
    float pixelSize=q.pix;
    vec2 scr=q.scr-project(C);
    float x=q.o.x;
    float outer=1.+.00117*extra.y*rough(vec2(x,.5),time*.93);
    float crest=outer-length(scr);
    if(crest< -pixelSize||cut>=1.002)return vec4(0.);
    vec2 pair=roots(q.o,q.v,outer);
    float facing=dot(C-q.o,q.v);
    float cutDist=outer-length(q.o-C);
    float aa=pixelSize*max(.17,length((q.o-C).xy))*(.5+.5*cos(pose));
    float edge=stepSoft(-aa,aa,cutDist);
    float whole=stepSoft(aa,-aa,facing);
    float coverage=max(edge,whole)*stepSoft(-.7*pixelSize,.7*pixelSize,crest);
    if(coverage<=0.)return vec4(0.);
    vec3 surf=q.o+q.v*pair.x;
    vec3 n=normalize(surf-C);
    vec3 color=terrain(q,surf,n,max(.0,surf.z-cut));
    float key=stepSoft(.0,.086,1.-cut);
    color+=boundary(q,cutDist,.71,time+.13)*key*(1.-whole);
    color+=vec3(.072,.148,.17)*bell(crest/max(pixelSize,.0011));
    vec3 diff=transfer(color);
    vec3 back=abyss(xy);
    vec3 rgb=back+(1.-back)*diff;
    return vec4(rgb,coverage);
}
vec3 shot(vec2 xy){
    View q=setup(xy);
    vec3 bg=abyss(xy);
    vec3 lightRays=illuminate(q);
    vec3 water=shell(q);
    vec3 color=transfer(water+lightRays);
    return bg+(1.-bg)*color;
}
void main(){
    vec2 xy=world;
    if(style==3){
        vec4 c=frontCap(xy);
        fragColor=vec4(dither(c.rgb,gl_FragCoord.xy),c.a);
        return;
    }
    vec3 result=vec3(0.);
    View mainLens=setup(xy);
    float outside=length(mainLens.o-C);
    float chord=length(mainLens.scr-project(C));
    if(style==0&&quality>=2&&polish>0.&&outside>.984&&chord<1.008){
        // Four rotated footprint samples on the upper colored return.
        // The beam and falloff have a larger native spatial bandwidth.
        vec2 dx=vec2(.125,.375)*pixel;
        vec2 dy=vec2(.375,-.125)*pixel;
        vec3 sumOfRays=illuminate(mainLens);
        vec3 c0=shell(setup(xy-dx));
        vec3 c1=shell(setup(xy+dx));
        vec3 c2=shell(setup(xy+dy));
        vec3 c3=shell(setup(xy-dy));
        vec3 c=transfer((c0+c1+c2+c3)*.25+sumOfRays);
        c=abyss(xy)+(1.-abyss(xy))*c;
        fragColor=vec4(dither(c,gl_FragCoord.xy),1.);
        return;
    }
    int n=(quality>=2)?2:1;
    for(int j=0;j<n;j++){
        vec2 aaShift=(n==2)?(float(j)-.5)*vec2(.52,.46)*pixel:vec2(0.);
        result+=shot(xy+aaShift);
    }
    fragColor=vec4(dither(result/float(n),gl_FragCoord.xy),1.);
}
