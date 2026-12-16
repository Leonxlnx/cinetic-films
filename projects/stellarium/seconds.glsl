// The forward control opens into a moving bank of twenty-three exposures.
// Each ray meets the filters one by one. Film indices follow lunar separation.
uniform sampler2D partial;
uniform sampler2D screenGlass;
uniform sampler2D clouds;
uniform sampler2D phrase;
uniform vec4 models[23];
uniform vec4 axisX[23];
uniform vec4 axisY[23];
uniform float phase;
uniform float reversal;
uniform int leg;
const float VIEW=2126.;
const vec3 GOLD=vec3(1.,.491,.144);
const vec3 STEEL=vec3(.236,.412,.696);
vec3 footage(vec2 q,float index,float lod){
    vec2 samplePoint=(q*155.+180.)/360.;
    float d=max(abs(q.x),abs(q.y));
    if(d>1.143)return vec3(0.);
    float i=clamp(index,4.,30.99);
    float j=floor(i);
    vec2 frameA=vec2(mod(j,8.),floor(j*.125));
    vec2 frameB=vec2(mod(j+1.,8.),floor((j+1.)*.125));
    vec2 count=vec2(8.,4.);
    vec3 a=textureLod(partial,(frameA+samplePoint)/count,lod).rgb;
    vec3 b=textureLod(partial,(frameB+samplePoint)/count,lod).rgb;
    vec3 plate=mix(a,b,fract(i));
    return pow(plate,vec3(2.48))*vec3(1.486,.761,.293);
}
float arrow(vec2 q,float w){
    return max(-q.x,(abs(q.y)+q.x-w)*.7071);
}
vec3 environment(vec3 d,float k){
    vec2 st=vec2(atan(d.z,d.x)/TAU+.763,asin(clamp(d.y,-.997,.997))/PI+.493);
    vec3 hdr=pow(textureLod(clouds,st,k).rgb,vec3(2.32));
    float high=gaussian((d.x+.39*d.y-.283)*18.);
    float low=gaussian((d.y-.17*d.x+.142)*16.);
    return vec3(.11,.189,.297)*hdr+STEEL*(.27*high+.53*low);
}
vec3 wedge(vec3 under,vec3 ray,vec2 q,vec3 normal,float f,float life,float aa,float s){
    float open=progress(16.204,16.533,s);
    float fan=progress(16.38,17.119,s);
    float hinge=1.-progress(16.84+.24*f,17.191+.1*f,s);
    q.x*=reversal;
    float first=arrow(q,.5);
    float next=arrow(q+vec2(.36363,0.),.36363);
    float shape=min(first,next);
    if(shape>.21)return under;
    float face=ink(shape,aa*1.12);
    float left=step(next,first);
    float d=abs(shape);
    float outer=gaussian(shape/.055);
    float shine=gaussian((shape+.0074)/(.0031+aa));
    float line=gaussian((shape+.0026)/(.0014+aa*.73));
    float metal=gaussian((shape+.023)/(.0013+aa));
    float underEdge=gaussian((shape+.017)/.009);
    float animate=sin(5.42*(s-16.05)-f*3.2);
    float sheen=gaussian((q.y+.22*q.x-.15*animate)*28.);
    vec3 mirror=reflect(ray,normal);
    vec3 sky=environment(mirror,3.8);
    float rgb=progress(-.108,.103,mirror.y);
    float fresnel=pow(1.-abs(dot(ray,normal)),2.51);
    float drift=(s-16.58)*.097;
    vec2 centre=vec2(.182-.355*left+drift,.036*cos(f*6.86+s*3.15)-.024);
    float radius=.202-.055*left;
    vec2 sun=turn((q-centre)/radius,-.689+.453*fan-.112*f);
    vec3 light=footage(sun,phase-11.*f,max(0.,log2(155.*aa/radius)));
    float halo=gaussian((length(sun)-1.)/.22)*(.54-.44*sun.x);
    vec3 glass=vec3(.003,.005,.014)+sky*(.17+.77*fresnel+.13*gaussian(q.y*7.));
    glass+=STEEL*(.026*rgb+.042*sheen);
    glass+=GOLD*(.038*halo+.048*outer+.064*shine);
    glass+=vec3(.32,.54,.91)*(.09*underEdge+.63*line+.13*metal);
    glass+=light*(1.14+.27*sheen)*(1.-.32*left);
    float scan=gaussian((q.x-.43*q.y-.143*animate)*12.);
    float rim=shine+.46*line+.55*underEdge+.23*metal;
    glass+=GOLD*(.34+.42*scan+.28*sheen)*rim;
    float opacity=.95-.462*fan+.071*scan;
    float interference=exp(-d*31.)*(.46+.41*sheen);
    vec3 colour=mix(vec3(1.46,1.52,1.6)+.41*outer,glass,open);
    float cover=face*mix(1.,opacity,open);
    vec3 result=mix(under,colour,life*cover);
    result+=life*vec3(.19,.228,.273)*outer*.096;
    result+=life*GOLD*interference*open*.051;
    float split=progress(16.917,17.264,s);
    vec3 imageOnly=under+light*.217*life*face;
    return mix(result,imageOnly,split);
}
vec3 stamp(vec3 under,vec3 ray,vec2 q,vec3 normal,float f,float aa,float s){
    vec2 st=q*vec2(.5625,1.)+.5;
    float lod=clamp(log2(aa*1080.*1.576)-.132,0.,8.93);
    vec2 glyph=textureLod(phrase,clamp(st,vec2(.0),vec2(1.)),lod).rg;
    float dist=abs(glyph.g-.5);
    float outline=gaussian((dist-.026)*33.);
    float weight=1.-f;
    float activePhase=leg<=1?s-17.231:s-19.51;
    float rotation=sin(activePhase*2.83+.58*f);
    float alpha=gaussian(f*7.31);
    float shift=1.-progress(.08,.75,activePhase);
    float depart=progress(1.46,2.117,activePhase);
    float sweep=gaussian((q.x-.32*q.y+1.05-1.773*activePhase-.15*f)*9.);
    float grade=sat(.5+.79*q.y-.23*q.x);
    float pullback=sin(PI*f);
    vec2 center=vec2(.753-f*1.33,.115-.281*pullback);
    center.x+=.12*rotation;
    center=mix(vec2(.187,.037),center,progress(16.883,17.327,s));
    float size=.351+.177*weight;
    vec2 at=turn((q-center)/size,-.691-.317*f);
    vec3 shutter=footage(at,phase-13.2*f,clamp(lod-1.,0.,6.));
    vec3 gas=mix(vec3(.71,.481,.329),vec3(.186,.348,.511),grade);
    float reflection=gaussian((q.y+.254*q.x+.172*rotation)*6.52);
    float shine=gaussian((q.x+.32*cos(f*5.2+activePhase))/.19);
    vec3 ink=vec3(.006,.011,.029)+gas*(.63+.14*reflection)+GOLD*.134*shine;
    float contribution=1.-progress(0.,.042,f);
    float alive=progress(.021,.177,activePhase)*(1.-progress(leg==2?2.45:1.913,leg==2?2.68:2.273,activePhase));
    float paper=1.-progress(.92,1.,abs(q.y)*1.46);
    vec3 col=under;
    float wFront=step(.02,f);
    float trailing=shift+.82*depart;
    float cover=progress(.43,.64,activePhase)*(1.-progress(1.418,1.98,activePhase));
    float opacity=1.-.47*cover;
    if(leg<=1)col+=.051*shutter*(.32+.94*shine)*paper*opacity;
    col=mix(col,vec3(.001,.002,.006),glyph.r*(.083+.611*contribution)*alive);
    col+=gas*outline*(.026+.198*sweep+.33*trailing)*(.39+.61*contribution)*alive;
    vec3 paint=mix(vec3(.891,.728,.573),vec3(.472,.57,.721),grade);
    paint+=GOLD*(.24*reflection+.7*sweep);
    paint+=STEEL*.17*(1.-shine);
    if(leg==2){
        vec3 carbon=vec3(.001,.004,.014);
        paint=mix(carbon,vec3(.029,.013,.008),grade);
        paint+=GOLD*.019*sweep;
    }
    col=mix(col,paint,glyph.r*contribution*(1.-shift*.38)*alive);
    return col;
}
vec3 solarPaper(vec2 p,float t){
    float q=max(0.,t-19.52);
    float start=settle(.0,.872,q,2.17);
    float move=progress(1.233,2.214,q);
    float travel=progress(19.218,19.570,t);
    vec2 st=(p-vec2(2086.-431.*(1.-start),-174.+344.*start))/2404.;
    st=turn(st,-.163+.22*q);
    vec3 picture=footage(st,phase-.263,0.);
    float arc=length(p/vec2(1476.,839.));
    vec3 film=vec3(.673,.551,.419)*(1.-.73*arc);
    float shade=progress(-178.,249.,p.x-1092.*(1.-start)+.552*p.y-1431.*move);
    vec3 blaze=vec3(.214,.136,.045)*shade;
    float cursor=length(p-vec2(1179.,233.))-2380.*travel;
    vec3 sunlight=vec3(.48,.241,.084)*gaussian(cursor/152.);
    return film+picture*.46+blaze+sunlight;
}
void main(){
    vec2 p=(uv-.5)*gate;
    vec3 ray=normalize(vec3(p,VIEW));
    float t=reversal<0.?time-35.467+16.:time;
    float hand=progress(16.21,16.478,t);
    vec3 base=vec3(.00191,.00376,.00864);
    base+=STEEL*.043*gaussian(length(p*vec2(.61,1.27)+vec2(292.,144.))/670.);
    base+=GOLD*.022*gaussian(length(p-vec2(449.,95.))/548.);
    if(leg==0)base=mix(texture(screenGlass,uv).rgb,base,hand);
    if(leg==2)base=solarPaper(p,t);
    vec3 col=base;
    float aa0=1920./size.x;
    for(int i=22;i>=0;i--){
        vec3 n=cross(axisX[i].xyz,axisY[i].xyz);
        float facing=dot(ray,n);
        float d=dot(models[i].xyz,n)/facing;
        if(d<=.01||axisX[i].w<=.001)continue;
        float unit=models[i].w;
        vec3 at=(ray*d-models[i].xyz)/unit;
        vec2 q=vec2(dot(at,axisX[i].xyz),dot(at,axisY[i].xyz));
        float pixelScale=aa0*d/(VIEW*unit*max(.14,abs(facing)));
        float f=float(i)/22.;
        if(leg==0){
            float split=progress(16.92,17.378,t);
            vec3 current=col;
            if(max(abs(q.x),abs(q.y))<=.74)current=wedge(col,ray,q,n,f,axisX[i].w,pixelScale,t);
            if(split>.0)current=mix(current,stamp(col,ray,q,n,f,pixelScale,t),split);
            col=current;
        }else col=stamp(col,ray,q,n,f,pixelScale,t);
    }
    if(leg==1){
        float travel=progress(19.218,19.570,t);
        float front=length(p-vec2(1179.,233.))-2380.*travel;
        float flow=progress(141.,-43.,front);
        col=mix(col,solarPaper(p,t),flow);
    }
    float start=progress(16.124,16.256,t);
    if(leg==0)col=mix(texture(screenGlass,uv).rgb,col,start);
    pixel=vec4(max(col,vec3(0.)),1.);
}
