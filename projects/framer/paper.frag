#version 430
uniform vec2 shiftClip;
in vec2 uv;
uniform vec3 eye,axis,head,up,taps,shiftx,shifty,altitude,metalDepth;
uniform float lens,clock;
uniform sampler2D pulp,field;
out vec4 color;
vec2 surface(vec2 p){return p*vec2(.5,-.8888888889)+.5;}
vec3 distanceToType(vec2 p){return textureLod(field,surface(p),0.).rgb;}
float sq(float z){return z*z;}
float gauss(float z){return exp(-z*z);}
float paperHeight(vec2 p,vec3 bearing){
    vec3 d=distanceToType(p);
    vec3 h=smoothstep(vec3(-.004),vec3(.004),d);
    vec3 brim=exp(-abs(d)*188.);
    float ink=dot(h,bearing);
    float edge=dot(brim,bearing);
    return .0036*ink-.00182*edge;
}
vec3 shift(vec3 point){
    vec2 p=point.xy;
    vec3 axisZ=max(vec3(.002),altitude+metalDepth*.47);
    vec3 shadow=vec3(0.);
    for(int j=0;j<3;++j){
        if(altitude[j]>.63)continue;
        float hit=0.;
        vec2 shift=vec2(shiftx[j],shifty[j]);
        vec2 L=vec2(-.61,.585);
        for(int i=0;i<9;++i){
            float z=max(.0,altitude[j]+metalDepth[j]*float(i)/8.);
            vec2 samplePoint=p-shift+L*z;
            float sd=distanceToType(samplePoint)[j];
            float rad=.0006+z*.216;
            hit=max(hit,smoothstep(-rad,rad,sd));
        }
        shadow[j]=hit*(1.-smoothstep(.21,.56,altitude[j]));
    }
    return shadow;
}
void main(){
    vec2 sampleUV=uv+vec2(-.5,.5)*shiftClip;
    vec3 d=normalize(head*lens+axis*(2.*sampleUV.x-1.)+up*(1.-2.*sampleUV.y)*.5625);
    vec3 bearing=smoothstep(vec3(-.002),vec3(.007),clock-taps);
    vec3 point=eye-d*eye.z/d.z;
    float z=paperHeight(point.xy,bearing);
    point=eye+d*((z-eye.z)/d.z);
    z=paperHeight(point.xy,bearing);
    point=eye+d*((z-eye.z)/d.z);
    vec2 p=point.xy;
    vec3 sd=distanceToType(p);
    vec2 stepper=vec2(.001,0.);
    float dx=paperHeight(p+stepper.xy,bearing)-paperHeight(p-stepper.xy,bearing);
    float dy=paperHeight(p+stepper.yx,bearing)-paperHeight(p-stepper.yx,bearing);
    vec4 farTex=texture(pulp,p*.75)-.5;
    vec4 midTex=texture(pulp,p*2.9)-.5;
    vec4 fineTex=texture(pulp,p*6.8)-.5;
    float paper=farTex.b*.52+midTex.r*.86+fineTex.g*.23+farTex.r*.23;
    vec3 n=normalize(vec3(dx*500.+paper*.12,dy*500.+midTex.b*.17,-1.));
    float pixel=clamp(length(fwidth(p))*.32,.00053,.0042);
    vec3 mask=bearing*smoothstep(vec3(-pixel),vec3(pixel),sd+(.35*midTex.r+.66*fineTex.g)*.0016);
    vec3 light=normalize(vec3(-.61,.585,-1.));
    float reflectance=dot(n,light);
    vec3 projected=shift(point);
    float shadow=max(max(projected.x,projected.y),projected.z);
    vec3 occlusion=vec3(0.);
    for(int i=0;i<3;i++){
        vec2 q=p-vec2(shiftx[i],shifty[i]);
        float sd=distanceToType(q)[i];
        float dist=length(vec2(min(0.,sd),max(0.,altitude[i])));
        occlusion[i]=.6*exp(-dist*36.)+.25*exp(-dist*10.);
    }
    float contact=max(max(occlusion.x,occlusion.y),occlusion.z);
    float angle=.42*p.x+.88*p.y;
    float aperture=.84+.175*smoothstep(-.08,.31,angle+.85-clock*.4)+.034*sin(p.x*1.6+.5);
    float fibre=.072*paper+.047*midTex.g+.014*farTex.b;
    vec3 sheet=vec3(1.,.945,.849)*(1.+fibre);
    vec3 red=vec3(.836,.127,.039);
    vec3 brown=vec3(.153,.047,.021);
    float edge=dot(exp(-abs(sd)*236.),bearing);
    vec3 pigment=mix(red,brown,mask.y+mask.z)*(1.+paper*.18+.14*edge);
    float ink=mask.x+mask.y+mask.z;
    vec3 albedo=mix(sheet,pigment,ink);
    vec3 a=albedo*(.683+.367*reflectance+.152*max(0.,n.y));
    vec3 halfVector=normalize(light-d);
    float gloss=pow(max(0.,dot(n,halfVector)),29.);
    a+=vec3(.35,.25,.13)*gloss*(.2+.63*ink+edge*.86)*(.8+.24*midTex.b);
    a*=aperture;
    a=mix(a,a*vec3(.61,.45,.34),shadow);
    a=mix(a,a*vec3(.29,.17,.13),contact);
    a+=vec3(.13,.036,.003)*shadow*(1.-contact)*(.5+.5*reflectance);
    float depth=dot(point-eye,head);
    gl_FragDepth=(65.-.024*65./depth)/(65.-.024);
    float digital=smoothstep(1.68,2.1,clock+.028*uv.y);
    vec3 flatType=distanceToType(eye.xy-d.xy*eye.z/d.z);
    vec3 crisp=smoothstep(vec3(-pixel),vec3(pixel),flatType);
    vec3 digitalInk=mix(vec3(228.,42.,11.),vec3(33.,12.,7.),crisp.y+crisp.z);
    vec3 page=mix(vec3(255.,239.,206.),digitalInk,crisp.x+crisp.y+crisp.z)/255.;
    a=mix(a,page,digital);
    color=vec4(clamp(a,0.,1.),1.);
}
