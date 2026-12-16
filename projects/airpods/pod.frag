#version 430
#include "contact.glsl"
uniform sampler2D earAO,caseAO,grid,gridN,gridAO,gridR,ledA,ledC;
uniform sampler2D lamps;
uniform mat4 streetFromCamera;
uniform float bulb;
uniform float edgeFilter;
uniform float seal;
uniform float key,warm,cool,led,rig,now,contrast,pulse,opening;
uniform int part,wire;
// At an outer contour a single MSAA sample can lie on the ceramic.
// Interpolate the normal and light response inside the covered triangle.
// Extrapolating to the uncovered pixel center flips the grazing reflection.
centroid in vec3 pos,N;
centroid in vec4 sky;
centroid in vec2 uv;
flat in int mat;
out vec4 outColor;
float sq(float x){return x*x;}
float sat(float v){return clamp(v,0.,1.);}
float hemi(vec3 n,vec3 l){float d=dot(n,normalize(l));return (d+sqrt(d*d+.051))*.486;}
float card(vec3 r,vec3 normal,vec2 size,float softness){
    vec3 n=normalize(normal);
    float d=dot(r,n);
    vec3 x=normalize(cross(vec3(0.,1.,0.),n));
    vec2 p=vec2(dot(r,x),dot(r,cross(n,x)))/max(.001,d);
    vec2 edge=abs(p)-size;
    float dist=length(max(edge,0.))+min(max(edge.x,edge.y),0.);
    return smoothstep(-softness,softness,-dist)*smoothstep(0.,.04,d);
}
vec3 mapped(vec3 n,vec2 uv){
    vec3 dp1=dFdx(pos),dp2=dFdy(pos);
    vec2 duv1=dFdx(uv),duv2=dFdy(uv);
    vec3 p2p=cross(dp2,n),p1p=cross(n,dp1);
    vec3 t=p2p*duv1.x+p1p*duv2.x;
    vec3 b=p2p*duv1.y+p1p*duv2.y;
    float scale=inversesqrt(max(1.e-26,max(dot(t,t),dot(b,b))));
    vec3 map=texture(gridN,uv).rgb*2.-1.;
    return normalize(mat3(t*scale,-b*scale,n)*vec3(map.xy*.74,max(.25,map.z)));
}
vec3 env(vec3 r,float radius,vec3 pos){
    vec3 loc=normalize(r+pos*.032);
    vec3 col=vec3(.016,.017,.022);
    col+=vec3(.71,.81,1.)*card(loc,vec3(-1.,.04,-.83),vec2(.34,1.6),.065+radius)*6.5;
    col+=vec3(1.,.992,.98)*card(loc,vec3(.68,.75,-.18),vec2(1.18,.41),.065+radius)*3.3;
    col+=vec3(.83,.89,1.)*card(loc,vec3(-.72,.8,.44),vec2(.24,.91),.22+radius)*3.1;
    col+=vec3(.93,.946,1.)*card(loc,vec3(1.,-.24,.06),vec2(.087,1.16),.024+radius)*3.65;
    col+=vec3(1.)*card(loc,vec3(.12,-1.,-.62),vec2(1.28,.13),.125+radius)*2.8;
    col+=vec3(.77,.86,1.)*card(loc,vec3(-.28,.53,-1.),vec2(1.24,.12),.048+radius)*5.5;
    col+=vec3(.25,.285,.34)*pow(sat(.48-.52*loc.y),5.);
    return col;
}
vec3 traffic(vec3 r,float blur){
    float s=sin(now*1.7+1.);
    float x=atan(r.x,r.z);
    float y=r.y-.093*s-.026*pos.y;
    float bar=exp(-abs(y)/(.02+blur*.12));
    float low=exp(-abs(y+.13)/(.008+blur*.09));
    float window=pow(sat(cos(8.*x-now*5.)*.5+.5),9.);
    return vec3(1.,.26,.045)*((4.+window*9.)*bar+.25*exp(-4.*abs(y)))+
           vec3(1.,.064,.008)*(6.*low*window)+
           vec3(1.,.54,.21)*card(r,vec3(1.,0.,.3+.39*s),vec2(.045,1.25),.04+blur)*3.;
}
vec3 vehicles(vec3 reflected,float roughness){
    vec3 origin=(streetFromCamera*vec4(pos,1.)).xyz;
    vec3 ray=normalize(mat3(streetFromCamera)*reflected);
    float reach=-origin.y/min(-.002,ray.y);
    vec2 hit=origin.xz+reach*ray.xz;
    vec2 span=vec2(4.,64.);
    vec2 st=hit/span+.5;
    float fade=smoothstep(.04,.18,-ray.y)*smoothstep(.0,.13,origin.y);
    fade*=1.-smoothstep(1.67,1.99,abs(hit.x));
    fade*=1.-smoothstep(24.,32.,abs(hit.y));
    float width=clamp(.018+roughness*.36*reach,.031,.58);
    vec2 px=st*vec2(textureSize(lamps,0));
    float extent=max(length(dFdx(px)),length(dFdy(px)));
    float lod=log2(max(width*63.,extent*.62));
    vec3 c=textureLod(lamps,st,clamp(lod,1.3,7.99)).rgb;
    return c*fade;
}
vec3 music(vec3 r,float blur){
    float x=atan(r.x,r.z);
    float y=r.y-.24*sin(2.*x+now*2.7+.3*pos.x)-.06*pos.y;
    float line=exp(-abs(y)/(.024+blur*.21));
    float line2=exp(-abs(y-.15*sin(x*3.-now))/(.006+blur*.1));
    vec3 color=mix(vec3(.085,.29,1.),vec3(.02,.825,1.),.5+.5*sin(x+now*1.23));
    return (5.+pulse*9.)*color*(line+.24*line2+.07*exp(-3.*abs(y)));
}

