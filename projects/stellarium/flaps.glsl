// A flip device with a row of six independently hinged lower leaves.
// Near faces rotate toward the camera. The two sides of a card carry
// different registered parts of the old and new artwork.
#include "arrival.glsl"
uniform sampler2D printed;
uniform sampler2D plaster;
uniform sampler2D tooth;
uniform sampler2D environment;
uniform vec3 mount;
uniform vec3 rotation;
uniform int cycle;
uniform float angles[18];
const float W[7]=float[7](-946.,-689.,-551.,-196.,169.,504.,946.);
const float PITCH=540.;
const float HALF=270.;
struct Plate{
    vec2 artwork;
    vec3 surface;
    vec3 n;
    float depth;
    float facing;
    float cut;
    float shadow;
    float paint;
    float age;
    int side;
    int i;
    int j;
};
float radial(vec2 p,vec2 side,float r){return rectangle(p,side-r)-r;}
int column(float x){
    int i=0;
    for(int j=1;j<=5;j++)if(x>W[j])i=j;
    return i;
}
vec3 rotateX(vec3 p,float c,float s){return vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c);}
vec2 slab(vec3 q,vec3 r,vec3 b){
    vec3 inv=1./r;
    vec3 a=(-b-q)*inv,v=(b-q)*inv;
    vec3 low=min(a,v),high=max(a,v);
    return vec2(max(low.x,max(low.y,low.z)),min(high.x,min(high.y,high.z)));
}
Plate mechanism(Eye cam,vec2 screen,float px,vec3 key){
    vec3 point=hit(cam,0.);
    int i=column(point.x);
    int j=clamp(int(floor((point.y+270.)/PITCH))+1,0,2);
    float h=float(j-1)*PITCH;
    float middle=.5*(W[i]+W[i+1]);
    float sw=.5*(W[i+1]-W[i]);
    float y=point.y-h;
    float x=point.x-middle;
    float elev=angles[i+6*j];
    float mask=radial(vec2(x,abs(y)-135.),vec2(sw-3.1,130.9),8.);
    int layer=elev<.002?cycle-1:elev>PI-.002?cycle:y<0.?cycle:cycle-1;
    float covered=0.;
    float surface=.0;
    vec3 n=vec3(0.,0.,-1.);
    vec2 place=point.xy;
    float dist=length(point-cam.pos);
    float lit=1.;
    int ci=i,cj=j;
    float angle=elev;
    float cut=mask;
    int wall=0;
    vec2 outer=hit(cam,-275.).xy;
    vec2 rayMin=min(point.xy,outer),rayMax=max(point.xy,outer);
    for(int row=0;row<3;row++){
        float hinge=float(row-1)*PITCH;
        if(rayMin.y>hinge+274.||rayMax.y<hinge-274.)continue;
        for(int col=0;col<6;col++){
            float a=angles[col+6*row];
            if(a<.002||a>PI-.002)continue;
            float left=W[col],right=W[col+1];
            float c=cos(a),s=sin(a);
            float width=(right-left)*.5;
            float cx=.5*(right+left);
            vec3 spindle=vec3(cx,hinge,-5.7);
            vec3 delta=vec3(0.,-135.,0.);
            // Cast contact shadow on the back of the timepiece.
            if(row==j&&col==i){
                vec3 origin=rotateX(point-spindle,c,-s);
                vec3 light=rotateX(key,c,-s);
                float t=-origin.z/light.z;
                vec3 v=origin+light*t-delta;
                float shape=radial(v.xy,vec2(width-3.1,130.6),7.);
                float fade=1.-progress(0.,492.,t);
                float shade=ink(shape,1.3+max(0.,t)*.192);
                if(t>0.)lit=1.-.73*fade*shade;
            }
            if(left>rayMax.x||right<rayMin.x)continue;
            vec3 eye=rotateX(cam.pos-spindle,c,-s)-delta;
            vec3 ray=rotateX(cam.ray,c,-s);
            vec3 bounds=vec3(width-3.1,130.92,1.78);
            vec2 q=slab(eye,ray,bounds);
            if(q.x<=0.||q.x>q.y||q.x>=dist)continue;
            vec3 at=eye+q.x*ray;
            float edge=radial(at.xy,bounds.xy,7.77);
            if(edge>px*.61)continue;
            vec3 d=abs(at)-bounds;
            vec3 localN=sign(at)*step(d.yzx,d)*step(d.zxy,d);
            wall=abs(localN.z)<.1?1:0;
            n=rotateX(localN,c,s);
            float back=step(0.,ray.z);
            place=vec2(at.x+cx,hinge+(at.y-135.)*(back*2.-1.));
            dist=q.x;cut=edge;surface=1.;
            ci=col;cj=row;angle=a;
            layer=cycle-int(back);
        }
    }
    vec3 world=cam.pos+dist*cam.ray;
    return Plate(place,world,n,dist,dot(n,-cam.ray),cut,mix(lit,1.,surface),surface,angle,wall,ci,cj);
}
float atten(float x,float low,float high){return 1.-progress(low,high,x);}
float grooves(vec2 q){
    float rule=fract((q.x+.5)/8.)-.5;
    float v=.41*exp(-abs(rule)*8.);
    v+=.59*exp(-abs(fract(q.y/16.)-.37)*11.);
    return v;
}
vec3 machine(vec2 p,vec3 n,vec3 ray,float px,float frame){
    float grime=textureLod(plaster,p*.0034,max(0.,log2(px*5.7))).r;
    float tooth=.49+.67*grime;
    float comb=grooves(p*.49);
    float slit=exp(-abs(fract((p.x+.12)*.032)-.5)*15.);
    float band=sat((abs(p.y)-411.)/255.);
    float bezel=gaussian((abs(p.x)-962.)/3.2);
    float shade=gaussian((p.x-.22*p.y-376.)/400.);
    float gold=bezel*(.18+.16*shade);
    vec3 col=vec3(.002,.003,.006)*tooth;
    col+=vec3(.012,.017,.024)*(.31+.19*comb)*band*tooth;
    col+=vec3(.023,.026,.037)*(.11+.44*shade)*(.89-.8*slit);
    col+=vec3(1.,.51,.231)*gold;
    return col;
}
vec3 hardware(vec2 p,vec3 col,float px){
    vec2 q=p;
    int i=column(q.x);
    vec2 rail=vec2(min(abs(q.x-W[i]),abs(q.x-W[i+1])),abs(fract((q.y+270.)/540.)-.5)*540.);
    float head=radial(rail,vec2(14.1,7.6),3.);
    float bolt=length(rail-vec2(5.,.31));
    float line=abs(rail.y-3.);
    float rim=exp(-abs(head+.91)*.85);
    float hot=exp(-abs(rail.y-.76)/2.3);
    vec3 silver=vec3(.16,.174,.198);
    vec3 steel=vec3(.003,.004,.007)+silver*(.11+.32*hot+.45*rim);
    steel+=vec3(.112,.064,.021)*gaussian((bolt-2.7)/1.07);
    steel*=1.-.63*ink(bolt-1.6,.68*px);
    return mix(col,steel,ink(head,.84*px));
}
vec3 sheet(Plate card,vec3 ray,vec3 light,float px){
    vec2 p=card.artwork;
    vec2 uv0=(p+centre)/gate;
    float speed=max(.08,card.facing);
    float lod=clamp(log2(px*1.75/speed)-.34,0.,10.);
    // The face number follows the front or back of the active leaf.
    int n=card.j*6+card.i;
    float y=p.y-float(card.j-1)*PITCH;
    float v=angles[n];
    int imageIndex;
    if(card.paint>.5)imageIndex=y<0.?cycle-1:cycle;
    else imageIndex=v<.002?cycle-1:v>PI-.002?cycle:y<0.?cycle:cycle-1;
    float edge=ink(card.cut,px*.614);
    float rim=gaussian((card.cut+1.67)/1.92);
    vec3 base=machine(p,card.n,ray,px,0.);
    if(edge<=0.)return base;
    float rough=textureLod(plaster,p*.001187,max(0.,log2(px*2.7/speed))).r;
    vec2 toothNormal=textureLod(tooth,p*.00268,max(0.,log2(px*4.74/speed))).rg-.5;
    float toothAmt=dot(toothNormal,vec2(1.43,.97));
    float ridge=exp(-abs(mod(p.y+270.,540.)-270.)/17.);
    float contact=exp(-abs(card.cut)/15.);
    float scratch=gaussian((p.y+.15*p.x-22.*noise(vec2(p.x*.01,14.)))/.67);
    float micrograin=noise(p*.46)-.5;
    float inkSheen=.41*noise(p*vec2(.033,.98))+.59*noise(p*vec2(.014,.179));
    float gloss=rough*.23+toothAmt*.87;
    vec3 normal=normalize(card.n+vec3(toothNormal*.057,0.));
    float diffuse=max(0.,dot(normal,light));
    vec3 env=reflect(ray,normal);
    vec2 envUV=vec2(atan(env.z,env.x)/TAU+.71,asin(clamp(env.y,-.999,.999))/PI+.33);
    vec3 ambient=textureLod(environment,envUV,4.963).rgb;
    float glare=dot(light,env);
    float spec=pow(max(0.,glare),52.);
    float sheen=pow(max(0.,glare),4.);
    float blue=gaussian((env.y+.164*env.x+.28)*7.7);
    float edgeCold=gaussian((env.x-.053*env.y-.26)*12.);
    vec3 gold=vec3(1.,.69,.363);
    vec3 ice=vec3(.46,.693,1.);
    vec3 face=vec3(.0);
    float letter=0.;
    float moving=progress(1.083,1.232,time);
    float sunX=442.-1482.*(time-2.266);
    float blade=progress(-110.,265.,sunX+card.surface.x-.314*card.surface.y);
    float shade=progress(2.32,3.38,time);
    float ecl=atten(time,4.35,5.61);
    float skyLight=mix(1.,.063,shade)*blade+1.-shade;
    if(imageIndex==0){
        face=dallas(p,px/speed);
        face*=.31+.93*diffuse;
    }else{
        vec2 clipped=clamp(uv0,vec2(0.),vec2(1.));
        vec2 mark=textureLod(printed,clipped,lod).rg;
        letter=imageIndex==1?mark.r:mark.g;
        vec2 offset=vec2(.0,1.32)/gate;
        vec2 offsetMask=textureLod(printed,clipped-offset,lod).rg;
        float glyphEdge=abs(letter-(imageIndex==1?offsetMask.r:offsetMask.g));
        float scatter=.703+.238*rough+.749*toothAmt+.123*inkSheen+.068*micrograin;
        float washLight=gaussian((p.x+.33*p.y+5.-398.*(time-2.))/683.);
        float direction=progress(-.4,.74,normal.y);
        vec3 dark=vec3(.006,.011,.018)*(.49+.72*washLight+.29*normal.y);
        dark+=ice*.008*blue+gold*.003*sheen;
        dark+=vec3(.009,.014,.019)*(.61+1.12*inkSheen+.24*micrograin)*(.286+.731*blue);
        float rail=abs(p.y)-513.;
        dark+=gold*.084*gaussian(rail/2.2);
        dark*=1.-.86*progress(1.,6.,rail);
        float cover=abs(p.y-436.);
        float slotX=abs(fract(p.x/19.)-.5)*19.;
        float vent=radial(vec2(slotX,cover),vec2(2.53,28.),2.);
        float bank=progress(.0,31.,abs(p.x)-477.)*progress(944.,873.,abs(p.x));
        dark*=1.-.91*bank*ink(vent,px*.62);
        dark+=vec3(.017,.014,.012)*bank*gaussian((vent-1.42)/1.59);
        if(imageIndex==2)dark*=vec3(.53,.71,.99);
        float key=.154+1.04*diffuse*skyLight;
        vec3 paint=imageIndex==1?vec3(.876,.799,.655):vec3(.76,.863,.997);
        if(imageIndex==1&&card.j==0)paint=vec3(.911,.61,.279);
        if(imageIndex==2)key=.65+diffuse*.42+.21*washLight;
        face=mix(dark,paint*key,letter)*max(.48,scatter);
        face+=vec3(.16,.126,.069)*glyphEdge*(.44+.56*skyLight);
        face+=gold*scratch*.0041;
        face+=ambient*ambient*(.009+.021*sheen);
        float position=dot(p,vec2(.69,-.39));
        float stripe=gaussian((position+1130.-1388.*(time-1.67))/65.)*skyLight;
        face+=gold*stripe*.038*(1.-letter*.73);
    }
    face*=1.-.36*ridge-.23*contact;
    face*=card.shadow;
    float sparkle=spec*(1.008+.3*rough);
    float reflective=pow(1.-speed,3.);
    vec3 edgeLight=(.046+.141*sheen+.26*spec)*gold+ice*(.026+.12*max(0.,-normal.y));
    face+=edgeLight*rim+gold*.17*spec+ice*.07*edgeCold*reflective;
    face+=ambient*ambient*reflective*.23;
    face+=gold*.042*blue*card.paint;
    if(card.side==1)face=edgeLight*(.49+.51*diffuse);
    return mix(base,max(face,vec3(.0)),edge);
}
void main(){
    vec2 screen=(uv-.5)*gate;
    Eye cam=camera(screen,mount.xy,mount.z,rotation.x,rotation.y,rotation.z,2016.);
    vec2 p=hit(cam,0.).xy;
    float px=max(length(dFdx(p)),length(dFdy(p)));
    float open=progress(.952,1.127,time);
    vec3 color=vec3(.0);
    if(open<1.)color=dallas(p,px);
    if(open>0.){
        vec3 light=normalize(vec3(-.69+.14*(time-1.51),-.623,-.863));
        Plate plate=mechanism(cam,p,px,light);
        vec3 metal=sheet(plate,cam.ray,light,px);
        metal=hardware(p,metal,px);
        color=mix(color,metal,open);
    }
    if(time>=4.112){
        vec2 dotOffset=p-vec2(553.72,191.43);
        float r=length(dotOffset);
        float light=progress(4.17,5.25,time);
        float occlusion=progress(4.68,5.48,time);
        float area=progress(4.79,5.47,time);
        vec3 lightColor=vec3(1.,.823,.577);
        color*=1.-occlusion*.86*progress(53.,376.,r);
        color+=lightColor*light*(.67*exp(-abs(r-30.)/32.)+.21*gaussian(r/175.));
        color+=glassFlare(dotOffset,41.)*(.25*gaussian((time-4.791)*7.41)+.95*area);
        color+=vec3(.126,.127,.258)*area*gaussian(r/286.);
    }
    pixel=vec4(max(vec3(.0),color),1.);
}
