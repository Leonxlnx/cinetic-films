// Start on the numeral, then see the perforations from the back and finally
// travel with the light to the pier. All three views share one camera track.
#include "projector-eye.glsl"
uniform sampler2D previous;
uniform int casing;
uniform sampler2D inscription;
uniform sampler2D pattern;
uniform sampler2D clouds;
uniform sampler2D tooth;
uniform sampler2D plate;
const float pitch=15.25;
const float lengthZ=1300.;
const vec3 focus=vec3(594.,540.,0.);
const vec3 sun=vec3(.41,-.38,-1.);
const vec3 foil=focus+sun*lengthZ;
const vec3 gold=vec3(1.,.51,.161);
const vec3 edgeLight=vec3(1.,.715,.462);
const vec3 blue=vec3(.191,.36,.63);
const vec3 dark=vec3(.002,.003,.008);
const float rim=1.42;
vec2 painted(vec2 xy){
    vec2 a=turn(xy,-.4982915);
    return vec2(766.,442.)+a*vec2(-1.,1.)/7.;
}
float mask(vec2 xy){
    vec2 v=painted(xy)/gate;
    return textureLod(inscription,v,0.).x;
}
vec2 skyUV(vec3 d){
    return vec2(atan(d.z,d.x)/TAU+.763,asin(clamp(d.y,-.997,.997))/PI+.493);
}
float enabled(vec2 cell){
    vec2 coord=cell*pitch;
    float legacy=textureLod(pattern,(focus.xy+coord)/gate,2.9).r;
    float blade=mask(coord);
    return progress(.17,.79,legacy+.096*random12(cell+11.7))*blade;
}
float ignition(vec2 cell){
    float k=21.93-.014*cell.x+.041*(cell.y+7.);
    return progress(k-.23,k+.14,time);
}
vec3 environment(vec3 dir,float lod){
    vec3 rgb=pow(textureLod(clouds,skyUV(dir),lod).rgb,vec3(2.2));
    return vec3(.103,.222,.422)*rgb;
}
vec3 metal(vec2 p,vec3 ray,float aa){
    float light=progress(21.54,22.17,time);
    float oblique=pow(1.-abs(ray.z),3.);
    vec2 cell=floor(p/pitch+.5);
    vec2 q=p-pitch*cell;
    float dist=length(q);
    float angle=atan(q.y,q.x);
    vec2 radial=q/max(.001,dist);
    float power=enabled(cell);
    float firing=ignition(cell);
    float hole=ink(dist-rim,aa);
    float seat=ink(dist-rim-1.11,aa);
    float collar=seat*(1.-hole);
    float bevel=progress(rim-.11,rim+.17,dist)-progress(rim+.17,rim+1.16,dist);
    float slot=gaussian((dist-rim-1.29)/(.19+aa));
    vec3 micro=texture(tooth,p/45.).rgb-.5;
    float rough=texture(plate,p/62.).r;
    float bright=noise(p*vec2(.14,19.7)+vec2(.21*micro.y,.31*micro.z));
    float coarse=noise(p*vec2(.048,2.1)+vec2(.61*micro.x,.36*micro.z));
    float line=.53+(bright-.52)*(1.-progress(.011,.063,aa))*.42
        +(coarse-.53)*(1.-progress(.08,.51,aa))*.81;
    float fillet=noise(vec2(1.6*dist,134.*angle));
    float brushed=(line-.53)*.087;
    vec3 n=normalize(vec3(micro.xy*.19+vec2(.002,brushed)-power*bevel*radial*1.35,1.));
    vec3 mirror=reflect(ray,n);
    float fade=progress(21.45,22.387,time);
    vec3 sky=environment(mirror,3.);
    vec3 lightA=normalize(vec3(-.8,.207,.19));
    vec3 lightB=normalize(vec3(.18,.059,.67));
    float a=gaussian((mirror.y-.37*mirror.x+.073)*4.12);
    float b=gaussian((mirror.x*1.14-.21*mirror.y-.042)*7.76);
    float c=gaussian((mirror.y+.17*mirror.x+.11)*15.9);
    float highlight=pow(max(0.,dot(mirror,lightA)),24.);
    float second=pow(max(0.,dot(mirror,lightB)),21.);
    vec3 dull=vec3(.009,.013,.024)+(.63+.39*rough)*sky*(.3+.64*oblique);
    dull+=blue*.057*a+gold*(.063*b+.093*c);
    dull+=vec3(.89,.67,.53)*(.29*highlight+.096*second);
    vec3 cut=gold*.09+sky+gold*(.373*a+.21*b+.67*c);
    cut+=edgeLight*(.72*highlight+.47*second+.23*fillet);
    vec3 body=mix(dull,cut,power*collar);
    body*=1.-power*slot*.56;
    body*=.977+.151*line+.091*micro.z;
    vec2 back=q+ray.xy/max(.027,-ray.z)*1.153;
    float port=ink(length(back)-rim,aa);
    float lip=ink(dist-rim-.11,aa)-hole;
    float wall=pow(abs(dot(radial,normalize(ray.xy))),1.6);
    vec3 interior=dark*.63+gold*(.19*wall+.032+.053*line);
    float hot=gaussian((dist-rim-.14)/max(.093,aa));
    vec3 air=(gold*.259+edgeLight*.372)*(1.36+.73*pow(max(0.,dot(ray,normalize(sun))),7.));
    air+=environment(ray,1.5)*.11;
    body=mix(body,mix(interior,air,port*firing),hole*power);
    body+=gold*(hot*1.29+lip*.62)*power*firing;
    body+=gold*power*gaussian(dist/(rim*2.7))*.127*firing;
    if(casing!=0){
        // A punched metal seat catches the key along just one side.
        vec2 keyDir=normalize(vec2(.794,-.458)+.321*ray.xy);
        float glancing=pow(max(.0,dot(keyDir,radial)),3.1);
        float bounce=pow(max(.0,dot(-keyDir,radial)),2.67);
        float rolled=gaussian((dist-rim-.346)/(.207+aa));
        float worn=gaussian((dist-rim-.713)/(.271+aa));
        vec3 copper=vec3(.039,.022,.014)*(1.05+fillet*.58);
        copper+=gold*(.283*glancing+.055*bounce)*rolled;
        copper+=blue*(.061+.041*highlight)*worn;
        copper+=edgeLight*(.07*glancing+.048*bounce)*fillet;
        vec3 top=mix(dull,vec3(.006,.007,.012),slot*.228*power);
        top=mix(top,copper,.942*collar*power);
        vec3 tube=vec3(.004,.006,.008)+gold*(.101*wall+.188*glancing+.032*fillet);
        tube+=edgeLight*(.037*a+.176*b)*bounce;
        vec3 cloud=environment(ray,1.38);
        float centre=gaussian(length(back)/1.02);
        vec3 inner=(air*.857+cloud*.72+edgeLight*.48*centre)*(.877+.211*glancing);
        top=mix(top,mix(tube,inner,firing*port),hole*power);
        top+=gold*power*(.091*hot+.083*lip)*firing*(.3+.66*glancing);
        top+=edgeLight*power*glancing*rolled*.327*(.21+.811*firing);
        top+=gold*power*gaussian(dist/(rim*2.28))*.086*firing;
        body=mix(body,top,casing==1?.921:1.);
    }
    vec2 uv=painted(p)/gate;
    float distance=textureLod(inscription,uv,0.).g-.5;
    float inside=ink(max(abs(uv.x-.5),abs(uv.y-.5))-.49,.012);
    distance=mix(-.51,distance,inside);
    float inked=ink(-distance,aa*.0047+.007);
    inked*=1.-progress(21.717,21.962,time)*(1.-progress(628.,662.,painted(p).x));
    vec3 pigment=vec3(.018,.009,.009);
    vec3 finish=mix(pigment,body,fade);
    vec3 field=vec3(.552,.418,.274)+vec3(.321,.19,.075)*gaussian((p.x-.11*p.y)/387.);
    field*=1.-.94*progress(21.82,22.69,time);
    field*=1.-.83*progress(22.69,23.70,time);
    finish+=edgeLight*(.189+oblique*.43)*gaussian((distance-.023)*36.)*fade;
    finish+=blue*.121*gaussian((distance-.058)*41.)*fade;
    return mix(field,finish,inked);
}
// Integrate the Gaussian section of each intersected light shaft. Stepping
// along the dominant transverse component prevents narrow shafts from aliasing
// as the camera travels through them.
vec3 beams(Eye eye,float farT,float pixelSize){
    vec2 start=eye.pos.xy-foil.xy+sun.xy*(eye.pos.z+lengthZ);
    vec2 slope=eye.ray.xy+sun.xy*eye.ray.z;
    bool swap=abs(slope.y)>abs(slope.x);
    vec2 d=swap?slope.yx:slope;
    vec2 q=swap?start.yx:start;
    float side=d.x<0.?-1.:1.;
    float first=floor(q.x/pitch+.5);
    float speed=max(.001,length(d));
    float atten=max(.037,speed);
    float power=0.;
    float edge=0.;
    float flare=0.;
    for(int i=0;i<24;i++){
        float x=first+float(i)*side;
        float estimate=(x*pitch-q.x)/(side*max(.0001,abs(d.x)));
        if(estimate>farT+pitch/speed)break;
        float y=floor((q.y+estimate*d.y)/pitch+.5);
        vec2 cell=swap?vec2(y,x):vec2(x,y);
        vec2 b=cell*pitch;
        float offset=dot(b-start,slope)/(speed*speed);
        float k=clamp(offset,0.,farT);
        float z=clamp((eye.pos.z+lengthZ+k*eye.ray.z)/lengthZ,0.,1.);
        float opening=rim*.81+5.73*z;
        float radius=opening+pixelSize*k*.72;
        vec2 v=start+k*slope-b;
        float dist=length(v);
        if(dist>radius*3.)continue;
        float actual=enabled(cell);
        float life=ignition(cell)*actual;
        float activeLen=progress(-1.,.44,offset*atten/radius)*progress(-.8,.48,(farT-offset)*atten/radius);
        float axis=exp(-abs(dist/radius)*1.31);
        float pulse=gaussian((time-23.221-.593*z)/.189);
        float strength=(.051+.047*pulse)*life*activeLen/(.58+2.6*z);
        power+=axis*strength;
        edge+=gaussian((dist-radius*.82)/(.22*radius+.18))*strength;
        flare+=gaussian(dist/(radius*.51))*strength;
    }
    float eyeGain=.48+1.45*pow(abs(dot(normalize(sun),eye.ray)),13.);
    float optical=eyeGain/(.24+atten);
    vec3 col=(gold*(power+.133*edge)+edgeLight*flare*.168)*optical;
    return col;
}
void main(){
    vec2 p=(uv-.5)*gate;
    Eye eye=cinema(p);
    vec3 ray=eye.ray;
    float front=ray.z<0.?(-lengthZ-eye.pos.z)/ray.z:1e6;
    float back=ray.z>0.?-eye.pos.z/ray.z:1e6;
    float f=min(front,back);
    float pixelSize=1920./(size.x*eyeLens);
    vec3 room=dark+blue*.029*gaussian((ray.y+.093)*2.1);
    float surface=1.-progress(1427.,2990.,f);
    if(front<back&&time<23.36)surface=progress(.045,.192,-ray.z);
    vec3 backdrop=vec3(.552,.418,.274)*(1.-.94*progress(21.82,22.69,time));
    backdrop*=1.-.83*progress(22.69,23.70,time);
    room=mix(room,backdrop,1.-progress(22.74,23.492,time));
    if(time<21.99)surface=1.;
    vec3 col=room;
    if(front<back&&surface>0.){
        vec2 point=eye.pos.xy+ray.xy*f-foil.xy;
        float aa=f*pixelSize/max(.13,-ray.z);
        aa=min(3.,aa);
        col=mix(col,metal(point,ray,aa),surface);
    }
    if(back<front&&time>23.65){
        float lock=progress(23.64,24.13,time);
        vec3 wall=texture(previous,uv).rgb;
        col=mix(col,wall,surface*lock);
    }
    float haze=progress(21.907,22.48,time)*(1.-progress(24.37,24.98,time));
    if(haze>.0)col+=beams(eye,min(2700.,f),pixelSize)*haze;
    vec3 lightDir=normalize(sun);
    float k=dot(lightDir,eyeRay);
    if(k>.34){
        vec2 at=eyeLens*vec2(dot(lightDir,eyeRight),dot(lightDir,eyeDown))/k;
        vec2 mount=eye.pos.xy-foil.xy+(eye.pos.z+lengthZ)*sun.xy;
        float capture=ink(length(mount)-rim*.98,1.414)*progress(22.901,23.109,time)*(1.-progress(23.271,23.538,time));
        float e=length(p-at);
        col+=edgeLight*gaussian(e/295.)*.087*haze;
        col+=capture*(glassFlare(p-at,147.)*.98+gold*gaussian(e/497.)*.27+edgeLight*gaussian(e/119.)*2.9);
    }
    float transition=progress(21.406,21.62,time);
    if(transition<1.)col=mix(texture(previous,uv).rgb,col,transition);
    pixel=vec4(max(col,vec3(0.)),1.);
}
