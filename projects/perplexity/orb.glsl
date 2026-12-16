// An illuminated, draining sphere of soap on a black cyc.
// The upper patchRadius is thinning liquid. A hole opens only once pop > 0.
// The front and rear walls part independently as the hole runs over a sphere.
uniform sampler2D negative,signature;
struct Illum {vec3 irradiance; float highlight;};
Illum environment(vec3 n,float tt,float pos,float back){
    vec3 r=reflect(vec3(0.,0.,-1.),n);
    r.xz=rotate(pos+.06*sin(tt*.24))*r.xz;
    float key=pow(sat(dot(r,normalize(vec3(-.69,-.32,.42)))),1.5);
    float side=pow(sat(dot(r,normalize(vec3(.84,.24,.14)))),2.);
    float lift=pow(sat(dot(r,normalize(vec3(-.15,.84,-.35)))),2.);
    float fill=pow(sat(dot(r,normalize(vec3(.48,-.81,.1)))),5.);
    // Flags isolate the outline from the moving material.
    float flag=card(r,vec3(.69,-.13,-1.),vec2(.42,.81),-.46,.18);
    float bank=card(r,vec3(.31,-.67,-.44),vec2(.31,.44),-.74,.28);
    float strip=card(r,vec3(-.94,-.4,-.54),vec2(.026,.74),.30,.009);
    float strip2=card(r,vec3(-.92,-.34,-.67),vec2(.008,.53),.29,.004);
    float panel=card(r,vec3(-.635,-.45,.58),vec2(.319,.17),-.375,.015);
    float grid=card(r,vec3(-.635,-.45,.58),vec2(.008,.205),-.375,.004);
    float white=card(r,vec3(.89,.01,-.72),vec2(.072,.7),-.34,.041);
    float white2=card(r,vec3(.82,.14,-.99),vec2(.009,.69),-.36,.006);
    float sliver=card(r,vec3(.88,.7,-.58),vec2(.18,.022),-.45,.009);
    vec3 a=vec3(.061,.098,.145)+vec3(.83,.97,1.)*key*2.15+vec3(.7,.91,1.02)*side;
    a+=lift*vec3(.78,.89,1.)+fill*vec3(.62,.67,.73);
    a*=1.-.84*flag;
    a+=vec3(.75,.99,1.)*bank;
    float highlight=min(1.-grid,panel)*5.15+strip*12.+strip2*2.62+sliver*1.6;
    float highlight2=white*3.1+white2*7.7;
    a+=vec3(.97,.98,1.)*highlight+vec3(.79,.94,1.)*highlight2;
    return Illum(a,highlight+highlight2);
}
// Surface shared by the live bubble and the attached photograph.
// A Newton-black region is optically intact. Its feeble reflectance follows
// from the film calculation, not alpha erased by an opaque black matte.
float filmThickness(vec3 n,vec2 u,vec2 p,float px,float c){
    float d=depthNm(u,p)+shift;
    float grade=control.y;
    d+=grade*(14.+15.*u.y+12.*(p.x-u.x));
    float black=0.;
    if(dark>0.){
        vec2 v=vec2(n.x-aim.x,n.y-aim.y);
        vec2 wet=flowA(u*.82+vec2(.02*time,.015*time));
        vec2 hair=flowB(.81*p+vec2(.08,-.13));
        // A cap spreading along the local shear, plus an eccentric black
        // domain carried upwards by the same incompressible film.
        vec2 z=v+grade*(wet*.036+hair*.008+vec2(.031*sin(v.y*14.1+.63*time),.014*sin(v.x*12.7-.41*time)));
        float bl=clamp(dark,0.,1.4);
        float band=n.y-aim.y+.031*flowA(u*.87+.064*time).x+.036*flowB(u*.51).x;
        float radial=length(z*vec2(.83,.93));
        float fold=.011*sin(2.4*time+7.*v.y)*(2.*hair.x+.4);
        float patchRadius=radial-(.014+.264*bl+grade*fold);
        float front=min(band+.48-.31*bl+grade*.028*wet.x,patchRadius);
        float m=flowB(p*.9).x*.68+flowB(p*1.6).y*.32;
        front+=.012*m+.019*flowA(u*1.36).y;
        // A rolling silver meniscus marks the boundary.
        d=mix(d,(.46*d+90.*length(v)+26.)*(.92+.1*m),bl*.58*(1.-smoothstep(.04,.31,front)));
        float reveal=stepSoft(-.016,.163+.031*grade,front);
        black=smoothstep(.0,.13,bl)*(1.-reveal);
        float seeds=spots(u+.025*flowA(u),25.,.19,px);
        d+=seeds*4.;
        d=mix(d,3.8+1.4*sat(.5+m*.3),black);
    }
    float micro=spots(u+.016*p,17.,.22,px)+.53*spots(u+.07*p,36.,.15,px);
    d*=1.-.41*micro;
    d=mix(d,control.x,uniformity);
    return clamp(d,1.5,1380.);
}
// Filaments catch the studio's narrow kicker only as the cylindrical meniscus
// turns toward it. Its tube radius grows from the area of film it absorbs.
struct Hole{float alive; vec3 rim; float border;};
vec3 rolledLight(vec3 tangent,float dist,float tube,float px,float phi,float h){
    vec3 cam=vec3(0.,0.,1.);
    vec3 right=normalize(cross(tangent,cam)+vec3(1.e-7,0.,0.));
    vec3 look=normalize(cross(right,tangent));
    float l=clamp(dist/max(.0001,tube),-.999,.999);
    vec3 n=l*right+sqrt(1.-l*l)*look;
    vec3 r=reflect(-cam,n);
    float ci=max(.0,n.z);
    float fres=.02039+.97961*pow(1.-ci,5.);
    // The basic ray through the water cylinder. Removing the axial
    // component gives the exit chord in the circular cross-section.
    vec3 inner=refract(-cam,n,.74963);
    vec3 cut=inner-dot(inner,tangent)*tangent;
    vec3 farSide=normalize(n-2.*dot(cut,n)/max(.0001,dot(cut,cut))*cut);
    vec3 reflected=refract(inner,-farSide,1.334);
    float silk=pow(sat(dot(normalize(vec3(-.69,-.32,.42)),r)),3.);
    float bounce=pow(sat(dot(normalize(vec3(.84,.24,.14)),r)),5.);
    float rim=pow(sat(dot(normalize(vec3(-.47,-.53,-.42)),reflected)),17.);
    float edge=pow(sat(dot(normalize(vec3(.89,.43,-.29)),reflected)),8.);
    float kicker=card(r,vec3(-.94,-.4,-.54),vec2(.068,.84),.30,.078);
    float window=card(r,vec3(-.635,-.45,.58),vec2(.415,.26),-.375,.071);
    float strip=card(r,vec3(.89,.01,-.72),vec2(.122,.7),-.34,.091);
    vec3 key=vec3(.95,.97,1.)*(2.33*silk+6.6*window+11.41*kicker);
    key+=vec3(.71,.91,1.)*(1.56*bounce+4.71*strip+.34);
    vec3 film=vec3(.038,.061,.084)+.48*key*(.26+fres);
    film+=(.44*edge+rim)*vec3(.8,.96,1.)*(1.-fres);
    // At subpixel width, integrate a small amount of room light.
    float tiny=stepSoft(1.47,.38,tube/px);
    film=mix(film,vec3(.244,.325,.392)+key*.062,tiny*.71);
    float filament=sq(sin(phi*4.+h*2.+.94));
    float spark=pow(max(0.,sin(phi*59.-h)),8.);
    return film*(.6+.54*filament+.63*spark);
}
Hole advancing(vec3 n,vec3 start,float px,float progress,float f){
    if(progress<=0.)return Hole(1.,vec3(0.),0.);
    if(progress>=1.)return Hole(0.,vec3(0.),0.);
    float theta=progress*PI;
    float arc=acos(clamp(dot(n,start),-.999999,.999999));
    float haze=px/(abs(n.z)+.27);
    vec3 ax=normalize(cross(start,vec3(0.,1.,0.)));
    vec3 ay=cross(ax,start);
    float phi=atan(dot(n,ay),dot(n,ax));
    float jitter=(sin(phi*21.+theta*2.4)+.47*sin(phi*47.-theta*9.)+.31*cos(phi*83.+theta*3.8));
    float envelope=sin(theta)*smoothstep(.0,1.04,theta);
    float medium=sin(phi*5.-3.4*theta)+.36*cos(phi*9.+theta*3.4);
    float dist=arc-theta+.012*envelope*jitter+.021*sin(theta)*medium;
    float width=clamp(.00413*sqrt(tan(theta*.5)),.00045,.016);
    width*=.97+.16*jitter+.077*sin(phi*9.+theta*6.);
    float alive=stepSoft(-haze,haze,dist);
    float wave=bell((dist-.026)*44.)*.73+bell((dist-.056)*70.)*.36;
    wave*=stepSoft(.01,.13,progress)*stepSoft(1.,.876,progress);
    if(abs(dist)>max(.025,width*4.)+haze)return Hole(alive,vec3(0.),wave);
    // Arc-length to screen-normal distance for the projected tube.
    vec3 tangent=normalize(cross(start,n)+vec3(1.e-6,0.,0.));
    float projected=dist*clamp(abs(n.z)/max(.03,length(tangent.xy)),.25,1.);
    float edge=stepSoft(width+.76*px,width-.76*px,abs(projected));
    edge*=sat(width*1.72/px);
    if(edge<=.001)return Hole(alive,vec3(0.),wave);
    vec3 col=rolledLight(tangent,(f*2.-1.)*projected,width,px,phi,theta)*edge;
    return Hole(alive,col,wave);
}
vec4 render(vec2 xy,vec2 ctr,float r,float tt,float nextPop){
    vec2 aspect=vec2(1.+squeeze,1.-squeeze*1.8);
    vec2 p=(xy-ctr)/(r*aspect);
    float d=length(p);
    vec3 bg=abyss(xy);
    vec3 backPlate=bg;
    if(style==4){
        bg=mix(bg,coal,extra.x);
        float mark=textureLod(signature,world/viewport,0.).x;
        backPlate=mix(bg,ivory,mark);
    }
    float px=pixel/r;
    float alpha=sat((1.-d)*r/pixel+.5);
    if(alpha<=0.)return vec4(backPlate,backdrop>0.?1.:0.);
    float c=sqrt(max(.000025,1.-dot(p,p)));
    vec3 n=normalize(vec3(p/aspect,c));
    vec3 n2=vec3(n.xy,-n.z);
    vec3 start=normalize(vec3(aim,sqrt(max(.001,1.-dot(aim,aim)))));
    Hole h1=advancing(n,start,px,nextPop,1.);
    Hole h2=advancing(n2,start,px,nextPop,0.);
    if(h1.alive+h2.alive<=0.&&luma(h2.rim+h1.rim)<.00001)return vec4(backPlate,backdrop>0.?1.:0.);
    // The local chart is stereographic at grazing angles. The Eulerian part
    // of the density is vertical in world space while eddies move materially.
    vec3 mat=n;
    mat.xz=rotate(pose)*mat.xz;
    vec2 u=mat.xy*1.12/(.84+.28*mat.z);
    vec2 q=body(u,tt);
    float depth=filmThickness(n,u,q,px,c)+h1.border*38.;
    float backD=clamp(398.+n.y*241.+.35*(depth-510.)+51.*flowA(u*.74+tt*.016).x,3.,1350.);
    if(nextPop>0.&&h1.alive<.999){
        // The far wall is newly visible. Its normals and environment reverse.
        vec2 uv=rotate(-.13)*vec2(-u.x,u.y)+vec2(.26,.108);
        vec2 z=body(uv,tt*.73+1.6*nextPop);
        float rearNm=depthNm(uv,z)-26.+47.*h2.border+26.*n2.y;
        float glaze=sat(extra.y);
        float nearBlack=sat(extra.y-1.);
        float local=124.+(rearNm-448.)*.288;
        local+=10.*sin(4.6*z.x+1.3*z.y+.19*tt);
        float cool=92.+(rearNm-448.)*.195+7.*z.y;
        cool+=32.*sin(5.*z.y+4.*z.x);
        cool+=52.*h2.border;
        backD=clamp(mix(rearNm,mix(local,cool,nearBlack),glaze),4.,1300.);
    }
    vec3 front=lut(depth,c);
    vec3 back=lut(backD,c);
    Illum lamp=environment(n,tt,light,0.);
    float thin=sat(depth/70.);
    // The small white term models a finite spectral width of the softboxes.
    // Thin regions receive virtually none of it.
    float grade=control.y;
    vec3 neutralColor=vec3(.75,.91,1.);
    vec3 whiteScatter=mix(vec3(.013),vec3(.018,.026,.032),grade);
    vec3 result=(front+whiteScatter*thin*thin)*lamp.irradiance;
    vec3 thinFilmLamp=reflect(vec3(0.,0.,-1.),n);
    thinFilmLamp.xz=rotate(light+.06*sin(tt*.24))*thinFilmLamp.xz;
    float kick=pow(sat(dot(normalize(vec3(.052,.95,-.57)),thinFilmLamp)),11.);
    float crown=pow(sat(dot(normalize(vec3(.052,-.52,-.72)),thinFilmLamp)),14.);
    float shearShade=pow(sat(dot(normalize(vec3(.032,.59,.79)),thinFilmLamp)),6.);
    result+=grade*(kick*(front*.34+neutralColor*.014)+crown*(front*.153+neutralColor*.002))*thin;
    result*=1.-.56*grade*shearShade;
    float reflectEdge=pow(sat(dot(normalize(vec3(-.72,-.44,.44)),thinFilmLamp)),14.);
    result+=grade*reflectEdge*(vec3(.94,.97,.99)*front*.82+neutralColor*.018)*thin;
    result+=.009*lamp.highlight*thin*thin;
    float grazing=1.-c;
    result*=vec3(1.,.992,1.04);
    result*=1.-.38*bell((grazing-.749)*13.2);
    result+=mix(vec3(.091,.141,.182),vec3(.34,.48,.56),grade)*bell((grazing-.935)*37.)*(.46+.54*thin);
    result*=1.-.89*pow(grazing,4.);
    float rearLight=.044+.119*sq(grazing);
    vec3 rear=back*rearLight;
    rear*=1.-.51*grade*shearShade;
    rear*=vec3(.63,.91,1.12);
    if(nextPop>0.&&h1.alive<.999&&h2.alive>0.){
        // The flipped far wall is a concave mirror. The kicker on the
        // right of the sphere sweeps across the left side of this image.
        vec3 reflection=reflect(vec3(0.,0.,-1.),n2);
        reflection.xz=rotate(light-.10+.07*nextPop)*reflection.xz;
        float narrow=card(reflection,vec3(.84,-.13,-.57),vec2(.032,.72),.36,.018);
        float slit=card(reflection,vec3(.86,-.14,-.46),vec2(.009,.75),.36,.005);
        float shape=card(reflection,vec3(-.75,-.24,.79),vec2(.7,.202),-.43,.053);
        float grid=card(reflection,vec3(-.75,-.24,.79),vec2(.008,.248),-.43,.009);
        float opposing=card(reflection,vec3(-.31,-.85,.56),vec2(.35,.38),-.52,.16);
        float glow=pow(sat(dot(normalize(vec3(.34,-.67,.66)),reflection)),3.1);
        float shine=pow(sat(dot(normalize(vec3(-.36,.91,.12)),reflection)),2.);
        float key=2.79*narrow+1.7*slit+.94*shape*(1.-grid);
        float room=.178+.84*glow+.45*shine+.71*opposing;
        vec3 wet=(back+vec3(.004,.008,.01))*vec3(.84,.96,1.03)*(key+room);
        wet+=vec3(.027,.031,.034)*key;
        wet*=mix(vec3(1.),vec3(.69,.907,1.116),sat(extra.y));
        wet*=1.-.19*sat(extra.y-1.);
        wet=mix(wet,luma(wet)*vec3(.74,.97,1.128),.29*sat(extra.y));
        // A little light collects at the film edge before the tube.
        wet+=h2.border*(.14*back+vec3(.004,.006,.007));
        rear+=(1.-h1.alive)*wet;
    }
    rear*=1.-.84*pow(grazing,4.);
    result=result*h1.alive+rear*h2.alive*sq(1.-.21*h1.alive)+h1.rim*1.11+h2.rim*.83;
    vec3 k=(vec3(.91,.97,.995)*luma(result));
    vec3 rgb=transfer(mix(result,k,.092*grade)*1.38);
    // Warm white softbox, very dark blue-black capture.
    rgb+=bg*(1.-max(max(rgb.r,rgb.g),rgb.b));
    if(style==2){
        // A registered type matte on the dry side is visible only where
        // reflected light has vanished. Foreground return flows across it.
        vec2 pType=xy-extra.xy;
        float gate=1.-stepSoft(7.5,31.,depth);
        float release=extra.w;
        vec2 warp=flowA(u*1.93+vec2(.02*time,0.))*6.;
        pType+=warp*(1.-gate)*(1.-release);
        vec2 uv=pType/vec2(288.,144.)+.5;
        float glyph=textureLod(negative,uv,0.).x;
        rgb=mix(rgb,ivory,glyph*mix(gate,1.,release)*extra.z);
    }
    float present=sat(h1.alive+h2.alive+2.7*luma(h1.rim+h2.rim));
    if(style==4)return vec4(mix(backPlate,rgb,alpha*present),1.);
    return vec4(mix(bg,rgb,alpha),backdrop>0.?1.:alpha*present);
}
void main(){
    vec2 xy=world;
    vec4 r=vec4(0.);
    // Spatial supersampling where the lens is close to the advancing rim,
    // a temporal exposure in the fastest travel and native samples at rest.
    float ratio=length(xy-center)/radius;
    int samples=(quality>1&&ratio>.956&&ratio<1.015)?4:1;
    if(quality>0&&pop>0.&&pop<1.)samples=max(samples,4);
    if(shutter>0.)samples=max(samples,int(min(10.,ceil(shutter))));
    for(int k=0;k<samples;k++){
        vec2 tap=vec2(0.);
        float f=0.;
        if(samples>1){
            float j=float(k);
            tap=(vec2(fract(.125+j*.25),fract(.625+j*.75))-.5)*pixel;
            f=(j+.5)/float(samples)-.5;
        }
        vec4 v=render(xy+tap,center+thrust.xy*f,radius+thrust.z*f,time,pop+thrust.w*f);
        r+=v;
    }
    r/=float(samples);
    fragColor=vec4(dither(r.rgb,gl_FragCoord.xy),r.a);
}