uniform vec4 strip[10];
uniform vec4 causticAim;
uniform vec3 causticCenter;
vec3 causticReflection(vec3 p,vec3 r){
    float pin=causticAim.y;
    float peak=0.;
    float sky=0.;
    float nearBeam=0.;
    for(int j=0;j<9;j++){
        vec4 a=strip[j];
        vec4 b=strip[j+1];
        vec3 v=a.xyz-p;
        vec3 bar=b.xyz-a.xyz;
        vec3 d=bar-r*dot(bar,r);
        vec3 q=v-r*dot(v,r);
        float x=clamp(-dot(q,d)/max(.000001,dot(d,d)),0.,1.);
        vec3 delta=q+x*d;
        float fall=dot(delta,delta)/(pin*pin);
        float beam=mix(a.w,b.w,x)*smoothstep(.2,1.3,dot(v+bar*x,r));
        peak=max(peak,exp(-.5*fall)*beam);
        sky=max(sky,exp(-.061*fall)*beam);
        nearBeam=max(nearBeam,exp(-.011*fall)*beam);
    }
    vec3 dist=p-causticCenter;
    float envelope=exp(-dot(dist,dist)*.92);
    vec3 concentrated=vec3(.24,.84,1.)*peak*13.9;
    vec3 grazing=vec3(.032,.44,1.)*(sky*3.1+nearBeam*.42);
    return (concentrated+grazing)*envelope*causticAim.x;
}

