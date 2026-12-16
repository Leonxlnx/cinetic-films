#version 430
uniform vec2 shiftClip;
in vec2 uv;
uniform vec3 eye,axis,head,up,taps,shiftx,shifty,altitude,metalDepth;
uniform float lens,clock;
uniform sampler2D pulp,field;
out vec4 color;
vec2 surface(vec2 p){return p*vec2(.5,-.8888888889)+.5;}
vec3 distanceToType(vec2 p){return textureLod(field,surface(p),0.).rgb;}
void main(){
    vec2 sampleUV=uv+vec2(-.5,.5)*shiftClip;
    vec3 d=normalize(head*lens+axis*(2.*sampleUV.x-1.)+up*(1.-2.*sampleUV.y)*.5625);
    float range=-eye.y/d.y;
    if(range<=.0)discard;
    vec3 P=eye+range*d;
    vec2 p=P.xz;
    vec3 sd=distanceToType(p);
    vec3 contact=smoothstep(vec3(-.003),vec3(.006),clock-taps);
    float pixel=clamp(length(fwidth(p))*.41,.00048,.0045);
    vec3 coverage=smoothstep(vec3(-pixel),vec3(pixel),sd)*contact;
    vec4 farTex=texture(pulp,p*.79)-.5;
    vec4 closeTex=texture(pulp,p*2.865)-.5;
    float grain=.041*farTex.r+.052*closeTex.r+.048*farTex.b;
    vec3 damp=vec3(.81,.196,.042);
    float dry=smoothstep(32.75,34.275,clock-.21*p.x+.063*farTex.b);
    vec3 sheet=vec3(255.,239.,206.)/255.;
    vec3 bed=mix(damp,sheet,dry);
    vec3 ink=mix(vec3(228.,42.,11.),vec3(33.,12.,7.),coverage.y)/255.;
    float inked=coverage.x+coverage.y+coverage.z;
    vec3 printed=mix(sheet,ink,inked);
    vec3 mat=mix(bed,ink,inked)*(1.+grain*(1.+.46*inked));
    float shadow=0.,contactShade=0.;
    for(int i=0;i<3;i++){
        float h=altitude[i];
        if(h>.661)continue;
        vec2 loc=p-vec2(shiftx[i],shifty[i]);
        for(int k=0;k<8;k++){
            float z=max(.0,h+metalDepth[i]*float(k)/7.);
            float width=.00034+z*.237;
            float sd=distanceToType(loc+vec2(-.61,.585)*z)[i];
            shadow=max(shadow,smoothstep(-width,width,sd)*(1.-smoothstep(.256,.664,h)));
        }
        float sd=distanceToType(loc)[i];
        float dist=length(vec2(min(sd,.0),max(.0,h)));
        contactShade=max(contactShade,.42*exp(-28.*dist)+.35*exp(-11.*dist));
    }
    vec3 lit=mat*(.973+.059*cos(1.68*p.x+.41*p.y+.56));
    lit=mix(lit,lit*vec3(.41,.19,.087),shadow);
    lit=mix(lit,lit*vec3(.191,.116,.085),contactShade);
    lit+=vec3(.16,.075,.017)*dot(exp(-abs(sd)*226.),contact);
    lit=mix(lit,printed,smoothstep(34.254,34.784,clock));
    float depth=dot(P-eye,head);
    gl_FragDepth=(65.-.024*65./depth)/(65.-.024);
    color=vec4(clamp(lit,0.,1.),1.);
}
