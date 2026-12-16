// An off-axis white card, long strip, black flags and rim are evaluated
// analytically at each surface. Distances and extents are millimetres.
float panel(vec3 p,vec3 r,vec3 center,vec3 u,vec3 v,vec2 span,float width){
    vec3 n=cross(u,v);
    float dn=dot(r,n);
    float hit=dot(center-p,n)/(sign(dn)*max(.0001,abs(dn))+.0000001);
    vec3 q=p+r*hit-center;
    vec2 d=abs(vec2(dot(q,u),dot(q,v)))-span;
    float aa=max(.12,width*max(hit,0.));
    vec2 energy=1.-smoothstep(vec2(-aa),vec2(aa),d);
    return hit<0.?0.:energy.x*energy.y*min(1.,min(span.x,span.y)*1.6/aa);
}
// PHOTOGRAPHIC
vec3 boxes(vec3 p,vec3 r,float rough){
    float soft=.018+rough*rough*.98;
    float swing=workflow.w;
    float sky=smoothstep(-.40,.63,r.z);
    vec3 env=mix(vec3(.29,.27,.25),vec3(.39,.46,.54),sky)*.38*surface.y;
    // Negative front flag and floor bounce darken the shoulder naturally.
    env*=1.-.86*sat(-r.y)*inside(abs(r.z),.14,.32);
    env+=vec3(.18,.17,.15)*surface.y*smoothstep(.22,.85,-r.z);
    // Warm main window, above and to camera left. Long strip at frame right.
    float maincard=panel(p,r,vec3(-95.+swing,-133.,117.),vec3(.94868,-.31623,0.),
                          vec3(.169,.507,.84515),vec2(94.,61.),soft);
    float strip=panel(p,r,vec3(139.+swing*.28,-32.,63.),vec3(.33135,.94351,0.),
                       vec3(-.257,.090,.9622),vec2(27.,116.),soft);
    float edge=panel(p,r,vec3(-16.,54.,112.),vec3(1.,0.,0.),
                     vec3(0.,.707107,-.707107),vec2(129.,29.),soft);
    float lower=panel(p,r,vec3(-88.,-161.,-29.),vec3(.952,-.306,0.),
                      vec3(.045,.14,.989),vec2(63.,9.2),soft);
    env+=vec3(4.0,3.98,3.87)*maincard*surface.x;
    env+=vec3(3.0,3.24,3.40)*strip*surface.y;
    env+=vec3(4.60,4.81,5.25)*edge*surface.z;
    env+=vec3(1.7,1.66,1.58)*lower*surface.y;
    if(photo.x>.001)env=mix(env,fillCards(p,r,rough,env),photo.x);
    return env;
}
vec3 diffuseLight(vec3 p,vec3 n){
    vec3 L=normalize(vec3(-136.+workflow.w,-187.,199.)-p);
    vec3 K=normalize(vec3(160.,-50.,93.)-p);
    vec3 rim=normalize(vec3(-10.,110.,138.)-p);
    float key=sat((dot(n,L)+.27)/1.20);
    float side=sat((dot(n,K)+.32)/1.32);
    float top=sat((dot(n,rim)+.24)/1.24);
    vec3 light=vec3(.79,.776,.74)*key*surface.x;
    light+=vec3(.30,.332,.360)*side*surface.y;
    light+=vec3(.55,.604,.68)*top*surface.z;
    light+=mix(vec3(.18,.158,.138),vec3(.11,.136,.167),sat(n.z*.5+.5))*surface.y;
    light+=vec3(.082,.083,.086)*surface.x*sat(-n.y*.5+.5);
    if(photo.x>.001){
        vec3 a=vec3(.79,.776,.74)*key*surface.x;
        vec3 c=vec3(.55,.604,.68)*top*surface.z;
        vec3 b=light-a-c;
        light=mix(light,keyDay(p,a,b,c),photo.x);
    }
    return light;
}
float floorShadow(vec2 p){
    float down=boxSDF(p-vec2(-.15,.85),vec2(51.,11.18),3.7);
    float wrap=boxSDF(p-vec2(-45.,-.4),vec2(11.9,17.92),5.65);
    float foot=min(down,wrap);
    float under=.66*exp(-max(0.,foot)*.22)+.27*exp(-max(0.,foot)*.04);
    vec2 q=p-vec2(8.5,-25.);
    vec2 barrel=q+vec2(0.,(action.x+action.y)*.5);
    float softmask=dot(barrel*vec2(.035,.045),barrel*vec2(.035,.045));
    under=max(under,.53*exp(-softmask*.89));
    vec2 castDir=vec2(30.-workflow.w*.31,36.);
    vec2 curved=p-castDir*.72;
    float shadow=boxSDF(curved,vec2(56.,24.1),11.);
    float penumbra=clamp(23.+dot(curved,normalize(castDir))*.22,7.,45.);
    float ell=inside(shadow,0.,penumbra);
    return min(.98,under+(1.-under)*ell*.52*surface.x);
}
