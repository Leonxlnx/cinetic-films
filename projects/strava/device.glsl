uniform mat3 turn;
uniform vec3 anchor;
uniform vec2 focus;
uniform float zScale;
uniform float focal;
uniform sampler2D screen,exterior,film,previous,undressed,watermark,numerals;
uniform float pull;
uniform float touch,mode,playback,opening,clockTime,appZoom,expand,badge,dotMix;
uniform vec2 slide;
uniform vec3 frameCrop;
uniform float mapTouch;
uniform vec4 cardBounds,cardRect;
uniform vec2 cardPoint;
uniform vec2 target;
uniform vec2 resolution;
#ifdef BODY
in vec3 xyz;
in vec3 norm;
in float material;
out vec3 localPos,worldNormal,cameraRay;
out float matID;
void main(){
    vec3 cam=turn*(xyz-anchor)*zScale;
    vec2 delta=(focus-vec2(960.,540.))*(focal-cam.z)+cam.xy*focal;
    gl_Position=vec4(delta/vec2(960.,-540.),focal-cam.z-40.,focal-cam.z);
    localPos=xyz;
    worldNormal=turn*norm;
    cameraRay=vec3((focus-vec2(960.,540.))*((focal-cam.z)/focal)+cam.xy,cam.z-focal);
    matID=material;
}
#endif
#ifdef FINISH
in vec3 localPos,worldNormal,cameraRay;
in float matID;
out vec4 outPixel;
float gauss(float q,float s){return exp(-q*q/s/s);}
float boxsd(vec2 p,vec2 span,float r){
    vec2 q=abs(p)-span+r;return min(max(q.x,q.y),0.)+length(max(q,0.))-r;
}
float grain(vec2 p){return fract(sin(dot(p,vec2(13.13,77.57)))*184.32);}
vec3 lacquer(vec3 ray,vec3 N){
    vec3 U=reflect(ray,N);
    float h=.14+U.y+.09*U.x;
    vec3 environment=textureLod(exterior,vec2(.5,.4)+.43*U.xy,2.4).rgb;
    float sun=gauss(h-.2,.093)*gauss(U.x-.3,.64);
    vec3 diffuse=environment*.28+vec3(.11,.12,.134);
    vec3 spec=vec3(.99,.88,.69)*sun+.53*gauss(h+.38,.032)+.7*gauss(h-.62,.037);
    return diffuse+spec;
}
void main(){
    vec3 N=normalize(worldNormal);
    vec3 viewRay=normalize(cameraRay);
    vec3 refl=reflect(viewRay,N);
    vec3 env=lacquer(viewRay,N);
    vec2 pos=localPos.xy;
    vec2 centred=pos-vec2(200.,432.);
    float d=boxsd(centred,vec2(200.,432.),47.);
    float aa=max(fwidth(d),.001)*.61;
    vec3 metal=env*.48+vec3(.04,.05,.06);
    metal+=vec3(.05)*grain(floor(pos*6.+localPos.z));
    float spec=pow(1.-max(0.,dot(-viewRay,N)),3.3);
    vec3 surface=metal+.16*spec;
    if(matID<1.6){
        float band=gauss(d-5.8,.22);
        surface=vec3(.012,.017,.024)+.087*env+spec*.092+band*.062;
        vec2 uv=pos/vec2(400.,864.);
        float rad=length(pos-target);
        float inner=smoothstep(.03,.25,touch)*(1.-smoothstep(.42,.82,touch));
        vec2 screenUV=uv;
        if(mode<.5){
            screenUV=(pos-target)*(1.+.118*inner*(1.-smoothstep(19.,33.,rad)))+target;
            screenUV/=vec2(400.,864.);
        }
        vec3 panel=texture(screen,screenUV).rgb;
        if(mode>.5&&pull>.001){
            vec2 metric=(pos-vec2(0.,489.))/vec2(400.,157.);
            vec3 detail=texture(numerals,metric).rgb;
            float k=smoothstep(.00,.09,min(metric.y,1.-metric.y));
            // Focus falls away with depth from the anchored stat.
            float z=abs(cameraRay.z+focal);
            float coc=pull*(1.-exp(-.000006*z*z))*1.45;
            if(coc>.012){
                vec3 broad=vec3(.0);
                vec3 broadDetail=vec3(.0);
                vec2 theta=vec2(1.,0.);
                for(int i=1;i<=9;i++){
                    vec2 offset=coc*theta*sqrt(float(i)/9.);
                    broad+=textureLod(screen,screenUV+offset/vec2(400.,864.),coc*.71).rgb;
                    broadDetail+=textureLod(numerals,metric+offset/vec2(400.,157.),min(3.,coc*2.7)).rgb;
                    theta=mat2(-.73737,.67549,-.67549,-.73737)*theta;
                }
                panel=mix(panel,broad/9.,smoothstep(.0,.45,coc));
                detail=mix(detail,broadDetail/9.,smoothstep(.0,.36,coc));
            }
            panel=mix(panel,detail,k*pull);
        }
        if(expand<1. || (mapTouch>.0 && mapTouch<1.)) {
            float openMap=mode>.5?.0:expand;
            float down=smoothstep(.01,.17,mapTouch)*(1.-smoothstep(.26,.67,mapTouch));
            vec2 inset=vec2(4.24,3.32)*down;
            vec2 lo=mix(cardRect.xy+inset,vec2(0.,0.),openMap);
            vec2 hi=mix(cardRect.xy+cardRect.zw-inset,vec2(400.,802.),openMap);
            vec2 regionUV=(pos-lo)/(hi-lo);
            vec2 srcLo=mix(cardBounds.xy,vec2(.0),openMap);
            vec2 srcHi=mix(cardBounds.zw,vec2(1.),openMap);
            vec3 moving=texture(undressed,mix(srcLo,srcHi,regionUV)).rgb;
            float radiusMap=boxsd(pos-.5*(lo+hi),.5*(hi-lo),9.*(1.-openMap));
            vec3 back=texture(previous,uv).rgb;
            float base=boxsd(pos-(cardRect.xy+cardRect.zw*.5),cardRect.zw*.5+vec2(1.),9.);
            // Let the departing labels dissolve under the growing map.
            float retire=smoothstep(.002,.161,openMap);
            back=mix(back,vec3(1.),max(retire,1.-smoothstep(.0,.8,base)));
            moving=mix(moving,vec3(.08,.07,.07),.073*down);
            vec2 mapPin=mix(lo,hi,(cardPoint-srcLo)/(srcHi-srcLo));
            float contact=length(pos-mapPin);
            float wave=contact-mix(15.,58.,mapTouch);
            float pulse=sin(min(1.,mapTouch)*3.141592);
            moving=mix(moving,vec3(.07,.08,.09),gauss(wave+.48,2.4)*pulse*.32);
            moving=mix(moving,vec3(1.),gauss(wave,1.11)*pulse*.95);
            panel=mix(back,moving,1.-smoothstep(-.41,.41,radiusMap));
            panel=mix(panel,texture(screen,uv).rgb,smoothstep(.86,1.,openMap));
        }
        if(mode<.5){
            float ring=gauss(rad-(19.+56.*touch),1.11);
            float pulse=sin(min(1.,touch)*3.141592);
            panel=mix(panel,vec3(.37,.14,.08),.17*inner*(1.-smoothstep(12.,22.,rad)));
            panel=mix(panel,vec3(1.),(ring*.9+.29*(1.-smoothstep(14.+44.*touch,20.+47.*touch,rad)))*pulse);
        }
        vec2 skyUV=(centred+slide)/vec2(1536.,-864.)*appZoom;
        vec3 bird=texture(film,.5+(skyUV-frameCrop.xy)*frameCrop.z).rgb;
        // The moving marker now lives in the same 3D projection on both sides of the glass.
        // Shade the crest behind the white playback wordmark.
        bird*=1.-.26*(1.-smoothstep(8.,113.,pos.y))*badge;
        vec2 logoUV=(pos-vec2(200.,31.))/vec2(106.,20.76)+.5;
        float onLogo=texture(watermark,logoUV).r;
        if(all(lessThan(abs(logoUV-.5),vec2(.5))))bird=mix(bird,vec3(1.),onLogo*badge);
        float disc=length(pos-target);
        float cover=smoothstep(disc-1.6,disc+1.6,opening*1024.-2.);
        panel=mix(panel,bird,cover);
        surface=mix(surface,panel,1.-smoothstep(-aa,aa,d));
        // Flat polished face with a single soft reflection and a hard bevel grain.
        float rake=.19*centred.x+centred.y+.15*viewRay.x*320.+refl.y*465.;
        float glint=.102*gauss(rake+280.,87.)+.055*gauss(rake-267.,42.);
        surface=mix(surface,vec3(.98,.967,.94),glint);
        surface+=vec3(.066,.068,.078)*pow(1.-abs(viewRay.z),2.);
        surface+=.012*env;
        if(dotMix<1.&&opening>.99)surface=mix(surface,bird,(1.-dotMix)*(1.-smoothstep(-aa,aa,d)));
    }else{
        surface*=mix(.5,1.,smoothstep(1.6,2.,matID));
        surface+=vec3(.35)*gauss(localPos.z+3.,.28);
        surface*=1.-.7*gauss(localPos.z+33.2,.35);
        surface*=1.-.65*gauss(localPos.z+5.7,.26);
        surface*=1.-.37*(1.-smoothstep(.83,1.3,abs(abs(centred.y)-315.)));
    }
    outPixel=vec4(surface,1.);
}
#endif
#ifdef QUAD
out vec2 uv;
void main(){
    uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(uv*2.-1.,0.,1.);
}
#endif
#ifdef BACK
in vec2 uv;
out vec4 outPixel;
void main(){
    vec2 p=uv-.5;
    float noise=fract(sin(dot(floor(gl_FragCoord.xy),vec2(71.78,74.9)))*1469.5);
    vec2 xy=vec2(uv.x,1.-uv.y);
    xy=(xy-.5)*.81+.5+vec2(.046*sin(clockTime*.67),.038*cos(clockTime*.27));
    vec3 col=textureLod(exterior,xy,4.35).rgb;
    float warm=pow(max(0.,uv.y*.76+.24*uv.x),3.);
    col=mix(col*vec3(.45,.55,.68),vec3(.99,.6,.35),warm*.9);
    col=mix(col,vec3(.016,.029,.045),min(1.,dot(p,p)*.93));
    col+=.017*(noise-.5);
    outPixel=vec4(col,1.);
}
#endif
