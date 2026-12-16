#version 430
uniform sampler2D outline;
uniform float pitch,sectors,signal,bass,excitement,energy,pulse,now,fog;
#ifdef STRANDS
sample in vec3 local,pos,N,T;
sample in vec3 opposite,thread;
in float stepPx;
#else
in vec3 local,pos,N,T;
#endif
in vec2 crossSection;
in float relay;
flat in float filament;
out vec4 outColor;
const float tau=6.28318530718;
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float bar(vec3 r,vec3 aim,vec3 side,float w,float h,float blur){
    vec3 a=normalize(aim),u=normalize(cross(side,a)),v=cross(a,u);
    vec2 p=vec2(dot(r,u),dot(r,v))/max(.001,dot(r,a));
    vec2 sigma=sqrt(vec2(w*w,h*h)+blur*blur);
    return (w*h)/(sigma.x*sigma.y)*exp(-dot(p/sigma,p/sigma));
}
void main(){
    float theta=atan(local.y,local.x)/tau+.5;
    float radius=textureLod(outline,vec2(theta+.5/sectors,.5),0.).r;
    float r=length(local.xy);
    if(r>radius+.0004)discard;
    vec3 n=normalize(N);
    vec3 v=normalize(-pos),t=normalize(T);
    vec3 l=reflect(-v,n);
    float blur=.05+min(.84,.71*length(fwidth(l)));
#ifdef STRANDS
    float resolvable=smoothstep(7.,53.,stepPx);
    float footprint=clamp(7.5/max(4.,stepPx),.0,.62);
    float angle=sat(dot(n,v));
    // Convolve two elongated cards along the drawn steel. A consistent
    // angular footprint avoids discontinuities at triangle boundaries.
    blur=.084+footprint*(.81+.42*(1.-angle));
    vec3 axis=normalize(thread);
    vec3 occluder=opposite-axis*dot(opposite,axis);
    float proximity=.178/max(.177,length(occluder));
    float region=smoothstep(.214,.51,abs(relay));
    float soft=region*proximity*sat(proximity+.86*dot(normalize(occluder),n));
    vec3 crossRay=l-axis*dot(l,axis);
    float who=max(.0,dot(crossRay,occluder))/max(.0001,dot(crossRay,crossRay));
    float sight=length(occluder-crossRay*who);
    float cutoff=.028+blur*.25+who*.117;
    float reflection=smoothstep(.178-cutoff,.178+cutoff,sight);
    reflection=mix(1.,reflection,region*smoothstep(.0,.17,who)*smoothstep(.0,.76,proximity));
#endif
    float facing=sat(dot(n,v));
    float side=smoothstep(.04,.79,crossSection.x);
    float order=.18+.82*smoothstep(-1.16,.21,relay);
    float coat=(.64+.36*order)*(.14+.86*side);
    float edge=smoothstep(.0,.064,radius-r);
    float wave=.5+.5*signal;
    float azimuth=(wave-.53)*6.27;
    float beat=exp(-sq((r-signal*.35)*21.));
    float falloff=sq(sat(1.-r/.27));
    float emissive=excitement*(.71*beat+.56*pulse+.26);
    vec3 up=vec3(.0,1.,.0);
    vec3 diffuse=vec3(.092,.109,.142)*(.44+.56*sat(dot(n,normalize(vec3(.67,.4,.85)))));
    diffuse*=.64+.36*cos(3.13*filament);
    vec3 steel=vec3(.61,.72,.92);
    vec3 cyan=vec3(.033,.56,1.);
    vec3 indigo=vec3(.25,.113,1.);
    vec3 col=steel*bar(l,vec3(-.72,.4,.1+azimuth*.7),up,.18,1.17,blur)*2.1;
    col+=steel*bar(l,vec3(.84,.34,-.16+azimuth*.7),up,.044,1.23,blur)*4.15;
    col+=steel*bar(l,vec3(-.32,.82,.39),vec3(1.,0.,0.),.23,1.01,blur)*1.12;
    col+=vec3(.25,.31,.45)*bar(l,vec3(.32,-.82,-.24),vec3(1.,.0,.0),.087,.71,blur);
    col+=cyan*bar(l,vec3(.71,.02+.34*sin(now*2.7),azimuth*.62),up,.132,1.55,blur)*(2.73+1.65*excitement);
    col+=indigo*bar(l,vec3(.13,-.86,azimuth*.58),vec3(1.,.11,.0),.146,.84,blur)*2.67;
#ifdef STRANDS
    float silk=pow(sat(abs(dot(v,t))),1.67);
    vec3 hair=normalize(l-.21*t*dot(t,l));
    col+=.31*steel*bar(hair,vec3(.98,.4,.73),up,.21,1.1,.23+blur);
    col+=.29*cyan*bar(hair,vec3(-.72,.17,-.55),up,.24,.89,.26+blur);
    col*=mix(.67,1.,resolvable)*mix(.13,1.,reflection);
    col+=.023*steel*(1.-reflection)*order;
    diffuse*=.82+.37*silk;
    diffuse+=steel*(.005+.012*resolvable)*order;
#endif
    col*=.37+.63*sat(facing+.4);
    col+=diffuse;
    col*=coat*(.68+.32*order);
    col+=cyan*emissive*(.42+.58*falloff)*(.04+.62*pow(1.-facing,3.));
    col*=mix(.12,1.,edge)*(.48+.52*order);
    col*=mix(.17,1.,excitement);
    col+=vec3(.003,.011,.036)*emissive;
#ifdef STRANDS
    col*=1.-.86*soft;
    col*=.81+.21*smoothstep(7.,67.,stepPx);
#endif
    outColor=vec4(clamp(col*energy,vec3(.00006),vec3(18.)),max(.0001,-pos.z));
}
