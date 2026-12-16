// A triangular end cap is exactly a single reverse chevron. The two
// halves rise out of the control and resolve into a three-sided sign.
#include "projector-eye.glsl"
uniform vec2 anchor;
uniform vec2 samplingOffset;
uniform int spark;
uniform sampler2D desktop;
uniform sampler2D letterA;
uniform sampler2D letterB;
uniform sampler2D cityPrint;
uniform sampler2D clouds;
uniform sampler2D icon;
uniform sampler2D name;
uniform sampler2D tooth;
uniform vec4 units[48]; // X, X scale, Z scale, angle
uniform vec4 motion[48]; // top, visibility, cosine, sine
const float spacing=64.;
const float apothem=.288675135;
const float edgeZ=16.;
const float roof=-842.;
const vec3 steel=vec3(.143,.257,.41);
const vec3 amber=vec3(1.,.546,.197);
const vec3 warm=vec3(1.,.785,.58);
const vec3 cool=vec3(.37,.55,.858);
const vec3 midnight=vec3(.00149,.00311,.00871);
const vec2 normals[3]=vec2[](vec2(0.,-1.),vec2(-.8660254,.5),vec2(.8660254,.5));
struct Surface{
    float distance;
    int side;
    int index;
    float rim;
    float coverage;
    vec2 local;
    vec2 print;
    vec3 n;
    float pixel;
};
vec3 toLinear(vec3 c){
    vec3 y=pow(clamp(c*.971,vec3(0.),vec3(.992)),vec3(1./.48));
    vec3 a=2.32-2.08*y,b=.67*y-.118;
    return (b+sqrt(b*b+.708*a*y))/(2.*a);
}
vec2 skyUV(vec3 d){
    return vec2(atan(d.z,d.x)/TAU+.763,asin(clamp(d.y,-.997,.997))/PI+.493);
}
vec3 environment(vec3 dir,float lod){
    vec3 rgb=pow(textureLod(clouds,skyUV(dir),lod).rgb,vec3(2.2));
    return vec3(.103,.222,.422)*rgb;
}
vec2 interval(float x,float v,float a,float b){
    float f=(a-x)/v;
    float g=(b-x)/v;
    return vec2(min(f,g),max(f,g));
}
Surface firstHit(Eye eye,float fs){
    Surface best=Surface(1e8,-1,-1,0.,0.,vec2(0.),vec2(0.),vec3(0.),0.);
    vec2 z=interval(eye.pos.z,eye.ray.z,edgeZ-39.,edgeZ+39.);
    vec2 y=interval(eye.pos.y,eye.ray.y,roof,-roof);
    float nearD=max(.0,max(y.x,z.x));
    float farD=min(y.y,z.y);
    if(nearD>=farD)return best;
    float x0=eye.pos.x+nearD*eye.ray.x;
    float x1=eye.pos.x+farD*eye.ray.x;
    float left=min(x0,x1)-39.;
    float right=max(x0,x1)+39.;
    int low=time<36.51?0:clamp(int(floor(left/spacing+23.5)),0,47);
    int high=time<36.51?47:clamp(int(ceil(right/spacing+23.5)),0,47);
    for(int j=low;j<=high;j++){
        vec4 u=units[j];
        vec4 m=motion[j];
        if(u.x<left||u.x>right||m.y<.001)continue;
        vec2 shift=vec2(u.x,edgeZ);
        mat2 r=mat2(m.z,-m.w,m.w,m.z);
        vec2 o=r*((eye.pos.xz-shift)/u.yz);
        vec2 d=r*(eye.ray.xz/u.yz);
        vec2 span=interval(eye.pos.y,eye.ray.y,m.x,-roof);
        float lo=span.x;
        float hi=span.y;
        int side=3;
        for(int k=0;k<3;k++){
            vec2 n=normals[k];
            float den=dot(n,d);
            float at=(apothem-dot(n,o))/den;
            if(den<0.&&at>lo){
                lo=at;side=k;
            }
            if(den>=.0)hi=min(hi,at);
        }
        if(lo>hi||lo<.0||lo>=best.distance)continue;
        float px=fs*lo;
        vec2 v=o+d*lo;
        float yp=eye.pos.y+eye.ray.y*lo;
        if(side==3){
            float outer=-1.;
            for(int k=0;k<3;k++)outer=max(outer,dot(normals[k],v));
            float lip=(apothem-outer)*u.y;
            vec3 normal=vec3(0.,-1.,0.);
            best=Surface(lo,3,j,lip,m.y,v*spacing,vec2(0.),normal,px);
        }else{
            vec2 n=normals[side];
            vec2 m0=normalize((transpose(r)*n)/u.yz);
            vec3 normal=vec3(m0.x,0.,m0.y);
            float x=spacing*dot(v,vec2(-n.y,n.x));
            float rim=min(.5*spacing-abs(x),yp-m.x);
            vec2 art=vec2((float(j)-23.5)*spacing+x,yp);
            float width=px/max(.12,-dot(eye.ray,normal));
            best=Surface(lo,side,j,rim,m.y,vec2(x,yp-m.x),art,normal,width);
        }
    }
    return best;
}
vec3 cap(Surface face,Eye eye,vec2 p){
    float d=face.rim;
    float px=face.pixel;
    vec2 v=face.local;
    float dist=length(v);
    float ray=gaussian((v.x-.2*v.y-.09*time+1.6)/8.3);
    float shininess=gaussian((v.x+.66*v.y-91.*(time-36.34))/2.1);
    float shine=gaussian((v.x+.66*v.y-91.*(time-36.34))/13.4);
    float toothA=textureLod(tooth,v/31.,max(0.,log2(px*68.))).y;
    float key=gaussian((d-1.42)/(.384+px));
    float bevel=gaussian((d-2.19)/(.76+px));
    float screw=ink(dist-4.9,px);
    float slot=ink(rectangle(turn(v,.4),vec2(2.6,.59)),px);
    vec3 col=vec3(.186,.202,.24)+cool*(.081*ray+.056*toothA);
    col+=warm*(.188*shininess+.424*shine);
    col+=cool*key*.672;
    col*=1.-bevel*.54;
    col=mix(col,midnight+steel*.16,screw);
    col+=warm*.276*gaussian((dist-4.2)/(.32+px));
    col+=cool*.33*ink(dist-3.63,px)*(1.-slot);
    float edgeFactor=1.-progress(.11,1.31,d);
    col+=amber*.23*edgeFactor;
    float phase=progress(36.131,36.394,time);
    return mix(vec3(1.73,1.76,1.89)+.181*ray,col,phase);
}
vec3 city(vec2 p,float px,int layer){
    float day=step(1.,float(layer));
    float swept=progress(37.34,39.61,time);
    float moving=progress(36.86,37.817,time);
    float dawn=progress(38.11,39.22,time);
    vec2 q=p+vec2(-11.*swept,26.*swept);
    float scale=1.+.037*(1.-swept);
    vec2 st=(q/scale+vec2(960.,338.))/vec2(1920.,1281.5);
    float lod=clamp(log2(px*2.)-.18,0.,8.78);
    vec4 print=textureLod(cityPrint,st,lod);
    vec3 detail=pow(max(print.rgb,vec3(0.)),vec3(2.16));
    float horizon=progress(-711.,290.,p.y);
    float alpha=print.a*progress(-.12,-.06,st.y);
    vec3 dir=normalize(vec3(p.x*.62,p.y-463.,1581.));
    vec2 coord=vec2(.683+.000221*p.x-.087*swept,.322+.000265*p.y);
    vec3 sky=textureLod(clouds,coord,max(.0,lod-1.)).rgb;
    float light=pow(lum(sky),2.02);
    float heightLight=.72+.52*horizon;
    vec3 blue=vec3(.002,.006,.014)+steel*(.042+.73*light)*heightLight;
    blue+=vec3(.043,.079,.152)*horizon*horizon;
    vec3 clear=vec3(.263,.339,.44)*(.71+1.84*light)+warm*.061;
    clear+=vec3(.157,.193,.196)*horizon;
    vec3 shade=mix(vec3(.519,.612,.825),vec3(.857,.711,.529),sat(horizon));
    vec3 data=mix(.106*shade*detail,.563*detail*shade+.021*shade,day);
    data+=amber*(.024+.211*day)*pow(lum(detail),2.2);
    vec3 base=mix(blue,clear,day);
    base=mix(base,data,alpha);
    float distant=progress(288.,342.,p.y);
    float haze=progress(143.,312.,p.y)*(1.-progress(293.,403.,p.y));
    float outside=progress(561.,768.,abs(p.x));
    base=mix(base,vec3(.159,.212,.274)*(.221+.93*day),haze*(.211+.461*outside));
    vec2 sun=vec2(469.-531.*moving-15.*dawn,-77.-103.*moving-71.*dawn);
    sun.x+=36.*(1.-progress(37.09,37.972,time));
    float d=length(p-sun);
    float glow=.14+.811*gaussian((time-37.551)/.49)+.659*gaussian((time-38.914)/.53);
    vec3 air=amber*(.41*glow*gaussian(d/279.)+.174*gaussian(d/474.));
    base+=air*(1.-alpha*.83);
    float arc=length(p-sun)-48.;
    float approach=progress(36.83,37.877,time);
    float crescent=ink(arc,px)*(1.-ink(length(p-sun+vec2(98.,13.)*approach)-51.,px));
    base+=warm*crescent*1.096*(1.-alpha)*(1.-progress(37.814,38.472,time));
    vec2 area=(p+centre)/gate;
    float fog=progress(36.701,37.45,time);
    float flash=progress(38.218,39.22,time);
    vec2 stText=area;
    float ll=max(.0,log2(px*1.63)-.27);
    vec2 mask;
    if(layer==0){
        stText.y+=(1.-fog)*.237;
        mask=textureLod(letterA,stText,ll).rg;
    }else{
        stText.y-=(1.-flash)*.134;
        mask=textureLod(letterB,stText,ll).rg;
    }
    float etched=gaussian((mask.g-.509)*28.);
    float sweep=gaussian((p.x-.31*p.y+1758.*(time-37.683))/191.);
    float streak=gaussian((p.x-.31*p.y-1385.*(time-39.41))/141.);
    float amount=mask.r*(1.-alpha*.99)*progress(36.871,37.198,time);
    vec3 letter=mix(vec3(.923,.786,.642)+cool*.112*sweep,vec3(.003,.011,.029),day);
    letter+=warm*.7*etched*(1.-day);
    letter+=amber*(.037*day*streak+.377*(1.-day)*sweep);
    float outline=gaussian((mask.g-.472)*9.);
    base*=1.-.433*outline*(1.-day);
    base=mix(base,letter,amount);
    base+=amber*.084*glow*gaussian(d/224.);
    vec2 star=sun+vec2(48.*(1.-day)-16.,-11.);
    base+=glassFlare(turn(p-star,.168),76.)*glow*.243*(1.-alpha*.71)*(1.-amount*.91);
    float trim=progress(.67,1.32,length(p/vec2(1151.,789.)));
    return base*(1.-.49*trim);
}
vec3 brand(vec2 p,float px){
    vec2 v=p/vec2(795.,526.);
    float arc=length(v);
    float shaft=(p.x-.22*p.y-516.*(time-41.692))/564.;
    float glow=gaussian(arc-.286);
    vec3 col=midnight+steel*(.079*glow+.031*gaussian(shaft))+.006*warm*gaussian(shaft);
    float scale=.636;
    vec2 q=p/scale+vec2(834.,0.);
    vec2 iuv=q/512.+.5;
    float shine=gaussian((p.x-.23*p.y-656.*(time-41.718))/84.);
    float flash=gaussian((p.x-.23*p.y-656.*(time-41.718))/24.);
    vec2 st=(q-vec2(321.,-166.))/vec2(1616.,328.68);
    float width=px/scale;
    float a=textureLod(name,st,max(.0,log2(width*1.31)-.22)).r;
    float glint=gaussian((p.x-.19*p.y+417.*(time-42.733))/117.);
    vec3 lettering=mix(vec3(.944,.93,.913),vec3(.633,.701,.804),sat(st.y));
    lettering+=warm*.19*shine+cool*.053*glint;
    col=mix(col,lettering,a);
    float d=rectangle(q,vec2(157.))-98.5;
    if(d<112.){
        vec4 sampleIcon=textureLod(icon,iuv,max(.0,log2(width)-.168));
        float m=ink(d,width*.66);
        float light=gaussian((time-42.471)/.391);
        float s=gaussian(max(.0,d)/66.);
        vec3 paint=toLinear(sampleIcon.rgb);
        paint+=cool*(.037*shine+.018*flash);
        paint+=amber*gaussian((d+2.7)/(width+1.7))*(.063+.33*shine);
        paint+=cool*.094*gaussian((d+4.91)/(width+1.8));
        float star=length(q-vec2(-202.,-150.));
        paint+=glassFlare(q-vec2(-202.,-150.),19.7)*light*.327;
        col=mix(col,midnight,s*.39);
        col+=cool*.017*gaussian(d/43.);
        col=mix(col,paint,m);
    }
    if(spark>0&&time>41.299){
        // The glint on the dot follows the curved top edge of the glass.
        float t=progress(41.656,42.473,time);
        float speed=sin(PI*t);
        vec2 launch=vec2(345.1,-77.46);
        vec2 rest=vec2(-658.896,-95.4);
        vec2 centre=mix(launch,rest,t);
        centre.y-=112.*pow(max(.0,speed),1.01);
        vec2 delta=p-centre;
        float dist=length(delta);
        float life=progress(41.301,41.674,time)*(1.-progress(42.473,42.774,time));
        float intense=gaussian((time-42.47)/.092);
        float origin=gaussian((time-41.64)/.143);
        float light=life*(.63+.44*origin+.51*intense);
        float motion=gaussian((time-42.089)/.244);
        vec3 hue=mix(amber,cool,t);
        float size=13.+7.7*origin+14.1*intense;
        float dotSize=5.1+3.46*origin+2.*intense;
        vec3 flare=glassFlare(delta,size)*.412;
        vec3 pin=vec3(1.09,1.03,.96)*ink(dist-dotSize,px+.887);
        vec3 glint=hue*(gaussian(dist/(42.+14.*origin))*.191+gaussian(dist/222.)*.039);
        float shine=gaussian((delta.x-.223*delta.y)/(67.+81.*speed))*gaussian((delta.y-70.)/143.);
        glint+=a*hue*shine*.421;
        glint+=hue*shine*.017;
        vec3 incident=pin+glint+flare;
        if(spark==2)incident=incident*(.517+.179*origin+.423*intense);
        col+=incident*light;
    }
    return col;
}
vec3 lacquer(Surface s,Eye eye){
    float px=s.pixel;
    float seal=progress(40.943,41.674,time)*step(1.5,float(s.side));
    vec3 content=s.side==2?brand(s.print,px):city(s.print,px,s.side);
    float z=max(.0,-dot(eye.ray,s.n));
    float view=progress(.02,.91,z);
    float relief=pow(1.-z,3.);
    vec3 reflected=reflect(eye.ray,s.n);
    vec3 env=environment(reflected,2.4);
    float x=s.local.x;
    float y=s.local.y;
    float gateLight=gaussian((reflected.x-.061+.34*reflected.y)*13.);
    float band=gaussian((reflected.y+.09*reflected.x-.08)*11.);
    float flow=gaussian((s.print.x+.09*s.print.y-2277.*(time-40.64))/172.);
    float seam=1.-progress(-px*.61,.52+px*.63,s.rim);
    float edge=gaussian((s.rim-1.29)/(.38+px*.41));
    float key=gaussian((s.rim-.76)/(.42+px*.32));
    float fall=1.-progress(.0,57.,y);
    float wear=textureLod(tooth,s.print/261.,max(.0,log2(8.*px))).r;
    vec3 side=mix(vec3(.011,.013,.024),vec3(.051,.059,.074),wear);
    vec3 light=vec3(.927,.921,.935)*(.879+.151*view);
    vec3 coat=env*(.216+relief*.634)+steel*band*.043;
    coat+=warm*(.006*gateLight+.022*flow+.179*fall);
    vec3 base=content*light*(.619+.437*view);
    base+=coat*(1.-.847*seal);
    vec3 foil=side+.15*env+warm*.096*key;
    foil+=amber*(.342*key+.211*edge)*gateLight;
    float contact=seam*(1.-seal)*.692;
    base=mix(base,foil,contact);
    base+=cool*edge*(.017+.083*band+.242*fall)*(1.-seal);
    float bar=progress(1.38,1.02,abs(y-6.2));
    float bolt=gaussian((length(vec2(x,y-11.))-2.12)/.77);
    base=mix(base,side+env*.342+warm*.31*bolt,fall*(.312+.61*bar));
    return base;
}
void main(){
    vec2 screen=(uv-.5+samplingOffset/size)*gate;
    Eye eye=cinema(screen-anchor);
    float pitch=1920./(eyeLens*size.x);
    Surface face=firstHit(eye,pitch);
    float transition=progress(35.978,36.19,time);
    vec2 v=(uv-.5)*vec2(.89,1.46);
    vec3 base=midnight+steel*.112*gaussian(length(v)/.417);
    base+=warm*.026*gaussian((screen.x+.43*screen.y+56.)/586.);
    if(transition<1.)base=mix(texture(desktop,uv).rgb,base,transition);
    if(face.side>=0){
        vec3 coat=face.side==3?cap(face,eye,screen):lacquer(face,eye);
        float entry=progress(35.947,36.076,time)*face.coverage;
        if(face.side!=3)entry*=progress(36.183,36.437,time);
        base=mix(base,coat,entry);
    }
    pixel=vec4(max(vec3(0.),base),1.);
}
