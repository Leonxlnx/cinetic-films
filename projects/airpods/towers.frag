#version 430
in vec3 pos;
in float depth;
flat in vec3 N;
flat in vec4 dimensions;
flat in vec3 state;
uniform float now,night,defocus;
out vec4 outColor;
float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float line(float d,float w,float aa){return 1.-smoothstep(w-aa,w+aa,d);}
void main(){
    float seed=state.x,kind=state.y,strength=state.z;
    if(strength<.003||night<.0001)discard;
    float across=abs(N.x)>.5?pos.z:pos.x;
    float above=pos.y-dimensions.w;
    float roof=dimensions.z-above;
    vec2 uv=vec2(across,above)/vec2(.033+.032*fract(seed*11.),.042+.025*seed);
    vec2 aa=clamp(.65*fwidth(uv),.012,.69);
    vec2 cell=floor(uv);
    vec2 q=abs(fract(uv)-.5);
    float strip=hash(vec2(cell.y,seed));
    float lamp=hash(cell+10.*seed);
    float lit=step(.51+.31*seed-.32*step(.91,strip),lamp);
    float window=line(q.x,.26+.1*fract(17.*seed),aa.x)*line(q.y,.157+.13*fract(7.*seed),aa.y);
    float edgeLight=line(abs(roof-.033),.004,.012);
    float lum=.09+2.25*pow(fract(lamp*3.13),7.);
    lum*=mix(.12,1.,smoothstep(.2,.82,strip));
    float band=mix(.17,window*lit,1.-smoothstep(.44,1.15,max(aa.x,aa.y)));
    vec3 tint=mix(vec3(1.,.296,.065),vec3(1.,.79,.52),smoothstep(.16,.88,seed));
    if(fract(67.*seed)<.13)tint=vec3(.69,.85,.99);
    float ground=exp(-pos.y*3.4);
    vec3 base=mix(vec3(.0005,.001,.002),vec3(.007,.008,.01),seed*.8+.17);
    base*=1.-abs(N.x)*.36-.24*max(0.,-N.z);
    base+=vec3(.027,.008,.001)*ground;
    vec3 col=base+tint*(lum*band+step(.71,fract(seed*9.))*edgeLight*.38);
    if(N.y>.5)col=vec3(.014,.015,.017)*(.4+seed);
    if(kind>.5)col=base*.71;
    if(kind>2.5&&roof<.035)col=vec3(3.2,.056,.003)*(.4+1.1*pow(.5+.5*cos(now*3.+seed*21.),7.));
    float haze=1.-exp(-.027*max(0.,depth-4.));
    vec3 air=vec3(.029,.008,.0017)*exp(-.37*pos.y)+vec3(.002,.003,.006);
    col=mix(col,air,min(.992,haze));
    float along=smoothstep(-.4,.15,pos.y);
    outColor=vec4(max(vec3(.00008),col*night*strength),depth);
}
