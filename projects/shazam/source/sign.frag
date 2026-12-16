in vec2 q;
uniform sampler2DArray letters;
uniform vec3 box;
uniform mat3 toLocal;
uniform vec3 origin;
uniform float span;
uniform float layer;
uniform float mode;
uniform float strain;
uniform float frost;
out vec4 color;
float base(vec2 x){
    return textureLod(letters,vec3(x/span+.5,layer),0.).r;
}
float shape(vec3 p){
    float d=base(p.xy);
    float h=box.z-.009-.056*mode;
    float roundness=mix(.025,.069,mode);
    float z=abs(p.z);
    float bulb=sqrt(sat(-d*11.))*.038*mode;
    vec2 g=vec2(d,z-h-bulb)+roundness;
    float b=min(max(g.x,g.y),0.)+length(max(g,0.))-roundness;
    // The inflated panel seam pulls in at the equator.
    b+=mode*.006*exp(-sq(z*105.))-.009*mode;
    return b;
}
vec3 gradient(vec3 p){
    vec2 e=vec2(.0038,0.);
    return norm(vec3(shape(p+e.xyy)-shape(p-e.xyy),
                     shape(p+e.yxy)-shape(p-e.yxy),
                     shape(p+e.yyx)-shape(p-e.yyx)));
}
vec4 mineral(vec3 p){
    vec2 uv=p.xy*1.14+p.z*vec2(.36,.63)+vec2(.234,.47)*layer;
    return textureLod(fields,uv,0.);
}
vec3 ice(vec3 r,vec3 p,vec3 n,vec3 N,float nd){
    float a=base(p.xy);
    vec4 m=mineral(p);
    vec4 tiny=mineral(p*3.23);
    vec3 n1=norm(N+transpose(toLocal)*vec3((m.rg-.5)*.11+.28*(m.a-.18),(m.b-.5)*.21));
    vec3 reflected=reflect(r,n1);
    vec3 through=refract(r,n1,1./1.305);
    float edge=pow(1.-nd,2.4);
    vec3 spec=bath(reflected,.95+m.r*2.7);
    vec3 exitRay=norm(through+N*(.25+.25*m.g));
    vec3 trans=bath(exitRay,1.05);
    float rim=exp(-abs(a)*55.);
    vec3 direction=norm(toLocal*through);
    vec3 body=vec3(.004,.125,.23);
    float lengthEstimate=min(abs(a)/(.12+length(direction.xy)),.34/(.26+abs(direction.z)));
    float s=0.;
    float crystal=0.;
    for(int k=0;k<4;k++){
        vec3 cut=p+direction*(float(k)+.53)*(.032+.18*lengthEstimate);
        vec4 crack=mineral(cut+vec3(.21,-.57,.14)*float(k));
        float vein=smoothstep(.22,.80,crack.w);
        float bubble=smoothstep(.66,.95,mineral(cut*4.86).z);
        s+=(vein*.22+bubble*.24+sq(crack.x)*.04);
        crystal+=.055*abs(crack.z-.54);
    }
    float caustic=pow(sat(m.x*.57+tiny.y*.21+m.w*.77),6.);
    body+=trans*vec3(.097,.42,.71)*(.92+.92*m.x);
    body*=.79+.84*crystal;
    body+=vec3(.24,.62,1.14)*s;
    body+=vec3(.65,1.13,1.55)*(rim*.66+caustic*1.35);
    float facing=sat(dot(n1,light));
    body+=vec3(.32,.68,.85)*(.27+.5*rim)*facing;
    body+=vec3(.54,.97,1.21)*pow(sat(dot(reflected,light)),59.)*3.;
    float snowy=smoothstep(.55,.93,N.y*.68+.22*m.g+.24*tiny.r);
    body=mix(body,vec3(.8,1.17,1.44),sat(frost*(.15*m.g+snowy*.7+.46*rim)));
    body=mix(body,spec,.15+edge*.62);
    body+=pow(sat(dot(n,vec3(.53,.71,.45))),9.)*.178;
    if(streak>.001){
        // Rays cross separate planes of air and fractured crystal at real depths.
        float vein=0.,shadow=0.;
        vec3 dir=norm(toLocal*refract(r,N,.7663));
        for(int j=0;j<7;j++){
            float z=(float(j)+.24)*.014;
            vec3 cut=p+dir*z;
            vec2 uv=vec2(cut.z+cut.x*.32+cut.y*.17,cut.y-.34*cut.x);
            vec4 patchwork=textureLod(fields,uv*(1.68+.21*float(j))+float(j)*.375,0.);
            float crack=smoothstep(.285,.74,patchwork.a);
            float facets=smoothstep(.21,.56,patchwork.r);
            float bubble=smoothstep(.676,.752,patchwork.b);
            vein+=exp(-float(j)*.34)*(crack*.96+bubble*.85+facets*.071);
            shadow+=facets*(patchwork.g-.24)*.56;
        }
        vec3 sapphire=vec3(.004,.086,.25)*(.4+shadow);
        sapphire+=vec3(.063,.241,.414)*(m.g+.72*tiny.r);
        sapphire+=vec3(.52,1.15,1.61)*vein;
        sapphire+=vec3(.29,.62,.85)*pow(1.-nd,4.);
        body=mix(body,sapphire,streak*.85);
    }
    return body;
}
vec3 vinyl(vec3 r,vec3 p,vec3 n,vec3 N,float nd){
    float a=base(p.xy);
    vec2 uv=p.xy+vec2(.27,.42)*layer+.11*p.z;
    vec4 m=textureLod(fields,uv*2.86,1.);
    vec4 tiny=textureLod(fields,uv*7.68,1.4);
    float pleat=sin(p.x*152.+p.y*108.+m.g*4.)*.14;
    vec2 ripple=(m.rg-.5)*.03+(tiny.rg-.5)*.031;
    ripple+=pleat*exp(-abs(a)*38.)*.18;
    vec3 n1=norm(N+transpose(toLocal)*vec3(ripple,0.));
    vec3 R=reflect(r,n1);
    vec3 refl=bath(R,2.8);
    float fres=pow(1.-nd,3.);
    vec3 cherry=vec3(1.03,.024,.012);
    vec3 blush=vec3(1.51,.135,.004);
    vec3 rubber=mix(cherry,blush,sat(.5+p.y*.89+strain*.24));
    vec3 cream=vec3(1.72,1.25,.78);
    float side=abs(p.z)+m.r*.0016;
    float width=clamp(fwidth(p.z)*.65,.0016,.009);
    float stripe=smoothstep(.024-width,.024+width,side)-smoothstep(.050-width,.050+width,side);
    float piping=(1.-smoothstep(.004-width,.005+width,side));
    rubber=mix(rubber,cream,stripe*.94+piping*.77);
    float key=sat(dot(n1,norm(vec3(-.25,.72,.44))));
    vec3 direct=vec3(.172,.08,.094)+key*vec3(1.31,1.1,.88);
    float subsurface=sat(dot(light,-r));
    vec3 body=rubber*direct;
    body+=rubber*pow(subsurface,3.)*.28;
    body+=vec3(1.,.12,.032)*pow(1.-nd,1.7)*.29;
    body=mix(body,refl,.034+.42*fres);
    body+=vec3(1.6,1.21,.74)*pow(sat(dot(R,light)),170.)*5.;
    float strip=exp(-sq((R.y-.47)*21.))*smoothstep(-.8,-.25,R.z)*(.5+.5*R.x);
    float rim=smoothstep(.80,.98,-R.z);
    body+=vec3(1.07,1.13,1.16)*(strip*.7+rim*.09);
    return body;
}
void main(){
    vec3 r=gaze();
    vec3 o=toLocal*(eye-origin),d=toLocal*r;
    vec3 inv=1./d;
    vec3 p0=(-box-o)*inv;
    vec3 p1=(box-o)*inv;
    vec3 low=min(p0,p1),hi=max(p0,p1);
    float near=max(low.x,max(low.y,low.z)),far=min(hi.x,min(hi.y,hi.z));
    if(far<max(near,0.))discard;
    float lambda=max(near,.012);
    float factor=.835/length(d);
    vec3 p;
    bool ok=false;
    for(int step=0;step<48;step++){
        p=o+d*lambda;
        float dist=shape(p);
        if(dist<.00051){ok=true;break;}
        lambda+=dist*factor;
        if(lambda>far+.001)break;
    }
    if(!ok)discard;
    vec3 pt=eye+r*lambda;
    if(flip<0. && pt.y<-.028)discard;
    vec3 n=gradient(p);
    vec3 N=norm(transpose(toLocal)*n);
    float nd=sat(-dot(r,N));
    vec3 c=mode==0.?ice(r,p,n,N,nd):vinyl(r,p,n,N,nd);
    float foot=smoothstep(-.062,.172,pt.y);
    c*=mix(vec3(.29,.64,.76),vec3(1.),foot);
    c+=exp(-sq((pt.y-.075)*44.))*vec3(.025,.04,.055);
    vec4 clip=project(pt);
    gl_FragDepth=.5+.5*clip.z/clip.w;
    color=vec4(c,1.);
}
