#version 330
// The same physical PRINT lettering meets an uncoated sheet.
uniform sampler2D pressWord,phrase;
uniform mat3 printMap;
uniform float shutterPart;
uniform vec2 pressCenter;
uniform float frame,alternate,gap,polish;
in vec2 uv;
out vec4 outColor;
#define TAU 6.28318530718
#define PI 3.14159265359
float sat(float v){return clamp(v,0.,1.);}
float gauss(float x){return exp(-x*x);}
float power(float a,float b,float t){
    float x=sat((t-a)/(b-a));
    return x*x/(x*x+(1.-x)*(1.-x));
}
float inkLead(float t){
    return mix(-1676.,1503.,power(1044.,1115.,t))+1520.*smoothstep(1080.,1095.,t);
}
float frontFilter(float d,float sweep,float halfSize){
    // Integral of a moving step over a box exposure, with a soft static
    // boundary. Integrating between shutter samples avoids a stepped edge.
    float r=max(.001,halfSize);
    float u=.5*sweep;
    if(d<=-r-u)return 1.;
    if(d>=r+u)return 0.;
    float l=d-u;
    float h=d+u;
    vec2 z=clamp(vec2(l,h),-r,r);
    vec2 p=z*.5-z*z/(4.*r)+min(vec2(l,h)+r,vec2(.0));
    if(u<.001)return 1.-smoothstep(-r,r,d);
    return clamp((p.y-p.x)/(2.*u),.0,1.);
}
float bandFilter(float d,float sweep,float size){
    float width=sqrt(size*size+sweep*sweep*.171);
    return size/width*gauss(d/width);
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
float wicking(vec2 q){
    mat2 rot=mat2(.64,-.77,.77,.64);
    float v=.58*smoothNoise(q);
    q=rot*q*2.35+3.1;
    v+=.29*smoothNoise(q);
    q=rot*q*2.171+4.4;
    v+=.17*smoothNoise(q);
    return v-.52;
}
float shape(vec2 p,float t){
    float a=power(904.,926.,t);
    // P becomes p. Its bowl moves down while the four following letters
    // change baselines together. Measure both displacements prior to blending.
    // This leaves the narrow counters and the dot over i intact.
    float capX=mix(1.754,-1.857,smoothstep(953.42,994.63,p.x));
    vec2 delta=mix(vec2(capX,7.78),vec2(-1.754,-7.222),smoothstep(994.65,999.5,p.x));
    delta*=polish*smoothstep(gap-2.,gap+2.,p.x);
    vec2 uv1=(p-pressCenter-a*delta)/vec2(272.,126.)+.5;
    vec2 uv2=(p-vec2(960.,540.)+(1.-a)*delta)/vec2(500.,146.)+.5;
    float d0=(texture(pressWord,uv1).r*255.-128.)/5.;
    float d1=(texture(phrase,uv2).r*255.-128.)/5.;
    float reg=1.-smoothstep(gap-1.,gap+1.,p.x);
    float m=power(911.,942.,t);
    float front=1174.-m*433.;
    front=mix(front,1048.-343.*power(913.,941.,t)+.19*(p.y-540.),polish);
    float sx=p.x-front;
    float d=mix(d0,d1,a);
    if(polish>.5 && p.x>1111.52){
        float deposit=power(914.,926.,t);
        d=min(d0+8.*a,d1+14.*(1.-deposit));
    }
    d=mix(d,max(d1,-sx*.75),reg);
    return d;
}
vec3 substrate(vec2 p,float t){
    vec2 paper=p/vec2(1920.,1080.);
    float d=shape(p,t);
    float nw=smoothNoise(p*vec2(.09,.63))-.5;
    float grain=noise(floor(p))-.5;
    float fleck=smoothNoise(p*vec2(.38,.09))-.5;
    float fiber=.029*nw+.013*grain+.022*fleck;
    float variation=smoothNoise(p*.0158)-.5;
    float ink=.93-.016*variation;
    float lamp=gauss(length((paper-vec2(.387,.33))*vec2(1.71,1.37)));
    vec3 sheet=vec3(.934,.921,.877)+vec3(.051,.054,.062)*lamp+fiber+.006*variation;
    vec3 pigment=mix(vec3(.026,.066,.135),vec3(.038,.121,.437),smoothstep(902.,936.,t));
    float register=1.-power(903.,947.,t);
    float absorb=smoothstep(901.,921.,t);
    float shift=1.09*nw+.52*grain+.46*fleck;
    float raw=d+shift*absorb;
    float stroke=1.-smoothstep(-.62,.62,raw);
    float depression=(.59+.69*register);
    float rim=gauss((raw+.05)*1.33);
    float deboss=gauss(raw*.44)*(.82+.18*nw);
    if(abs(d)<18.){
        float v0=shape(p+vec2(1.,.0),t)-shape(p-vec2(1.,.0),t);
        float v1=shape(p+vec2(.0,1.),t)-shape(p-vec2(.0,1.),t);
        float light=dot(vec2(v0,v1)*.5,normalize(vec2(.48,.82)));
        sheet+=light*deboss*depression*.318;
        sheet-=.071*rim;
        pigment*=1.-.24*rim;
        pigment+=.084*light*deboss;
    }
    pigment+=fiber*.81+nw*.024;
    vec3 c=mix(sheet,pigment,stroke*ink);
    float moon=power(997.,1039.,t);
    if(t>992.){
        // Capillary spread over the field. The line remains reserved paper.
        // Center of the shaped period at 74 px on the final impression.
        vec2 point=p-vec2(1117.8642,554.6964);
        float rd=length(point*vec2(.937,1.31));
        float r=moon*1342.;
        if(alternate>.5){
            rd=p.x-112.+(p.y-540.)*.43;
            r=mix(-525.,2437.,moon);
        }
        float band=rd-r;
        float bleach=power(1051.,1098.,t);
        float w=wicking(p*vec2(.018,.021));
        float edge=band+min(r*.19,171.)*w-3.63*grain+7.82*nw;
        float dt=.5*shutterPart;
        float spread=1342.*(power(997.,1039.,t+dt)-power(997.,1039.,t-dt));
        float a=smoothstep(995.,1003.,t)*frontFilter(edge-.25,spread,1.55);
        float periphery=bandFilter(edge,spread,11.73);
        float re=bandFilter(edge,spread,3.67);
        float fine=bandFilter(edge,spread,1.26);
        float trace=smoothNoise(p*vec2(.38,.031))-.5;
        float haze=wicking(p*vec2(.004,.007));
        vec3 blue=mix(vec3(.027,.107,.495),vec3(.086,.237,.892),.76+.35*haze);
        blue+=vec3(.012,.036,.044)*w+fiber*.78;
        blue*=1.-.22*periphery-.12*re;
        blue+=vec3(.014,.083,.176)*trace*periphery;
        c=mix(c,blue,a);
        c=mix(c,vec3(.94,.938,.91)+fiber,stroke*a);
        c+=vec3(.053,.102,.127)*fine*a;
        // Thickened clear optical ridges advance through the punched counters.
        float x=.928*(p.x-960.)-.372*(p.y-540.);
        // The last color band is the first physical lens. Their pitch, hue,
        // highlights and even the grain positions agree at the exchange.
        vec3 paperRay=printMap*vec3(p.x-960.,540.-p.y,1.);
        vec2 plate=paperRay.xy/paperRay.z;
        float travel=power(1041.,1095.,t);
        float g=plate.x+.5-7.5*(1.-travel);
        float f=fract(g)-.5;
        float strip=floor(g);
        float h=gauss((f+.338-.083*sin((strip+.5)*.311))*25.);
        float shade=gauss((.5-abs(f))/.047);
        float ridge=smoothstep(1032.,1063.,t);
        c=mix(c,blue,bleach);
        c+=vec3(.04,.087,.121)*ridge*h;
        c*=1.-.18*shade*ridge;
        float site=x-ridge*(w+trace)*53.;
        float rotY=.372*(p.x-960.)+.928*(p.y-540.);
        float y=rotY+56.*sin(.49*g)+41.*haze;
        float lead=inkLead(t);
        float sweep=inkLead(t+dt)-inkLead(t-dt);
        float pass=site-lead+y*.504;
        float delta=sin(2.95*strip)+.71*sin(.736*strip);
        float cut=site-lead+y*1.12+173.*(1.13+delta)+.5;
        float cover=frontFilter(max(pass,cut),sweep,1.84);
        float spot=smoothNoise(plate*vec2(27.1,14.4))-.5;
        float seal=smoothstep(1071.,1095.,t);
        vec3 aqua=mix(vec3(.006,.273,.716),vec3(.023,.769,.938),sat(.63+delta*.22+mix(trace*.20,spot*.12,seal)));
        vec3 copper=mix(vec3(.849,.209,.029),vec3(1.,.573,.109),sat(.51+delta*.29));
        vec3 stripe=mix(aqua,copper,smoothstep(.047,.051,cos(strip*.91+1.92)));
        stripe+=(.036*fiber+.054*w)*(1.-seal);
        stripe*=.83+.13*sqrt(max(.0,1.-f*f*4.))-.18*shade;
        stripe+=vec3(.18,.22,.33)*h;
        stripe+=seal*(spot*.028+(noise(gl_FragCoord.xy)-.5)*.013);
        c=mix(c,stripe,cover);
    }
    return c;
}
void main(){
    vec2 p=uv*vec2(1920.,-1080.)+vec2(0.,1080.);
    vec3 c=substrate(p,frame);
    outColor=vec4(clamp(c,.0,1.),1.);
}