void main(){
    bool tip=mat==1;
    bool mesh=mat==3;
    if(wire==1&&part==1&&mesh&&uv.y<.34&&uv.x>.43){
        outColor=vec4(.00042,.00064,.00121,-pos.z);return;
    }
    bool graphite=mat==2||mat==8||mat==9||mat==13;
    bool alloy=mat==5||(mat>=10&&mat<=12)||mat==15||mat==14;
    if(mat==17){
        float coverage=smoothstep(.04,.89,texture(ledA,uv).r);
        float charge=smoothstep(.11,.48,led);
        vec3 emission=pow(texture(ledC,uv).rgb,vec3(2.2));
        outColor=vec4(emission*led*2.5,coverage*(.07+.93*charge));
        return;
    }
    vec3 n=normalize(N);
    float bend=max(length(dFdx(n))/max(1.e-6,length(dFdx(pos))),length(dFdy(n))/max(1.e-6,length(dFdy(pos))));
    float seam=(mat==7||mat==16||mat==6)?smoothstep(9.,39.,bend):0.;
    float vis=clamp(sky.w,.0,1.);
    if(mat==4)vis=1.;
    if(mesh)n=mapped(n,uv);
    vec3 V=normalize(-pos);
    float facing=sat(dot(n,V));
    vec3 R=reflect(-V,n);
    float c=cos(rig),s=sin(rig);
    mat3 a=mat3(c,0.,s,0.,1.,0.,-s,0.,c);
    vec3 access=contact(pos,n,transpose(a)*normalize(vec3(-.74,.94,.57)),R,part);
    if(part>=2){
        access=mix(vec3(1.),access,.19+.81*opening);
        if(mat==16)access.z=mix(1.,access.z,.73);
    }
    vec3 streetRay=R;
    n=a*n;
    R=a*R;
    vec3 bent=a*sky.xyz;
    float blur=tip?.52:mesh?.13+texture(gridR,uv).r*.22:alloy?.12:mat==2?.048:.035;
    float ao=mat==16||mat==15?texture(caseAO,uv).r:(mat<8&&!mesh&&mat!=4)?texture(earAO,uv).r:mesh?texture(gridAO,uv).r:1.;
    ao=clamp(ao,.01,1.);
    vec3 base=vec3(.93,.94,.96);
    if(tip)base*=vec3(.87,.884,.896);
    if(graphite)base=vec3(.006,.0065,.007);
    if(mat==4)base=vec3(.195);
    if(mesh)base=pow(texture(grid,uv).rgb,vec3(2.2));
    if(alloy)base=mat==14?vec3(.32,.23,.09):vec3(.22,.225,.245);
    vec3 diffuse=vec3(.039,.042,.049);
    diffuse+=vec3(1.,.988,.976)*.9*hemi(n,vec3(-.74,.94,.57));
    diffuse+=vec3(.94,.97,1.)*.28*hemi(n,vec3(.96,.04,.49));
    diffuse+=vec3(.76,.78,.85)*.065*hemi(n,vec3(.07,-1.,.24));
    diffuse+=vec3(.76,.87,1.)*.64*hemi(n,vec3(.55,.7,-.81));
    diffuse+=vec3(.83,.87,.96)*.5*hemi(n,vec3(-1.,-.14,-.94));
    diffuse+=vec3(.93,.975,1.)*.093*hemi(n,vec3(-.72,-.83,.1));
    if(tip)diffuse=diffuse*.86+.091;
    vec3 environment=env(R,blur,vec3(pos.xy,0));
    float f0=tip?.032:mesh?.015:graphite?.036:alloy?.53:.043;
    float F=mix(f0,.76,pow(1.-facing,5.));
    F*=tip?.33:mesh?.45:mat==8||mat==13?.08:mat==4?.21:1.;
    diffuse=pow(max(diffuse,vec3(0.)),vec3(contrast))*key;
    environment*=key;
    if(warm>0.){
        environment+=warm*traffic(R,blur);
        float reflective=tip?.051:mesh?.29:mat==4?.12:1.;
        if(bulb>.0001)environment+=reflective*warm*bulb*vehicles(streetRay,blur);
        diffuse+=warm*vec3(1.,.365,.093)*(.16*hemi(n,vec3(1.,-.37,-.68))+.14*hemi(n,vec3(-1.,.03,-.84)));
    }
    if(cool>0.){
        environment+=cool*music(R,blur);
        diffuse+=cool*vec3(.032,.26,1.)*(.46*hemi(n,vec3(1.,-.53,-.42))+.33*hemi(n,vec3(-1.,.22,-.5)));
    }
    float direct=clamp(vis+dot(bent,normalize(vec3(-.74,.94,.57)))*1.12,0.,1.);
    float bounce=mix(.17,.95,direct)+.05*vis;
    if(tip)bounce=.25+.75*bounce;
    if(mesh)bounce=.47+.53*bounce;
    float glossy=smoothstep(.15,.94,vis+dot(bent,R)*1.72)*smoothstep(.07,.77,vis);
    glossy*=1.-.986*seam;
    bounce*=1.-.51*seam;
    if(mesh||alloy)glossy=.21+.79*glossy;
    if(!mesh){
        // Micrometre bevels between the optical sensor and the body can
        // reflect an entire softbox into a single MSAA subsample. Integrate
        // the estimated normal cone while retaining the main glass face.
        float cone=length(fwidth(n));
        float fine=smoothstep(.052,.37,cone)*smoothstep(5.,29.,bend);
        float rim=mat==2?smoothstep(10.,46.,bend):0.;
        glossy*=1.-edgeFilter*max(.92*fine,.984*rim);
    }
    float visibility=mix(access.x,access.y,.38);
    vec3 diffusePart=base*diffuse*ao*(1.-F)*bounce*visibility;
    vec3 reflectedPart=environment*F*sqrt(ao)*glossy*access.z;

    if(causticAim.x>.00001 && part==int(causticAim.z) && mat==16){
        vec3 caustic=causticReflection(pos,streetRay);
        reflectedPart+=caustic*F*sqrt(ao)*(.38+.62*glossy)*access.z;
    }    vec3 result=diffusePart+reflectedPart;
    if(seal>.0){
        // The narrow opening admits a diminishing area of the key. Retain
        // reflected light on the outside recess as the upper lip descends.
        vec3 local=(toLocal[2]*vec4(pos,1.)).xyz;
        vec3 wall=mat3(toLocal[2])*normalize(N);
        float exposed=smoothstep(.65,1.057,local.z)*smoothstep(.21,.89,wall.z);
        exposed=max(exposed,smoothstep(2.21,2.77,abs(local.x)));
        exposed=max(exposed,smoothstep(1.09,1.52,local.y));
        float trap=part<2?.92:1.-exposed;
        if(part==2)trap*=smoothstep(-.24,-.14,local.y)*smoothstep(.12,.58,wall.y);
        if(part==3)trap*=smoothstep(.12,.58,-wall.y);
        // The small ledge behind the front recess sits at y=-.0884 cm.
        // It loses the reflected softboxes well before the last ambient
        // illumination. Keep the outside lip at z=.97 cm bright.
        float pocket=(1.-smoothstep(.64,.99,local.z))*(1.-smoothstep(2.21,2.75,abs(local.x)));
        pocket*=smoothstep(-.45,-.18,local.y)*(1.-smoothstep(.48,.75,local.y));
        if(part>=2)trap=max(trap,pocket);
        float through=1.-seal*trap;
        result=(diffusePart+reflectedPart*through*through)*through;
    }
    outColor=vec4(clamp(result,vec3(0.),vec3(20.)),wire==1?max(.01,-pos.z):1.);
}
