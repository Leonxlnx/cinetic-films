#version 330
/*reflectance*/
in vec3 vNormal;
in vec3 vAt;
in vec4 vState;
in vec4 vShape;
in vec2 vCore;
uniform vec4 uMotion;
uniform vec4 uSpec;  // yaw, pitch, light x, polish
uniform vec4 uPulse;
uniform vec2 uGlaze;
uniform float uTouch;
uniform vec2 uBridge;
uniform vec3 uDone,uNext;
out vec4 fragColor;
float hash12(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
void main(){
    vec3 n=normalize(vNormal);
    vec3 viewDirection=normalize(vec3(-uSpec.x,uSpec.y,-1.));
    vec3 key=normalize(vec3((uSpec.z-vAt.x)/400.-.64,-.81,-.76));
    vec3 bounce=normalize(vec3(.64,.51,-.47));
    float incidence=max(.0,dot(n,key));
    float fill=max(.0,dot(n,bounce));
    vec3 halfVector=normalize(key+viewDirection);
    float shine=pow(max(.0,dot(n,halfVector)),29.);
    float edge=pow(1.-clamp(dot(viewDirection,n),0.,1.),1.8);
    float travel=abs(vAt.x-uSpec.z+.19*(vAt.y-536.));
    float light=exp2(-pow(travel/129.,2.));
    float head=160.+1600.*uMotion.x;
    float blend=1.-smoothstep(-.55,.55,vAt.x-head);
    vec3 paint=mix(uNext,uDone,blend);
    float energy=1.-smoothstep(-.73,.73,abs(vCore.x)-vCore.y);
    paint*=mix(1.,mix(.68,.86,blend),energy*(1.-smoothstep(.0,.32,uMotion.y)));
    float contact=mix(.47,1.,vState.z);
    float rail=clamp(.17+.85*vState.y,0.,1.);
    float diffuse=.45+.72*incidence+.19*fill;
    vec3 ink=paint*diffuse*contact;
    vec3 rim=mix(vec3(.68,.76,.78),vec3(1.,.72,.44),blend);
    ink+=rim*(.28*edge*contact+.35*shine+.13*light*rail);
    ink+=vec3(.11,.061,.035)*vState.y*rail*(.48+.38*light);
    ink+=vec3(.05,.022,.009)*vState.w;
    float grain=hash12(floor(vAt.xy*2.7))-.5;
    if(uGlaze.x>.001){
        // Keep the bevel attached to the signed measurements. A narrow
        // reflection travels across the actual elevated faces, outpacing
        // the cursor in the middle of the rewind.
        float distance=vAt.x-uPulse.x+.255*(vAt.y-536.)+.31*vAt.z;
        float strip=exp2(-pow(abs(distance/72.),2.));
        float falloff=exp2(-pow(abs(distance/199.),2.));
        float seam=exp2(-pow(abs((vShape.x+.71)*1.62),2.));
        float opposite=exp2(-pow(abs((vShape.x-1.42)*2.1),2.));
        float edgeLight=exp2(-min(vShape.y,vShape.w-vShape.y)*.065);
        float volume=clamp(vShape.z,.0,1.);
        float top=1.-smoothstep(.0,.87,volume);
        float s=pow(clamp(vState.z,0.,1.),1.84);
        float rimA=pow(max(.0,dot(n,normalize(vec3(-.72,-.37,-.59)))),6.);
        vec3 lip=mix(vec3(.995,.967,.931),vec3(1.,.876,.674),blend);
        vec3 base=paint*mix(vec3(.71,.64,.65),vec3(1.05,1.,.99),top);
        vec3 stage=base*(.79+.31*incidence+.082*fill);
        stage*=mix(.45,1.,s);
        stage*=1.-.24*opposite-.11*edge*(1.-s);
        stage+=lip*(.09*seam+.098*edgeLight+.31*rimA)*s;
        stage+=rim*edge*(.023+.063*top)*s;
        stage+=mix(vec3(.048,.034,.023),vec3(.18,.069,.018),blend)*vState.y*top*s;
        float rate=.62+.38*vState.w;
        stage+=lip*(.18*falloff*seam+.38*strip*rimA+.36*strip*edgeLight+.052*falloff)*rate*s*uGlaze.y;
        stage+=vec3(.103,.058,.027)*falloff*s*rate*uGlaze.y;
        stage*=.96+.065*rate;
        ink=mix(ink,stage,uGlaze.x);
    }
    ink+=grain*.016;
    float dx=vAt.x-head;
    float flatShadow=exp2(-abs(dx-3.)*.124)*(.15+.28*uTouch);
    // The projected shadow travels with the distance between the mark
    // and each signed peak, along the same key as the contact on paper.
    float separation=max(.0,uBridge.x-vAt.z);
    float sweep=dx-.191*separation;
    float strip=exp2(-pow(abs(sweep)/(2.42+.112*separation),2.));
    float low=exp2(-abs(dx-1.)*.19);
    float contactShadow=(.206*strip+.118*low)/(1.+.0128*separation);
    float shadow=mix(flatShadow,contactShadow*uBridge.y,smoothstep(.014,.63,uMotion.y));
    vec3 coated=mix(paint,ink,uSpec.w)*(1.-shadow);
    fragColor=vec4(mix(coated,reflectance(coated),uSpec.w),1.);
}

