#version 330
// Before It Pops / primary bubble, linear colour until the final transfer.
uniform vec2 res, center;
uniform float radius,t,shift,powr,light,grain,pop,pose,model,lod;
uniform int mode;
uniform sampler2D spectrum,field,rng;
out vec4 frag;

#define pi 3.14159265359
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float randomN(vec2 p,float m){return textureLod(rng,p/512.,m).x-.5;}
vec2 flowA(vec2 x){return textureLod(field,x*.29,0.).xy;}
vec2 flowB(vec2 x){return textureLod(field,x*.43,0.).zw;}
vec3 refl(float nm,float c){
    // Table coordinates sample centres; 1 nm steps.
    return textureLod(spectrum,vec2((nm+.5)/1408.,(c*95.+.5)/96.),0.).rgb;
}
float layer(vec2 u,float time,float base){
    float movement=time;
    vec2 p=u;
    // Trace backwards through two scales of incompressible flow.
    // Thicker solution is carried downwards. Air currents draw filaments
    // out of the boundary, and smaller eddies shear each other.
    float dt=.17+.017*movement;
    vec2 bend=vec2(.02*time,.012*time);
    for(int i=0;i<32;i++){
        float f=float(i)/32.;
        vec2 v=flowA(p+(.42-f)*bend);
        vec2 b=flowB(p-.187+(.72-f)*bend.yx);
        vec2 d=v*.087+b*.027;
        p-=dt*(d+vec2(.016*sin(3.2*p.y+time*.15),.011+.017*cos(4.3*p.x-.2*time)));
    }
    vec2 p0=p;
    p+=.021*flowB(p*1.72+vec2(.01*time,0.))+.0042*flowB(p*4.15);
    p+=.00125*flowB(p*9.);
    float thick=base+u.y*194.+p.y*171.+(p.x-u.x)*61.;
    thick+=39.*sin(p.x*3.4+p.y*2.7+.2)+14.*sin(p.x*7.1+p.y*14.1+.3);
    thick+=22.*flowA(p*1.2).x+7.*flowB(p*1.8).y;
    thick+=4.*flowB(p0*3.7).x;
    thick+=1.2*randomN(p0*960.,1.6)+.8*randomN(p0*2700.,0.);
    return thick;
}
vec3 sky(vec2 xy){
    vec2 p=(xy-res*.5)/res.y;
    float bank=exp(-dot(p-vec2(.3,-.08),p-vec2(.3,-.08))*3.2);
    return vec3(.00083,.00109,.00127)+vec3(.00113,.0019,.0019)*bank;
}
float soft(float v,float width,float blur){
    return 1.-smoothstep(width-blur,width+blur,abs(v));
}
float box(vec3 r,vec3 aim,vec2 extent,float angle,float blur){
    vec3 n=normalize(aim);
    float facing=dot(r,n);
    if(facing<=0.)return 0.;
    vec3 a=normalize(cross(vec3(0.,1.,0.),n));
    vec3 b=cross(n,a);
    vec2 UV=rot(angle)*vec2(dot(r,a),dot(r,b))/facing;
    return soft(UV.x,extent.x,blur)*soft(UV.y,extent.y,blur);
}
vec3 dome(vec3 n,float time,float travel){
    vec3 r=reflect(vec3(0.,0.,-1.),n);
    r.xz=rot(travel+.09*sin(time*.27))*r.xz;
    float lobe=sat(dot(r,normalize(vec3(-.72,-.44,.44))));
    float key=2.4*pow(lobe,1.3)+.5*pow(lobe,14.);
    float second=pow(sat(dot(r,normalize(vec3(.84,.24,.14)))),2.);
    float third=pow(sat(dot(r,normalize(vec3(.11,.96,-.63)))),4.);
    float strip=box(r,vec3(-.98,-.38,-.55),vec2(.042,.91),.26,.012);
    float strip2=box(r,vec3(-.92,-.34,-.67),vec2(.013,.74),.26,.007);
    float panel=box(r,vec3(-.64,-.56,.52),vec2(.46,.22),-.37,.018);
    float grid=box(r,vec3(-.64,-.56,.52),vec2(.016,.23),-.37,.002);
    float white=box(r,vec3(.89,.01,-.72),vec2(.105,.74),-.34,.038);
    float white2=box(r,vec3(.82,.14,-.99),vec2(.008,.66),-.36,.006);
    float silk=box(r,vec3(.3,-.63,-.44),vec2(.3,.4),-.74,.35);
    vec3 c=vec3(.145,.16,.17)+vec3(.85,.96,1.)*key+vec3(.58,.68,.74)*second+vec3(.17,.18,.26)*third;
    c+=vec3(.97,.98,1.)*(min(1.-grid,panel)*6.7+strip*8.+strip2*4.);
    c+=vec3(.77,.94,1.)*(white*2.7+white2*7.+silk*1.1);
    return c;
}
vec3 transfer(vec3 x){
    // Smooth shoulder with a cool near-black.
    x=max(vec3(.0),x);
    x*=vec3(1.,1.,1.02);
    x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);
    return 1.055*pow(clamp(x,vec3(.00008),vec3(1.)),vec3(1./2.4))-.055;
}
vec3 shade(vec2 xy){
    vec2 p=(xy-center)/radius;
    float r=length(p);
    vec3 bg=sky(xy);
    float alpha=sat((1.-r)*radius+.5);
    if(alpha<=0.)return transfer(bg*5.);
    float c=sqrt(max(.000025,1.-dot(p,p)));
    vec3 n=normalize(vec3(p,c));
    // Keep detail attached to the curved film under camera movement.
    vec3 mat=n;
    mat.xz=rot(pose)*mat.xz;
    vec2 u=mat.xy*1.12/(.84+.28*mat.z);
    float time=t;
    float thick=layer(u,time,464.);
    float nm=clamp(mix(thick,460.,model)*powr+shift,5.,1404.);
    vec3 red=refl(nm,c);
    vec3 back=refl(nm*.67+112.+u.y*71.,c);
    vec3 lighting=dome(n,time,light);
    float graze=pow(1.-c,4.);
    vec3 result=red*lighting;
    result+=.24*back*(.44+(.68+.25*u.x)*sq(1.-c));
    result+=(1.-red)*(1.-back)*bg;
    vec3 grey=vec3(dot(result,vec3(.2126,.7152,.0722)));
    result=mix(grey,result,1.08);
    // Keep the grazing interface within display range.
    result*=1.-.7*graze;
    return mix(transfer(bg*5.),transfer(result*1.43),alpha);
}
void main(){
    vec2 xy=gl_FragCoord.xy;
    vec3 c=shade(xy);
    float noise=textureLod(rng,xy/512.,0.).y-.5;
    frag=vec4(clamp(c+noise*grain/255.,0.,1.),1.);
}
