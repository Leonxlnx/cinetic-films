// Camera above a painted pier. The pinholes sit in a second plane in front
// of it. Each projects a separate, inverted image of the same partially eclipsed Sun.
#include "projector-eye.glsl"
uniform int inside;
uniform sampler2D plaster;
uniform sampler2D tooth;
uniform sampler2D wear;
uniform sampler2D pattern;
uniform sampler2D aperture;
uniform int variation;
uniform float apertureTime;
float profile(vec2 q,float slope){
    float index=min(30.999,apertureTime);
    float i=floor(index);
    vec2 a=vec2(mod(i,8.),floor(i*.125));
    vec2 b=vec2(mod(i+1.,8.),floor((i+1.)*.125));
    vec2 count=vec2(8.,4.);
    vec2 delta=variation==3?vec2(0.):vec2(.116,-.094);
    vec2 st=(q+delta)*(84.25/256.)+.5;
    float lod=clamp(log2(slope*12.029),0.,4.51);
    float first=textureLod(aperture,(a+st)/count,lod).r;
    float last=textureLod(aperture,(b+st)/count,lod).r;
    float gain=variation==1?1.26+2.01*progress(9.,31.,index):.987+.528*progress(9.,31.,index);
    float stamp=mix(first,last,fract(index));
    float vista=progress(.103,.861,slope*size.x/1920.);
    if(variation==1)return stamp*gain*(1.+2.612*vista);
    if(variation==3)return stamp*(1.+.203*progress(9.,31.,index))*(1.+4.86*vista);
    if(variation==4){
        float v=stamp/(1.-progress(0.,31.,index)*.593);
        return progress(.108,.48,v)*(.986+1.73*vista);
    }
    return stamp*gain*(1.+1.91*vista);
}
uniform vec2 firstHole;
uniform vec2 lastHole;
uniform float pitch;
float sunDisc(vec2 q,float arc,float blur){
    float sun=length(q)-1.;
    vec2 shift=vec2(-.83,.56)*arc;
    float moon=length(q-shift)-1.04;
    return ink(sun,blur)*(1.-ink(moon,blur*.87));
}
float extended(vec2 q,float arc,float blur,float micro){
    vec2 shift=vec2(-.83,.56)*arc;
    float sun=length(q)-1.;
    float moon=length(q-shift)-1.04;
    float w=variation==5?.074:variation==6?.137:mix(.048,.074,progress(.18,.79,blur));
    float radius=sqrt(sq(blur)+sq(w*micro));
    float day=ink(sun,radius);
    float limb=sqrt(max(.0,1.-dot(q,q)));
    float umbra=ink(moon,radius*.98);
    float tail=ink(sun,radius*1.83)*(1.-ink(moon,radius*1.71));
    float weight=variation==6?.46:.31;
    float surface=1.+weight*(limb-.693);
    float clear=mix(day*(1.-umbra),tail,.119);
    float shade=progress(-1.,1.,dot(q,vec2(.43,-.739)));
    return clear*surface*(.947+.137*shade);
}
float seam(vec2 p,float width){
    vec2 dist=abs(fract(p)-.5);
    float v=min(dist.x,dist.y);
    return 1.-progress(.00085-width,.0015+width,v);
}
void main(){
    float t=time;
    float back=progress(.05,1.27,t);
    float rise=progress(1.69,2.38,t);
    float z=exp(mix(log(38.),log(.99),back)+rise*log(37.6)-.095*(t-.98));
    float lean=mix(.58,-.14,back)-.063*(t-1.3)+rise*.81;
    float tilt=mix(-.27,-.112,back)+.24*rise;
    float roll=mix(-.43,-.057,back)-.067*(t-1.27)-.55*rise;
    vec2 origin=mix(firstHole,centre+vec2(31.*(t-1.4),-16.),pow(back,3.8));
    origin=mix(origin,lastHole,1.-pow(1.-rise,4.1));
    float bend=progress(.03,2.35,t);
    float ratio=mix(1.12,.52,bend);
    vec2 shift=vec2(-1.5,2.4)*(t-1.23);
    origin+=shift*vec2(.55,.65);
    vec2 screen=(uv-.5)*gate;
    Eye cam=camera(screen,origin,z,lean,tilt,roll,1570.);
    if(inside!=0)cam=cinema(screen);
    vec3 surface=hit(cam,0.);
    vec2 p=surface.xy;
    vec2 texcoord=(p-vec2(722,407))/1210.;
    vec3 diff=texture(plaster,texcoord).rgb;
    vec3 b=texture(tooth,texcoord).rgb;
    float rough=texture(wear,texcoord).r;
    float reflectance=clamp(pow(.15+lum(diff)*1.12,2.2),.2,1.5);
    vec3 normal=normalize(vec3((b.rg-.5)*vec2(1.46,-1.46),-.87));
    vec3 sun=normalize(vec3(.41,-.38,-1.));
    float lighting=max(0.,dot(normal,sun));
    float toothLight=mix(.61,1.3,1.-rough);
    float key=lighting*reflectance*toothLight;
    float slope=max(length(dFdx(p)),length(dFdy(p)));
    float blur=.014+.79*slope/(pitch*.46)+.087*abs(dot(screen,vec2(.001,.00051)))*lean*lean;
    vec2 plate=p-shift*.98;
    vec2 grid=(plate-centre)/pitch;
    vec2 cell=floor(grid+.5);
    vec2 hole=centre+cell*pitch;
    vec2 q=(grid-cell)*2.22;
    float cellExposure=random12(cell+11.7);
    vec2 maskUV=hole/gate;
    float shape=textureLod(pattern,maskUV,2.9).r;
    float covered=progress(.17,.79,shape+cellExposure*.096);
    float image=variation==0?sunDisc(q,ratio,blur):
        variation>=5?extended(q,ratio,blur,.902+.223*cellExposure):profile(q,slope);
    float cut=dot(p-centre,vec2(.88,-.47));
    float sweep=-975.+1590.*progress(.43,2.067,t);
    float shadow=progress(sweep-91.,sweep+6.,cut)-progress(sweep+111.,sweep+274.,cut);
    float intensity=image*covered*(.87+.28*cellExposure)*(1.-.77*shadow);
    float scattering=ink(length(q)-1.05,.46+blur)*covered*.071;
    float spec=pow(max(0.,dot(normal,normalize(sun-cam.ray))),14.)*.24;
    // Diffuse sky fill falls away behind the vertical canopy rails.
    vec2 postUV=p/vec2(788.,612.)+vec2(.37,.56);
    float joint=seam(postUV,slope/760.);
    float edge=seam(postUV+vec2(.0017,.0024),slope/760.);
    float angle=(p.x-961.)*.77+(p.y-508.)*.58;
    float canopy=progress(304.,709.,angle)-progress(897.,964.,angle)+1.-progress(-780.,-474.,angle);
    float slab=progress(160.,243.,p.y)-progress(817.,1054.,p.y);
    float base=.011+key*.023;
    vec3 ambient=base*vec3(.39,.66,1.)*mix(.68,1.25,slab);
    ambient+=vec3(.71,.63,.49)*pow(max(0.,(p.x/1920.)),1.45)*.014;
    ambient+=vec3(1.,.51,.18)*(.021*canopy*key);
    float block=dot(p-vec2(980.,450.),vec2(.232,-.974));
    float band=progress(338.,396.,block)-progress(504.,650.,block);
    float strip=progress(-466.,-408.,block)-progress(-325.,-259.,block);
    ambient*=(1.-.83*band-.68*strip)*(1.-.53*shadow);
    vec3 light=vec3(1.,.57,.196)*(intensity*1.72+scattering*.47)*(key+spec);
    light+=vec3(1.,.22,.034)*intensity*intensity*.167;
    float fade=smooth01(1.-progress(1.99,2.41,t));
    vec3 mat=(ambient+light)*mix(.97,.16,joint)+edge*(1.-joint)*.42*(ambient+light);
    // Honey-coloured light entering around the far edge of the canopy.
    float sunstreak=dot(screen,vec2(-.24,.97))-.87*screen.x-1090.+t*118.;
    mat+=vec3(1.,.49,.18)*.069*gaussian((sunstreak-32.)/294.);
    if(inside!=0){
        float penumbra=abs(dot(vec2(-.864,-.487),p-firstHole));
        float w=81.+245.*progress(-.973,-.166,t);
        float contact=1.-progress(w*.68,w*1.07,penumbra);
        mat=mix(ambient,mat,.058+.942*contact);
        mat=mix(mat,(ambient+light)*mix(.97,.16,joint)+edge*(1.-joint)*.42*(ambient+light)
            +vec3(1.,.49,.18)*.069*gaussian((sunstreak-32.)/294.),progress(-.393,-.132,t));
    }
    pixel=vec4(mat,1.);
}

