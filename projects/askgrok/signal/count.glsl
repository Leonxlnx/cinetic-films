// An enamel surface for the waitlist avatars. The field only becomes light after a match.
uniform sampler2D initials;
flat in vec4 details;
flat in vec4 paper;
flat in vec4 move;
flat in vec3 normal;
flat in vec4 beams;
flat in vec2 world;
vec3 tint(int i){
    if(i==2)return vec3(.497,.281,.94);
    if(i==1)return vec3(.056,.636,.611);
    if(i==3)return vec3(.831,.201,.397);
    if(i==4)return vec3(.0,.51,.995);
    if(i==5)return vec3(.381,.339,.819);
    if(i==6)return vec3(.871,.295,.67);
    if(i==7)return vec3(.202,.54,.868);
    return vec3(.124,.418,.988);
}
float mark(vec2 local,float level,int id){
    vec2 samplePt=clamp(local*.488,vec2(-.49),vec2(.49));
    vec2 cell=vec2(float(id%12),float(id/12));
    return textureLod(initials,(cell+.5+samplePt)/vec2(12.,8.),level).r;
}
void main(){
    float f=frame;
    float blur=details.w;
    float r=details.z;
    float subpixel=1080./size.y;
    float aa=.87*paper.y*subpixel;
    float edge=aa+1.23*blur;
    float u=paper.z;
    float phase=move.y;
    float tail=beams.y;
    vec2 unit=st/r;
    float distance=length(st)-r;
    float d=distance;
    float cover=ss(edge,-edge,d)*min(1.,sq(r/(edge+.01)));
    float left=abs(d);
    vec3 dye=tint(int(details.y+.5));
    int code=int(details.x+.5);
    // Keep the address colors through the contact match.
    if(code==0)dye=vec3(.205,.456,.974);
    if(code==1)dye=vec3(.098,.603,.493);
    if(code==3)dye=vec3(.858,.29,.492);
    if(code==4)dye=vec3(.02,.55,.872);
    if(code==5)dye=vec3(.731,.428,.121);
    if(code==6)dye=vec3(.27,.476,.751);
    if(code==7)dye=vec3(.193,.534,.378);
    float ml=log2(max(1.,89.*(aa+blur*1.72)/r));
    float slope=dot(unit,vec2(.15,1.));
    float surface=.959-.078*slope;
    float top=ss(-.13,-.94,unit.y)*ss(.89,-.62,unit.x);
    float shift=ss(717.,753.,f);
    float sunrise=ss(798.,831.,f-8.*(u-.5));
    float night=ss(794.,819.,f+6.*(u-.5));
    float batch=ss(762.,801.,f);
    float pigment=move.z*.211+.057*cos(.012*world.x+f*.08);
    vec3 col=dye*surface;
    col=mix(col,vec3(.959,.958,1.),(.095+.194*u+.049*pigment)*shift*(1.-paper.w));
    float t=.5+.5*sin(.0046*world.x+world.y*.00382+f*.092+.73*u);
    float current=bell(world.x-4.*world.y/9.+1541.-3071.*ss(753.,795.,f),143.);
    vec3 returnTone=mix(vec3(.144,.484,.889),vec3(.613,.385,.985),t);
    vec3 edgeTone=mix(vec3(.911,.882,1.),returnTone,ss(.16,.91,t));
    float wave=win(745.,765.,791.,806.,f);
    col=mix(col,edgeTone,wave*(.713+.277*u));
    col=mix(col,returnTone,batch*.73);
    col+=.227*current*vec3(.51,.78,.997);
    col+=.017*airy(d+2.,2.);
    float wc=.82+dot(normal.xy,vec2(.21,-.19));
    float shine=gauss((unit+vec2(.31,.67))/vec2(.691,.195));
    float edge0=airy(d+2.,1.16+1.23*blur);
    col+=shift*(.142*shine+.248*top*edge0+.092*top)*wc;
    float lettering=mark(unit,ml,int(details.x+.5))*ss(756.,740.,f)*ss(1.02,.91,length(unit));
    lettering*=1.-move.x*.041;
    col=mix(col,one,.996*lettering);
    float glint=beams.z;
    vec3 light=mix(vec3(.147,.53,1.),vec3(.351,.974,1.),
                     u*.6+.22*beams.w+.18*tail);
    col=mix(col,light,night);
    col+=glint*vec3(.42,.529,.485)+.55*light*tail;
    col+=.521*beams.x*vec3(.79,.95,1.);
    float penumbra=r*.18+1.61*blur;
    float below=length(st-vec2(.044*r,.23*r))-.84*r;
    float shadow=.273*airy(max(.0,below),penumbra)*ss(1.68,1.25,length(unit));
    shadow*=shift*(1.-night);
    float specular=ss(749.,762.,f)*ss(811.,781.,f);
    float lift=paper.w*specular;
    col+=.118*lift*dye*airy(d,7.);
    float envelope=airy(distance,.341*r+.54*blur);
    float narrow=airy(distance,.115*r+.42*blur);
    float soft=ss(1.75,1.2,length(unit));
    float emission=(.46*beams.x+.143*lift)*envelope*soft;
    float glare=gauss(st/(r+3.*blur+.01));
    vec3 add=emission*vec3(.57,.33,.94)+glare*night*light*(.28+.31*glint)*soft;
    float edgeShadow=shadow*(1.-cover);
    vec4 shape=vec4(col*cover+add+.125*edgeShadow*vec3(.65,.39,1.),cover+edgeShadow);
    fragColor=shape*paper.x;
}
