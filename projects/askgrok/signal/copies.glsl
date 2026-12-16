#include <mail>
uniform sampler2D printed;
in vec4 axes;
flat in vec4 paintCell;
flat in vec4 layers0;
flat in vec4 optics;
flat in vec4 charge;
vec3 edition(vec2 p,int id,float aa,float level,float blur){
    float wide=1.*aa;
    vec2 q=p-vec2(.0,209.);
    float split=ss(-aa,aa,p.y-80.);
    vec3 sky=vec3(1.);
    if(split<1.)sky=skyPrint(p+vec2(.0,190.),level);
    vec3 white=vec3(.996,.996,.993);
    if(split>.0){
        if(abs(q.y)<72.&&abs(q.x)<360.){
            vec2 tile=vec2(float(id%8),float(id/8));
            vec2 pt=(.5+q*.537/vec2(400.,80.)+tile)/8.;
            vec4 field=textureLod(printed,pt,max(.0,level-1.91));
            white=baseLayer(white,field);
        }
        white=buttonMark(white,p-vec2(.0,338.),1.,aa);
        white=mix(white,vec3(.876,.88,.89),.312*ss(11.,29.,blur));
    }
    return mix(sky,white,split);
}
void main(){
    float f=frame;
    float mag=axes.w;
    float zoom=mag/axes.z;
    vec2 p=axes.xy;
    float seed=layers0.x,angle=optics.x;
    float tilt=layers0.y,group=layers0.z;
    float glare=optics.y;
    float focus=optics.z;
    float parallax=layers0.w;
    float px=1080./(size.y*zoom);
    float aa=.791*px;
    float haze=focus/zoom;
    float spread=max(aa,aa*.69+.74*haze);
    float edge=rr(p,vec2(480.,460.),36.);
    if(edge>spread)discard;
    int id=int(paintCell.y+.5);
    float ml=log2(max(.99,px*2.+1.81*haze));
    float shade=1.-angle;
    vec3 ink=vec3(.0);
    if((paintCell.z<.5&&mag>.32)||charge.w>.0)ink=flatMail(ink,p,id,aa,ml);
    else ink=edition(p,id,spread,ml,haze);
    float trace=airy(edge+1.6,1.3+aa);
    float drape=pow(max(.0,glare),11.);
    float beam=bell(p.x+.525*p.y+411.-899.*(.5+.5*optics.w),124.);
    vec3 fill=vec3(.979,.987,.998);
    ink*=1.-shade*.269*parallax;
    ink+=vec3(.021,.042,.054)*beam*parallax;
    ink+=vec3(.126,.171,.192)*drape*parallax;
    ink+=trace*vec3(.079,.079,.118)*parallax;
    ink+=.062*ice*group*ss(1.,.2,angle);
    float power=charge.x;
    float sunset=charge.y;
    float weight=charge.z;
    float bend=(p.y+110.-.00046*p.x*p.x);
    ink+=(vec3(.11,.194,.282)+vec3(.209,.321,.363)*bell(bend,109.))*power;
    vec3 nocturne=vec3(.171,.258,.334);
    fill=mix(fill,nocturne,sunset);
    ink=mix(ink,fill,.92*paintCell.w);
    if(charge.w>.0){
        ink=mix(ink,flatMail(one,p,id,aa,log2(max(.99,px*2.))),sm(.0,.68,charge.w));
    }
    else ink*=1.-.354*sunset;
    float alpha=cover(edge,spread)*paintCell.x;
    fragColor=vec4(ink,alpha);
    if(alpha<.006)discard;
}
