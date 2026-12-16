// Passo dello Stelvio. All object-space coordinates are metres from
// 612000E, 5154000N in UTM zone 32N. Positive Z is up.
uniform vec3 eye,rightAxis,upAxis,forward;
uniform vec3 sun,frameCrop;
uniform float lens,rollTime,distScale;
uniform vec2 res,grid,field;
uniform sampler2D ele,sumAO,hemisphere,outerPlate,valley,grain,sunmap,passShadow;
uniform float stone,relief,light,journey,widthPx,veil;
float sat(float v){return clamp(v,0.,1.);}
vec3 sat(vec3 v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
vec2 localUV(vec2 p){return (vec2(p.x,-p.y)+vec2(4000.,5040.))/10240.;}
vec2 farUV(vec2 p){return (vec2(p.x,-p.y)+vec2(29600.,30640.))/61440.;}
float edge(vec2 p){vec2 q=abs(p-.5);return .5-max(q.x,q.y);}
float heightAt(vec2 xy){
    vec2 uv=localUV(xy);
    float d=edge(uv);
    float farH=textureLod(hemisphere,farUV(xy),0.).r;
    if(d<=0.)return farH;
    float h=textureLod(ele,uv,0.).x;
    return mix(farH,h,smoothstep(.0,.04,d));
}
float altitude(vec2 xy){
    float h=heightAt(xy);
    return 2450.+relief*(h-2450.);
}
vec4 project(vec3 p){
    vec3 dp=p-eye;
    vec3 r=vec3(dot(dp,rightAxis),dot(dp,upAxis),dot(dp,forward));
    float znear=.8, zfar=50000.;
    vec2 shift=vec2(r.x*lens/(res.x/res.y),r.y*lens)-r.z*2.*frameCrop.xy;
    return vec4(shift*frameCrop.z,((zfar+znear)*r.z-2.*znear*zfar)/(zfar-znear),r.z);
}
vec3 skyDir(vec2 xy){
    vec2 ray=xy/frameCrop.z+2.*frameCrop.xy;
    return normalize(ray.x*rightAxis*(res.x/res.y)+ray.y*upAxis+lens*forward);
}
float n2uv(vec2 xy){return texture(grain,xy/512.).r;}
float cloud(vec2 xy){
    return .53*n2uv(xy)+.26*n2uv(2.07*xy)+.14*n2uv(4.21*xy)+.07*n2uv(8.67*xy);
}
vec3 atmosphere(vec3 rd){
    float s=max(0.,dot(rd,sun));
    return vec3(.48,.62,.75)+vec3(.39,.085,-.05)*pow(s,6.)+vec3(.30,.19,.12)*pow(s,42.);
}
#ifdef QUAD
out vec2 uv;
void main(){
    uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(uv*2.-1.,0.,1.);
}
#endif
vec3 heaven(vec3 d){
    float s=max(0.,dot(d,sun));
    vec3 col=mix(atmosphere(d),vec3(.16,.36,.575),smoothstep(.0,.54,d.z));
    float n=cloud(d.xy/max(.06,d.z)*2.1+vec2(6.,3.)+rollTime*.06);
    col=mix(col,vec3(1.,.89,.8),smoothstep(.48,.81,n)*smoothstep(.0,.25,d.z)*.68);
    col+=pow(s,210.)*vec3(.67,.47,.23);
    col+=pow(s,8500.)*vec3(1.0,.95,.79);
    return mix(col,vec3(.9,.89,.86),stone);
}
#ifdef SKY
in vec2 uv;
out vec4 fragColor;
void main(){
    fragColor=vec4(heaven(skyDir(uv*2.-1.)),1.);
}
#endif
#ifdef SUNMAP
in vec2 uv;
out vec4 fragColor;
void main(){
    vec2 xy=(uv*10240.-vec2(4000,5040))*vec2(1.,-1.);
    float h=heightAt(xy);
    float visibility=1.;
    float d=8.;
    for(int j=0;j<57;j++){
        float hh=heightAt(xy+d*sun.xy);
        visibility=min(visibility,smoothstep(-.044,.045,(h+3.+d*sun.z-hh)/d));
        if(visibility<=.002)break;
        d=d*1.126+4.;
    }
    fragColor=vec4(visibility);
}
#endif
#ifdef GROUND_VERTEX
in vec2 xy;
out vec3 pos;
void main(){
    vec2 uv=abs(xy);
    vec2 d=grid.x*uv+grid.y*pow(uv,vec2(5.))+25700.*pow(uv,vec2(12.));
    vec2 p=field+sign(xy)*d;
    pos=vec3(p,altitude(p));
    gl_Position=project(pos);
}
#endif
#ifdef GROUND
in vec3 pos;
out vec4 fragColor;
void main(){
    vec2 xy=pos.xy;
    vec2 uv=localUV(xy);
    vec2 uvOuter=(xy*vec2(1.,-1.)+vec2(2720.,5040.))/7680.;
    vec2 uvNear=(xy*vec2(1.,-1.)+vec2(1200.,1872.))/3072.;
    vec3 toEye=eye-pos;
    float dist=length(toEye);
    vec3 rd=-toEye/dist;
    vec3 plate=texture(outerPlate,uvOuter).rgb;
    float outerMix=smoothstep(.02,.07,edge(uvOuter))*smoothstep(.01,.08,min(min(plate.r,plate.g),plate.b));
    vec3 nearPlate=texture(valley,uvNear).rgb;
    float nearMix=smoothstep(.03,.085,edge(uvNear));
    plate=mix(plate,nearPlate,nearMix);
    float h=pos.z;
    vec3 dx=dFdx(pos),dy=dFdy(pos);
    vec3 geoNormal=normalize(cross(dx,dy));
    float metric=clamp(dist*.0015,2.5,26.);
    vec2 ex=vec2(metric,0.);
    float hx=heightAt(xy-ex)-heightAt(xy+ex);
    float hy=heightAt(xy-ex.yx)-heightAt(xy+ex.yx);
    vec3 N=normalize(vec3(hx*relief,hy*relief,2.*metric));
    float detail=n2uv(xy*1.9)-.5;
    float crag=cloud(xy*.055)-.5;
    float wind=cloud(.0031*xy+vec2(rollTime*.043,0.));
    float ao=mix(.82,texture(sumAO,uv).r,smoothstep(.02,.1,edge(uv)));
    float vis=mix(1.,texture(sunmap,uv).r,smoothstep(.00,.08,edge(uv)));
    vec2 buildingUV=(xy+vec2(568.402,186.458))*vec2(1.,-1.)/448.+.5;
    float shade=texture(passShadow,buildingUV).r*step(.0,edge(buildingUV));
    vis*=1.-shade;
    ao*=1.-.29*shade;
    float nls=max(0.,dot(N,sun));
    float sunLight=nls*mix(.20,1.,vis);
    float snow=smoothstep(2900.,3070.,h+crag*320.)*smoothstep(.60,.88,N.z);
    vec3 meadow=vec3(.315,.39,.244);
    vec3 rock=vec3(.395,.38,.35);
    vec3 base=mix(meadow,rock,smoothstep(2180.,2630.,h+crag*320.));
    base=mix(base,vec3(.86,.87,.94),snow);
    base*=1.+crag*.40+detail*.32;
    base=mix(base,plate,max(nearMix,outerMix));
    // Optical colour separation. Let the road and grazed upper ridges hold warmth.
    float luma=dot(base,vec3(.28,.61,.11));
    float grass=smoothstep(.02,.122,base.g-base.b);
    base=mix(vec3(luma),base,1.05);
    base*=mix(vec3(1.,1.,1.),vec3(.88,.96,1.08),grass);
    vec3 shadow=vec3(.375,.46,.54)*(.65+.35*N.z);
    vec3 sunlight=vec3(1.18,.92,.6)*sunLight;
    vec3 col=base*mix(.47,1.135,ao)*(shadow+sunlight);
    col*=.92+.19*wind;
    col*=1.+.065*detail;
    col=mix(vec3(.019,.032,.048),col,smoothstep(.01,.085,luma));
    float dFog=(dist*.00015)*exp(clamp((2320.-h)*.0011,-2.,2.));
    float mist=smoothstep(.43,.88,wind)*exp(-abs(2110.-h)*.0023)*veil;
    // A band of suspended water vapour through the saddle. The sightline
    // intersects the volume in world space rather than sampling the ground.
    float midZ=2290.;
    float tFog=clamp((midZ-eye.z)/min(-.028,rd.z),40.,max(41.,dist-40.));
    vec3 inAir=eye+tFog*rd;
    float vapour=cloud(inAir.xy*vec2(.0043,.0075)+vec2(.13,-.04)*rollTime);
    float aerial=smoothstep(.421,.81,vapour)*exp(-sq((inAir.z-midZ)/208.));
    aerial*=veil*smoothstep(280.,1830.,tFog)*smoothstep(10.,730.,dist-tFog);
    float fog=1.-exp(-(dFog+.085*dist/1500.+mist+.43*aerial));
    col=mix(col,atmosphere(rd),sat(fog));
    col+=vec3(.76,.38,.16)*pow(max(0.,dot(rd,sun)),19.)*(.25+fog);
    col=1.09*(col-.31)+.31;
    if(stone>0.){
        // Warm, uncoated plaster for the relief model.
        float reliefLight=sat(dot(N,normalize(vec3(-.72,.5,.5))));
        float paperTint=.68+.34*reliefLight+.035*detail;
        vec3 paper=vec3(1.,.976,.921)*paperTint*(.6+.5*ao);
        paper=mix(paper,vec3(.91,.896,.873),1.-exp(-dist*.00015));
        col=mix(col,paper,stone);
    }
    float horizon=smoothstep(14500.,24900.,dist);
    if(horizon>0.)col=mix(col,heaven(rd),horizon);
    fragColor=vec4(sat(col*light),sat(dist/10000.));
}
#endif
#ifdef ROUTE_VERTEX
in vec3 here;
in float positionArc;
out vec2 arcLimits;
void main(){
    float alt=mix(altitude(here.xy),2450.+(here.z-2450.)*relief,.34);
    if(here.x>3950.)alt=altitude(here.xy);
    vec3 p=vec3(here.xy,alt+max(.29,.00022*length(here-eye)));
    vec4 ndc=project(p);
    float d=ndc.w;
    float bias=clamp(.015*d,2.4,49.);
    ndc.z-=1.62*bias/max(1.,d-bias);
    arcLimits=vec2(positionArc,d);
    gl_Position=ndc;
}
#endif
#ifdef ROUTE
flat in vec2 segment,distanceAlong;
noperspective in vec2 local;
flat in float radius;
out vec4 fragColor;
void main(){
    float stop=sat((journey-distanceAlong.x)/(distanceAlong.y-distanceAlong.x));
    float l=clamp(dot(local,segment)/max(dot(segment,segment),1e-6),0.,stop);
    float d=length(local-l*segment);
    float coverage=1.-smoothstep(radius-.76,radius+.76,d);
    float fade=mix(1.-smoothstep(1210.,3300.,gl_FragCoord.w>.0 ? 1./gl_FragCoord.w : 20000.),1.,stone);
    fragColor=vec4(coverage*fade);
}
#endif
#ifdef POST
uniform sampler2D baseColour,routeMask,titlePlate;
uniform float typeDepth,appView,markRadius,finish;
uniform vec2 pilot;
in vec2 uv;
out vec4 fragColor;
void main(){
    vec3 col=texture(baseColour,uv).rgb;
    vec2 q=(uv-.5)/frameCrop.z+frameCrop.xy;
    float vign=dot(q,q);
    col*=1.-vign*(.69-.39*stone);
    float n=texture(grain,(gl_FragCoord.xy+floor(rollTime*60.)*vec2(-47.,57.))/512.).r;
    float b=log2(res.y/1080.*frameCrop.z);
    float ink=textureLod(routeMask,uv,0.).x;
    ink*=1.-smoothstep(.79,.96,texture(baseColour,uv).a)*(1.-stone);
    float tight=textureLod(routeMask,uv,3.+b).x;
    float halo=textureLod(routeMask,uv,4.7+b).x;
    float halo2=textureLod(routeMask,uv,6.+b).x;
    vec3 film=vec3(.033,.065,.076)+vec3(1.035,.984,.917)*pow(max(vec3(.0),(col-.046)*1.02),vec3(1.18,1.22,1.26));
    film+=vec3(.52,.104,.018)*(halo*.49+halo2*.35+tight*.35);
    col=mix(film,col,stone);
    if(typeDepth>0.){
        vec4 type=texture(titlePlate,vec2(uv.x,1.-uv.y));
        float actual=texture(baseColour,uv).a*10000.;
        float present=smoothstep(typeDepth-86.,typeDepth+41.,actual);
        vec3 onPaper=mix(type.rgb,vec3(.97,.83,.68),.054);
        col=mix(col,onPaper,type.a*present);
    }
    if(appView>0.){
        float nearInk=textureLod(routeMask,uv,1.8+b).x;
        col=mix(col,vec3(.045,.054,.044),appView*smoothstep(.04,.40,nearInk)*.86);
    }
    col=mix(col,vec3(1.,.317,.012)+tight*vec3(.06,.053,.01)*(1.-stone),ink);
    if(markRadius>0.){
        vec2 mark=(uv-pilot)*vec2(1920.,1080.);
        float d=length(mark);
        float px=1080./res.y;
        float r=markRadius*(1.+.14*sin(3.141592*finish));
        float drop=exp(-dot(mark-vec2(0.,-2.),mark-vec2(0.,-2.))/(r*r*2.35));
        col=mix(col,vec3(.023,.037,.052),.36*drop);
        col=mix(col,vec3(1.),1.-smoothstep(r-.59*px,r+.59*px,d));
        // A 1.18 pixel coverage ramp keeps the last chequers stable as they
        // travel diagonally across the raster during the final pullback.
        vec2 square=clamp(sin((6.2831853/r)*mark)/(3.1415926*px*1.18/r),-1.,1.);
        float checker=.5-.5*square.x*square.y;
        vec3 blue=mix(vec3(.13,.41,.92),vec3(.23,.61,1.),smoothstep(-r,r,mark.y));
        vec3 flag=mix(vec3(.061,.083,.086),vec3(1.),checker);
        col=mix(col,mix(blue,flag,finish),1.-smoothstep(.684*r-.6*px,.684*r+.6*px,d));
    }
    col+=(n-.5)*.021;
    fragColor=vec4(sat(col),1.);
}
#endif
