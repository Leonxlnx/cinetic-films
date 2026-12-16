in vec2 q;
uniform sampler2D guides;
uniform sampler2D ocean;
uniform sampler2D imageA;
uniform sampler2D nextA;
uniform float portion;
uniform vec4 marks;
uniform vec4 hit;
uniform vec4 droplet;
uniform vec4 chorus;
uniform vec4 surge;
uniform float progress;
uniform int mode;
out vec4 color;

float safe(float x,float width){return 1.-smoothstep(-width,width,x);}
float notch(vec2 p,vec2 c,float r,float w){return safe(length(p-c)-r,w);}
vec3 headspace(vec2 p,vec3 r){
    vec2 uv=vec2(.67,.451)+p*vec2(.096,-.094)+vec2(.036,-.018)*r.xy;
    uv=mix(uv,vec2(.5,.5),.03);
    vec3 plate=mix(textureLod(imageA,uv,3.8).rgb,textureLod(nextA,uv,3.8).rgb,portion);
    vec3 sky=pow(plate,vec3(2.07))*vec3(1.71,1.31,1.18)+vec3(.017,.007,.022);
    sky+=vec3(.032,.015,.029)*(1.+r.y);
    return sky;
}
vec3 glass(vec3 a){
    return bath(a,2.4)+vec3(.776,.914,1.)*exp(-sq((a.x*.23+a.y*.43+.067)*21.))*.81+
        vec3(1.2,.644,.423)*exp(-sq((a.x*.5+a.y*.15+.14)*15.))*.71;
}
vec3 rim(vec2 p,float d,vec3 r){
    // Outer bead cut from metal and the black return under the cover glass.
    const vec2 dx=vec2(.001,.0);
    vec2 n=vec2(screenDistance(p+dx.xy)-d,screenDistance(p+dx.yx)-d)*1000.;
    float rail=smoothstep(.103,.109,d);
    float h=(d-.136)/.043;
    vec3 N=norm(vec3(n*h,sqrt(max(.0,1.-h*h))));
    vec3 R=reflect(r,N);
    float line=smoothstep(.75,.95,dot(R,light));
    float bright=exp(-sq((d-.144)*421.));
    float current=.5+.5*cos(p.y*.642-.35);
    vec3 metal=(glass(R)*.81+vec3(.051,.042,.053)+.73*line+.54*bright)*
               vec3(1.05,.94,1.17);
    metal*=.58+.104*current;
    float wing=exp(-sq((d-.094)*182.));
    vec3 edge=vec3(.008,.010,.018)+glass(R)*.019+.21*wing*current;
    return mix(edge,metal,rail);
}
vec3 status(vec3 c,vec2 p,vec3 guide,float width){
    float w=width*108.;
    vec2 point=device(p);
    vec2 cap=point-vec2(220.,32.6);
    float cut=safe(roundDistance(cap,vec2(70.4,20.36),20.31),w);
    vec3 text=vec3(.004,.006,.009);
    vec3 ink=vec3(.009);
    ink=mix(ink,vec3(.026,.031,.053),notch(cap,vec2(43.,0.),12.7,w));
    ink=mix(ink,vec3(.011,.013,.024),notch(cap,vec2(43.,0.),8.3,w));
    ink+=vec3(.044,.075,.137)*notch(cap,vec2(44.,-1.),3.8,w);
    ink=mix(ink,vec3(1.14,.318,.041),notch(cap,vec2(23.,0.),4.19,w));
    c=mix(c,ink,cut);
    vec2 gear=point-vec2(397.5,90.16);
    c=mix(c,vec3(.347,.576,1.26),safe(length(gear)-24.,w));
    c=mix(c,text,guide.b);
    return c;
}
vec3 button(vec2 p,vec3 r,float width){
    vec2 center=vec2(.558,-.406);
    vec2 ray=p-center;
    float radial=length(ray);
    float waveTime=max(.0,hit.x);
    float band=radial-waveTime*3.86;
    float change=hit.y*smoothstep(-.011,.088,hit.x);
    float wave=change*exp(-sq(band*4.11));
    p-=ray*wave*.071;
    float spread=1.+chorus.x;
    float d=length(p);
    float radialStep=.362+.018*spread;
    float carrier=d-waveTime*.638*spread;
    float k=fract(carrier/radialStep);
    float bright=exp(-sq((k-.5)*36.));
    float glow=exp(-sq((k-.5)*7.2));
    float gain=smoothstep(.963,1.07,d)*(1.-smoothstep(1.1,3.12,d));
    float labelGuard=smoothstep(.04,.31,abs(p.y-1.517));
    float circles=gain*marks.y*(.009*glow+.116*bright)*mix(.245,1.,labelGuard);
    vec2 uv=device(p)/viewport;
    vec3 control=texture(guides,uv).rgb;
    float y=sat(uv.y);
    vec3 tint=mix(vec3(.006,.164,1.815),vec3(.006,.049,1.228),y);
    tint.g-=.029*(1.-sq(y));
    tint.g+=.028*(1.-y)*y;
    vec3 c=tint+circles*vec3(.52,.92,1.52);
    c+=vec3(.105,.178,.372)*wave;
    vec3 paper=vec3(2.092,2.011,2.039);
    float old=1.-smoothstep(-.037,.108,hit.x);
    float fresh=smoothstep(.13,.236,hit.x);
    float text=dot(smoothstep(vec2(.26),vec2(.81),control.rg),vec2(old,fresh))*(1.-smoothstep(19.328,19.571,progress));
    c=mix(c,paper*.79,text);
    c=status(c,p,control,width);
    float scale=marks.x;
    vec2 l=p/scale;
    float side=length(l);
    float rim=exp(-sq((side-1.)*142.));
    vec3 front=tint+vec3(.016,.036,.087);
    vec2 angle=l/max(.01,side);
    float edgeLight=exp(-sq((angle.x+.66*angle.y)*1.8))*.16+.042;
    front+=rim*edgeLight*1.52;
    c+=rim*edgeLight;
    c=mix(c,front,safe(d-scale,width));
    float ink=safe(logotype(l)*scale,width);
    float shape=logotype(l);
    float shade=logotype(l-vec2(.081,-.062)*surge.x);
    float ghost=exp(-sq((shape-.032)*23.));
    c*=1.-surge.x*(.52*(1.-smoothstep(-.032,.121,shade))+.172*ghost);
    c+=vec3(.041,.176,.624)*surge.x*exp(-sq((shade-.025)*62.))*.61;
    float night=smoothstep(19.32,20.176,progress);
    vec3 aqua=vec3(.327,.153,.143);
    c=mix(c,c*aqua,night);
    c=mix(c,paper*(1.-.26*marks.z),ink*(1.-surge.x));
    c*=1.-marks.z*exp(-sq(radial*.76))*.155;
    // In the first four frames the glass fills the field. RGB subpixels
    // resolve as the lens leaves the panel.
    float pixel=smoothstep(13.974,14.021,progress)*(1.-smoothstep(14.119,14.35,progress));
    vec2 coord=device(p)*2.85;
    vec3 textureGrid=.5+.5*cos(vec3(0.,2.094,4.189)+coord.x*6.283);
    textureGrid*=.84+.16*cos(coord.y*6.283);
    c*=1.-pixel*.18*(1.-textureGrid);
    return c;
}
vec3 bead(vec3 c,vec2 p,vec3 r,float width){
    float radius=droplet.w;
    if(radius<.001)return c;
    vec3 OC=eye-droplet.xyz;
    float t=-dot(OC,r);
    vec3 nn=OC+t*r;
    float rr=dot(nn,nn);
    vec2 plane=p-droplet.xy;
    float shadow=exp(-dot(plane,plane)*17.)*exp(-droplet.z*2.7);
    c*=1.-.53*shadow;
    float squared=radius*radius;
    if(rr>squared)return c;
    vec3 local=nn-r*sqrt(squared-rr);
    vec3 n=local/radius;
    vec3 entry=local+droplet.xyz;
    vec3 bend=refract(r,n,.735);
    vec3 back=entry-bend*(2.*dot(local,bend));
    vec3 rear=norm(back-droplet.xyz);
    vec3 outRay=refract(bend,-rear,1.36);
    vec2 point=back.xy-outRay.xy*(back.z/min(outRay.z,-.21));
    vec3 inside=button(point,outRay,width*1.35);
    vec3 R=reflect(r,n);
    float f=.037+.77*pow(1.-sat(dot(n,-r)),3.36);
    float lightA=exp(-sq((R.x*.64+R.y*.72-.5)*17.));
    float lightB=pow(sat(dot(R,light)),152.);
    vec3 outside=glass(R);
    vec3 water=mix(inside*vec3(.67,.707,.946),outside,.218+.79*f);
    water+=lightA*1.31+lightB*2.21;
    water+=vec3(.83,.314,.11)*exp(-sq((R.y+.489)*7.64));
    return mix(c,water,safe(sqrt(rr)-radius,width));
}
void main(){
    vec3 r=gaze();
    vec2 p=eye.xy-r.xy*(eye.z/min(-.0001,r.z));
    float d=screenDistance(p);
    float width=max(.00001,.84*max(length(dFdx(p)),length(dFdy(p))));
    vec3 c;
    if(surge.x>.98){
        c=button(clamp(p,vec2(-2.01,-2.67),vec2(2.01,2.495)),r,width);
        c+=glass(reflect(r,vec3(0.,0.,1.)))*(.004+.087*pow(1.-abs(r.z),3.));
    }else if(d>.176+width){
        c=headspace(p,r);
    }else{
        vec3 body=rim(p,max(.0,d),r);
        if(d>width)c=body;
        else{
            c=button(p,r,width);
            vec3 R=reflect(r,vec3(0.,0.,1.));
            vec3 coat=glass(R);
            float grazing=pow(1.-abs(r.z),3.);
            c+=coat*(.004+.29*grazing);
            c=mix(c,body,safe(-d,width));
        }
        c=mix(c,headspace(p,r),smoothstep(.176-width,.176+width,d));
    }
    c=bead(c,p,r,width);
    if(surge.w>.0) {
        float openSky=smoothstep(22.603,23.094,progress);
        float tilt=smoothstep(-.838,-.35,r.z);
        float mist=1.-(1.-openSky*tilt)*(1.-smoothstep(.0,.45,surge.w));
        vec3 goal=textureLod(ocean,gl_FragCoord.xy/size,0.).rgb;
        c=mix(c,goal,mist);
    }
    color=vec4(c,1.);
}
