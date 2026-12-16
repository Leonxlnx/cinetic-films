#version 330
uniform mat3 rot;
uniform float ribMm;
uniform vec3 datum;
uniform float frame,lamp,nViews,polish;
uniform sampler2DArray negative;
centroid in vec3 vNorm;
centroid in vec3 vPos;
centroid in vec3 vLocal;
centroid in vec3 vView;
centroid in float vBond;
centroid in float vWave;
flat in float vCode;
out vec4 outColor;
#define TAU 6.28318530718
#define PI 3.14159265359
float sat(float v){return clamp(v,0.,1.);}
float gauss(float x){return exp(-x*x);}
float power(float a,float b,float t){
    float x=sat((t-a)/(b-a));
    return x*x/(x*x+(1.-x)*(1.-x));
}
float wave(float x){
    return cos(TAU*x)*(1.-smoothstep(.043,.59,fwidth(x)));
}
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
float smoothNoise(vec2 p){
    vec2 f=fract(p);
    vec2 i=floor(p);
    f=f*f*(3.-2.*f);
    return mix(mix(noise(i),noise(i+vec2(1.,0.)),f.x),mix(noise(i+vec2(0.,1.)),noise(i+1.),f.x),f.y);
}
float lobe(float v,float center,float width,float feather){
    // Integrate the narrow reflection of a softbox across the pixel cone.
    // Keep its energy as the image of the luminous edge becomes subpixel.
    float radius=width+.5*feather;
    float s=.58*fwidth(v)*polish;
    float spread=sqrt(s*s+radius*radius);
    float blur=sqrt(s*s+feather*feather);
    return (radius/spread)*(1.-smoothstep(spread-.5*blur,spread+.5*blur,abs(v-center)));
}
// LAMP
#define PHYSICAL_RIBS
// EMULSION
vec3 ribEnvironment(vec3 r){
    float u=dot(r,vec3(.797,-.319,.514));
    float v=dot(r,vec3(.344,.939,.01));
    float w=dot(r,vec3(-.72,.10,.694));
    float a=lobe(u,-.50+.32*lamp,.113,.046)*smoothstep(-.86,-.18,v);
    float c=lobe(w,-.075-.12*lamp,.038,.057)*smoothstep(-.61,.05,v);
    float k=lobe(v,.69,.198,.127)*smoothstep(-.8,-.4,r.x);
    float m=lobe(v,-.72,.083,.086)*smoothstep(-.91,-.45,r.z);
    float pre=lobe(v,-.14+.15*lamp,.054,.083)*smoothstep(.20,.87,r.x);
    float edge=lobe(u,-.30+.28*lamp,.022,.03)*smoothstep(-.82,.33,v);
    float card=lobe(w,.67,.092,.032)*smoothstep(-1.,-.37,v);
    return vec3(.022,.031,.051)+
           vec3(.37,.45,.58)*(.50+.49*r.y)*(.74+.26*r.z)+
           vec3(.46,.51,.59)*smoothstep(.40,.97,r.z)*.44+
           vec3(1.,.992,.978)*(a*.98+c*.96+k*.87+pre*.67+edge*.72)+
           vec3(.77,.85,1.)*m*.89+vec3(.99,.88,.79)*card*.62;
}
vec3 layers(vec2 p,float i){
    float t=clamp(i,.0,1.)*(nViews-1.);
    float rx=floor(t);
    vec3 a=texture(negative,vec3(p,rx)).rgb;
    vec3 b=texture(negative,vec3(p,min(rx+1.,nViews-1.))).rgb;
    float transition=smoothstep(.35,.65,fract(t));
    return mix(a,b,transition);
}
void main(){
    float t=frame;
    float b=vBond;
    float k=vLocal.z;
    float x=vLocal.x;
    float y=vLocal.y;
    float arc=sqrt(max(.0,1.-4.*x*x));
    float band=max(.012,.47*fwidth(x));
    float cut=gauss((.5-abs(x))/.047);
    vec3 normal=normalize(vNorm);
    vec3 N=normalize(rot*normal);
    vec3 V=normalize(vView);
    vec3 ray=transpose(rot)*V;
    vec3 refl=reflect(-V,N);
    vec3 env=ribEnvironment(refl);
    float fr=pow(1.-sat(dot(V,N)),3.6);
    float h=gauss((x+.338-.083*sin((k+.5)*.311))*25.);
    float fleck=smoothNoise(vPos.xy*vec2(27.1,14.4))-.5;
    float grain=noise(gl_FragCoord.xy)-.5;
    float printPass=power(1101.,1182.,t);
    float release=power(1265.,1350.,t);
    // Initial dye cuts. Each broad source color gives way to twelve fine
    // adjacent vertical bands of the moving original.
    float delta=sin(2.95*k)+.71*sin(.736*k);
    vec3 aqua=mix(vec3(.006,.273,.716),vec3(.023,.769,.938),sat(.63+delta*.22+fleck*.12));
    vec3 copper=mix(vec3(.849,.209,.029),vec3(1.,.573,.109),sat(.51+delta*.29));
    vec3 stripe=mix(aqua,copper,smoothstep(.047,.051,cos(k*.91+1.92)));
    stripe*=.83+.13*arc-.18*cut;
    stripe+=vec3(.18,.22,.33)*h;
    vec3 dir=refract(-ray,normal,1./1.618);
    vec2 refracted=vPos.xy-dir.xy*vPos.z/min(-.1,dir.z);
    float channel=mix(vPos.x,refracted.x,smoothstep(.12,.95,b));
    float id=floor((channel+.5)*12.);
    float ci=mod(id,12.);
    float view=(11.-ci)/11.;
    vec2 focus=mix(vec2(.482,.502),vec2(.607,.649),power(1175.,1336.,t));
    vec3 loc=datum+vPos*ribMm;
    vec2 unrolled=(datum.xy+vec2(k,refracted.y)*ribMm-vec2(.0,1.15))/vec2(69.6,42.96)+.5;
    float align=smoothstep(1282.,1340.,t);
    vec2 point=mix(focus+vec2(k,refracted.y)*vec2(.00815,.01317),unrolled,align);
    vec3 cap=layers(point,view);
    // Integrate both sides of a column boundary where a refracted ray covers
    // more than one printed separation. The texture array itself is discrete.
    float bands=(channel+.5)*12.;
    float boundary=fract(bands)-.5;
    float halfWidth=clamp(.65*fwidth(bands),.041,1.1);
    float crossfade=.5*(1.-smoothstep(.0,halfWidth,.5-abs(boundary)));
    float other=(11.-mod(id+sign(boundary),12.))/11.;
    cap=mix(cap,layers(point,other),crossfade*polish);
    // A band of physical subcolumns, receding below the focused surface.
    float fine=wave((channel+.5)*12.);
    float grainCell=smoothNoise(vec2(id,refracted.y*9.));
    float spot=wave((channel+.5)*25.66+refracted.y*13.4);
    float channelLight=.94-.051*fine+.083*grainCell+.023*spot;
    cap*=mix(channelLight,1.,b);
    float wall=(.0-vPos.y*.76+vPos.x*.71+.31*ci+.71*delta+.09*fleck);
    float spread=mix(-17.,21.,printPass);
    float ink=smoothstep(wall-.31,wall+.33,spread);
    float head=gauss((wall-spread)*1.57);
    float lip=gauss((wall-spread+.027)*11.);
    vec3 c=mix(stripe,cap,ink);
    c=mix(c,vec3(.989,.976,.946),.26*head);
    c+=vec3(.14,.16,.19)*lip;
    c+=fleck*.028+grain*.013;
    // Once optically registered, the photograph and the raked highlight agree
    // in the actual viewing direction. Light still crosses each true facet.
    vec3 center=vPos+ray*length(vView)+datum*align/ribMm;
    float turn=degrees(atan(-center.x,center.z));
    float index=(22.78-turn)/43.;
    vec2 printed=(loc.xy-vec2(.0,1.15))/vec2(69.6,42.96)+.5;
    vec3 sharp=layers(mix(focus+vPos.xy*vec2(.00815,.01317),printed,align),index);
    c=mix(c,sharp,smoothstep(.31,.91,release)*.948);
    float line=smoothstep(.0,.44,printPass);
    c*=1.-line*(.092+.18*b)*cut;
    c*=1.-.39*gauss((vWave+1.13)*2.)*smoothstep(1177.,1189.,t);
    c+=vec3(.9,.969,1.)*env*(.038+.44*fr+.114*b)*line;
    c+=vec3(.11,.18,.24)*gauss((vWave-.6)*3.2)*line;
    c+=vec3(.04,.053,.066)*h*b;
    if(t>1312.){
        // The glancing band carries us out of the optical close-up. The
        // physical stops still advance through their actual viewing angles.
        vec3 flatN=rot[2];
        vec3 dirL=normalize(vec3(-.69+.38*lamp,.72,.84));
        float key=sat(dot(flatN,dirL));
        float fill=sat(dot(flatN,normalize(vec3(.69,-.38,.67))));
        float rim=sat(dot(flatN,normalize(vec3(.76,.51,-.42))));
        float fresnel=pow(1.-sat(dot(flatN,V)),2.7);
        float light=.49+.46*key+.15*fill+.15*rim;
        float actual=degrees(atan(-ray.x,ray.z));
        vec3 flags=environment(reflect(-V,flatN),.10);
        float fineGrain=smoothNoise(loc.xy*41.+loc.z*vec2(18.,7.14))-.50;
        float grit=.43*fineGrain+.57*grain;
        vec3 image=emulsion(loc,printed,turn,actual,flags,light,fresnel,grit);
        image+=vec3(.007,.010,.025)*rim+.006*grain;
        float finger=smoothstep(1312.,1348.,t);
        float alpha=smoothstep(.0,1.,finger*1.52-.46*printed.x-.06*printed.y);
        c=mix(c,image,alpha);
    }
    outColor=vec4(clamp(c,.0,1.),vCode);
}
