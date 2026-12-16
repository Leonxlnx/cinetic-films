in vec2 q;
uniform sampler2DArray ink;
uniform sampler2D imageA;
uniform sampler2D nextA;
uniform vec4 spanA;
uniform vec4 spanB;
uniform vec4 spanC;
uniform vec3 slide;
uniform vec3 wetness;
uniform float progress;
uniform float portion;
uniform float fade;
out vec4 color;

float hash(float n){return fract(sin(n*43.611)*20202.47);}
float weld(float a,float b,float w){
    float h=max(.0,w-abs(a-b))/w;
    return max(a,b)+.25*w*h*h;
}
float bead(vec2 l,vec2 origin,float onset,float radius,float tame){
    float age=max(.0,progress-onset);
    float fall=.43*age*age*(1.+radius);
    vec2 p=l-origin-vec2(.02*age,-fall*tame);
    float u=age*3.1;
    float s=1.+.66*exp(-sq((u-.92)/.7));
    vec2 t=p*vec2(sqrt(s),1./s);
    float r=radius*smoothstep(-.046,.23,progress-onset);
    float ball=r-length(t);
    float neck=r*.81*(1.-smoothstep(.124,.364,age))-.045*smoothstep(.262,.41,age);
    vec2 q=vec2(p.x,p.y-clamp(p.y,.0,tame*fall));
    return weld(ball,neck-length(q),r*.72+.0001)-.023*(1.-smoothstep(-.086,.092,progress-onset));
}
float imprint(vec2 p,vec4 span,float vis,float flow,float idx){
    vec2 l=rotated(p-span.xy,-span.w)/span.z;
    vec2 t=l;
    float phase=progress*2.6614+idx*1.214;
    vec2 wave=textureLod(fields,t*.29+vec2(idx*.39,phase*.012),1.2).rb-.5;
    float gap=.34+.368*idx;
    float finger=sin(t.x*7.781+phase*.31)+.462*sin(t.x*16.883+phase*.53+gap);
    float sole=.16-t.y;
    float slip=flow*(.57+.33*finger);
    float jets=pow(abs(sin(t.x*12.77+idx*.225)),10.)
        +pow(abs(sin(t.x*17.814+1.79*idx+gap)),22.)*.73;
    float strand=jets*slip;
    t.x+=wave.x*(.004+.044*flow)+.0053*sin(phase+t.y*9.17+t.x*7.38);
    t.y+=slip*.11+(.081*flow*finger+.106*strand)*smoothstep(-.05,.25,sole);
    t.y=(t.y-.088)/(1.+.15*slip+.19*strand)+.088;
    t.y+=wave.y*(.003+.036*flow);
    vec2 uv=vec2(t.x*.5625+.5,.5-t.y);
    float d=textureLod(ink,vec3(uv,idx),0.).r;
    if(idx<.5){
        d=weld(d,bead(l,vec2(-.64,-.10),7.44,.016,1.27),.023);
        d=weld(d,bead(l,vec2(.313,-.112),7.76,.013,.93),.017);
        d=weld(d,bead(l,vec2(-.227,-.128),7.96,.014,.99),.024);
    }else if(idx<1.5){
        d=weld(d,bead(l,vec2(-.57,-.123),8.83,.026,1.42),.023);
        d=weld(d,bead(l,vec2(.502,-.127),8.927,.022,1.31),.019);
        d=weld(d,bead(l,vec2(.091,-.225),9.16,.031,1.68),.029);
        d=weld(d,bead(l,vec2(-.077,-.137),9.27,.014,.92),.017);
        d=weld(d,bead(l,vec2(-.34,-.132),9.63,.023,1.46),.024);
    }else{
        d=weld(d,bead(l,vec2(-.543,-.176),10.893,.018,.77),.022);
        d=weld(d,bead(l,vec2(.259,-.233),11.31,.023,1.11),.014);
        d=weld(d,bead(l,vec2(.142,-.179),11.82,.017,.922),.024);
    }
    d+=.001+.0047*wave.x-.089*sq(1.-vis);
    return d*span.z;
}
float stopSDF(vec2 p){
    vec2 center=spanC.xy+rotated(vec2( .519,-.121)*spanC.z,spanC.w);
    center=mix(center,vec2(.407,-.146),smoothstep(12.49,13.07,progress));
    float size=.045*smoothstep(10.61,11.02,progress)+.774*smoothstep(12.907,13.994,progress);
    return progress<10.61?-2.:size-length(p-center);
}
float liquid(vec2 p){
    float a=wetness.x>.001?imprint(p,spanA,wetness.x,slide.x,0.):-1.;
    float b=wetness.y>.001?imprint(p,spanB,wetness.y,slide.y,1.):-1.;
    float c=wetness.z>.001?imprint(p,spanC,wetness.z,slide.z,2.):-1.;
    return weld(stopSDF(p),weld(a,weld(b,c,.015),.012),.027);
}
vec3 world(vec2 p){
    vec2 uv=p*vec2(-.327,-.254)+vec2(.523,.676);
    uv=clamp(uv,vec2(.132,.037),vec2(.868,.969));
    vec3 plate=mix(textureLod(imageA,uv,.05).rgb,textureLod(nextA,uv,.05).rgb,portion);
    float x=lum(plate);
    float tone=smoothstep(.097,.856,x);
    float lin=max(.0,(x-.15));
    vec3 frost=mix(vec3(.009,.041,.161),vec3(1.71,1.64,1.47),tone);
    vec3 warm=mix(vec3(.373,.114,.04),vec3(2.38,1.71,1.242),tone);
    vec3 base=mix(frost,warm,warmth);
    base+=vec3(.121,.142,.162)*lin;
    return mix(base,vec3(.009,.186,.947),fade);
}
vec3 environment(vec3 r){
    vec3 c=bath(r,1.72);
    float top=smoothstep(.12,.79,r.y);
    float outer=exp(-sq((.72*r.x+.49*r.y-.11*r.z-.59)*13.));
    float spec=exp(-sq((r.y-.54)*12.));
    float left=exp(-sq((r.x-.234*r.z+.46)*9.));
    float line=exp(-sq((r.y-.17*r.x+.327*r.z-.6)*11.));
    return c*mix(.27,.67,top)+vec3(1.81,1.72,1.382)*line+
        vec3(1.24,1.781,2.13)*(.67*outer+.128*spec+left*.81);
}
void main(){
    vec3 r=gaze();
    vec3 contact=eye-r*eye.z/r.z;
    vec2 p=contact.xy/1.82;
    vec2 back=(contact-.548*r/r.z).xy/2.39;
    float dist=liquid(p);
    vec2 offset=vec2(.013,-.024);
    float shadow=liquid(p-offset);
    vec3 bg=world(back);
    float mask=smoothstep(-.04,.013,shadow-.004);
    float halo=exp(-sq((shadow+.004)*79.));
    float line=exp(-sq((shadow-.012)*117.));
    vec3 tint=mix(vec3(.91,.412,.293),vec3(.23,.41,.83),warmth);
    bg*=mix(vec3(1.),tint,mask*.73);
    bg*=1.-.39*halo;
    bg+=.46*tint*line;
    vec3 sky=environment(reflect(r,vec3(0.,0.,1.)));
    bg+=sky*.013;
    float fringe=.72/size.y;
    if(dist< -fringe){
        color=vec4(bg,1.);
        return;
    }
    const vec2 dx=vec2(.0038,.0);
    vec2 g=vec2(liquid(p+dx.xy)-liquid(p-dx.xy),
                liquid(p+dx.yx)-liquid(p-dx.yx))/(2.*dx.x);
    float dome=max(.0,stopSDF(p));
    float shift=1.-smoothstep(.07,.62,fade);
    float hump=1.-exp(-dist*mix(49.,4.7,smoothstep(.03,.58,dome)));
    float edge=1.-sat(hump);
    float z=sqrt(max(.0,1.-sq(edge)));
    vec2 uv=p*.723+sec*.011;
    vec3 micro=textureLod(fields,uv,1.7).rgb-.5;
    vec3 n=norm(vec3(-g*edge*.93+micro.xy*.021,z*.87+.033));
    vec3 reflection=reflect(r,n);
    vec3 transmitted=refract(r,n,.741);
    vec3 highlights=environment(reflection);
    float dotV=sat(-dot(r,n));
    float fresnel=.026+.948*pow(1.-dotV,3.18);
    float bright=smoothstep(.0,.91,n.y*.59+.58);
    float occ=smoothstep(.0,.016,dist);
    vec3 base=mix(vec3(.58,.018,.006),vec3(.005,.025,.291),warmth);
    vec3 submerged=mix(vec3(1.79,.051,.003),vec3(.002,.142,1.61),warmth);
    vec3 dyed=world(back+transmitted.xy*.263);
    vec3 tea=mix(base,submerged,bright*.89+micro.x*.11);
    vec3 c=tea*(.58+lum(dyed)*.39);
    c*=mix(1.18,.74,smoothstep(.04,.67,hump));
    c=mix(c,dyed*.81,.38*(1.-occ));
    float first=0.;
    if(wetness.x>.001){
        float inkA=imprint(p,spanA,wetness.x,slide.x,0.);
        first=smoothstep(-.012,.0,inkA-dist+.002);
    }
    vec3 scarlet=vec3(1.19,.023,.009)*(1.+.13*n.y+.071*micro.x);
    c=mix(c,scarlet,first*.66);
    float coating=mix(1.,.207,first);
    c+=highlights*(.083+.29*(1.-occ))*coating;
    c=mix(c,highlights,fresnel*coating);
    c=mix(c,vec3( .018,.159,1.52),smoothstep(.04,.31,dome));
    color=vec4(mix(bg,c,smoothstep(-fringe,fringe,dist)),1.);
}
