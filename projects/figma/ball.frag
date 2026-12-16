#version 430
#include ball
in vec2 uv;
out vec4 fragColor;
vec4 triplanar(vec3 p,float freq) {
    vec3 w=p*p;w*=w;w*=w;
    w/=max(w.x+w.y+w.z,1e-5);
    vec3 t=p*freq;
    vec4 s=w.x*texture(textile,t.yz)+w.y*texture(textile,t.zx)+w.z*texture(textile,t.xy);
    return (s-vec4(.50196))*6.;
}
void main() {
    vec2 pos=uv*vec2(1920.,1080.);
    if(clipped(pos))discard;
    vec2 s=rotate2(pos-sphere.xy,-pitch)/sphere.zw;
    float q=sqrt(lens*lens-1.);
    vec3 origin=undeform(vec3(0,0,lens)+up*indentation());
    vec3 dir=undeform(vec3(s,-q));
    float invA=1./dot(dir,dir);
    vec3 closest=origin-dir*dot(origin,dir)*invA;
    float r2=dot(closest,closest);
    float aa=1.75/diameter();
    if(r2>1.+aa*2.)discard;
    vec3 intact=normalize(closest-dir*sqrt(max(.0,1.-r2)*invA));
    float above=clearance(intact);
    if(above<-aa)discard;
    vec3 n=normalize(undeform(intact));
    vec3 eye=normalize(vec3(0,0,lens)-deform(intact));
    vec3 local=transpose(spin)*intact;
    vec3 tangent;
    float dist=seamDistance(local,tangent);
    vec4 nap=triplanar(local,.76);
    vec4 crossFuzz=triplanar(local,1.77);
    vec4 low=triplanar(local,.208);
    float fibers=nap.r*.51+crossFuzz.r*.36+low.r*.24;
    float variation=nap.g*.0022+low.g*.0024;
    float groove=abs(dist+variation);
    float depth=exp(-pow(groove/.056,4.));
    float contact=ground(intact);
    // Local-coordinate clumps keep their normal variation as the ball spins.
    float detail=pileDetail();
    vec3 tufts=vec3(nap.g,crossFuzz.a,nap.b);
    vec3 tuft=world(tufts-local*dot(local,tufts));
    vec3 lit=glint(normalize(n+.061*detail*tuft),eye,contact);
    // The compressed layer of felt, with a warmer green in the pores.
    float napLight=mix(1.,.39+.61*sqrt(contact),detail);
    vec3 col=lit+((.064+.008*detail)*fibers+.017*nap.g+.012*crossFuzz.b+.016*low.a)*vec3(.98,.81,.87)*napLight;
    col.g+=.012*nap.r;
    col.b+=.016*low.r;
    if(groove<.125){
        float delta=max(.0021,min(.018,fwidth(dist))*.55);
        vec3 side=world(tangent)*sign(dist);
        float sideKey=dot(side,light);
        float ao=exp(-pow(abs(groove-.042)*64.,2.));
        float bevel=exp(-pow(abs(groove-.055)*82.,2.));
        col*=1.-(.33+.071*detail)*ao;
        col+=(-.22*sideKey+.08)*bevel;
        vec3 rubberN=normalize(n+side*.4*(groove/.04));
        float k=dot(rubberN,light);
        float key=smoothstep(-.65,.99,k);
        float tip=smoothstep(.41,.89,dot(n,rimLight));
        vec3 rubber=mix(vec3(.407,.44,.416),vec3(1.05,1.025,.99),key*.75+.24*smoothstep(-.27,.11,k));
        rubber+=vec3(.23,.24,.31)*tip;
        rubber+=vec3(.01,.012,-.038)+.013*nap.g+.009*crossFuzz.b+.008*low.g;
        rubber*=1.-(.22+.079*detail)*ao-(.09-.013*detail)*depth;
        rubber+=vec3(.027,.030,.033)*exp(-pow(groove/.016,2.))*detail;
        rubber*=1.+.04*(1.-smoothstep(.0,.018,groove));
        float mask=1.-smoothstep(.035-delta,.035+delta,groove);
        col=mix(col,rubber*contact,mask);
    }
    float fray=clamp((sqrt(r2)-.982)*56.,0.,1.);
    float a=1.-smoothstep(.999-aa,.999+aa,sqrt(r2)+fray*.0035*nap.g);
    a*=smoothstep(-aa,aa,above);
    col=mix(col,lit,fray*.27);
    fragColor=vec4(clamp(col,0.,1.)*a,a);
}
