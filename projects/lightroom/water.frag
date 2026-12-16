#version 430
#include "dusk.glsl"
#include "ripples.glsl"
in vec3 localPos;
in vec2 surface;
in vec2 source;
uniform int metal;
out vec4 color;
vec2 smallWaves(vec2 p){
    vec2 slope=vec2(0.);
    for(int j=0;j<5;j++){
        float i=float(j);
        float a=.92+i*2.152;
        float f=66.2*exp(i*.345);
        vec2 d=vec2(cos(a),sin(a));
        float phase=dot(d,p)*f-sqrt(11.6*f)*time+22.4*i;
        float strength=.00883*exp(-i*.266);
        float noise=length(vec2(dFdx(phase),dFdy(phase)));
        slope+=d*sin(phase)*strength*(1.-smoothstep(.65,3.11,noise));
    }
    return slope;
}
vec3 advection(vec2 uv,vec2 velocity){
    float cycle=time*.392;
    float f=fract(cycle+.5);
    float g=fract(cycle);
    vec2 a=uv-velocity*(f-.5);
    vec2 b=uv-velocity*(g-.5);
    return mix(texture(original,a).rgb,texture(original,b).rgb,abs(2.*f-1.));
}
vec3 liquidShoulder(float sd,float strength,vec2 uv,vec2 slope){
    // Chain rule from the distance field and water coordinates into a smooth
    // world-space slope. A near-vertical bevel should survive a subpixel move.
    vec2 dx=dFdx(surface),dy=dFdy(surface);
    float area=dx.x*dy.y-dy.x*dx.y;
    vec2 dsd=vec2(dFdx(sd),dFdy(sd));
    vec2 gradient=vec2(dy.y*dsd.x-dx.y*dsd.y,-dy.x*dsd.x+dx.x*dsd.y);
    gradient/=sign(area)*max(abs(area),1.e-10)+1.e-15;
    if(polish>=4){
        // A wide, symmetric sample follows the wall without inheriting the
        // roughness of individual SDF texels. Project the gradient through
        // the actual camera rather than the triangle covering this pixel.
        vec2 delta=5.1/vec2(2560.,1440.);
        float ux=distanceToInk(uv+vec2(delta.x,.0),1.2)-distanceToInk(uv-vec2(delta.x,.0),1.2);
        float uy=distanceToInk(uv+vec2(.0,delta.y),1.2)-distanceToInk(uv-vec2(.0,delta.y),1.2);
        vec2 tangent=vec2(ux,uy)/(.0+2.*delta);
        vec3 local=transpose(startLens)*vec3(surface.x,1.,surface.y);
        vec2 scale=focal*tangent/(canvas.z*aspect*local.z);
        vec3 normal=startLens*vec3(scale,-dot(scale,local.xy)/local.z);
        gradient=normal.xz;
    }
    float row=design==1?float(uv.x>.494):float(uv.y>.677);
    float d=clamp((sd+.01)/.019,.0,1.);
    float sm=d*d*(3.-2.*d);
    float ds=6.*d*(1.-d)/.019;
    float lift=strength*mix(.044,.018,row)*(.86+.069/sqrt(max(.002,sm)))*ds;
    vec2 top=slope*(1.-.91*sm*strength)+lift*gradient;
    return normalize(vec3(-top.x,-1.,-top.y));
}
vec3 filteredSky(vec2 p,float width){
    // Integrate over the projected footprint of a pixel along the outgoing
    // reflection. An isotropic blur loses the small horizontal variations.
    vec2 sx=dFdx(p),sy=dFdy(p);
    vec2 major=dot(sx,sx)>dot(sy,sy)?sx:sy;
    float minor=min(length(sx),length(sy));
    vec2 size=vec2(4096.,2304.);
    float distance=length(major*size);
    float level=log2(max(2.48,max(distance*.317,minor*3022.)));
    level=min(7.21,level+.318);
    vec3 c=aerial(p,level);
    vec3 near=aerial(p+.236*major,level)+aerial(p-.236*major,level);
    vec3 far=aerial(p+.471*major,level)+aerial(p-.471*major,level);
    return c*.322+near*.225+far*.114;
}
void main(){
    vec3 mask=texture(banks,source).rgb;
    if(mask.g<.002)discard;
    vec2 q=plateAt(surface);
    float sd=texture(numeral,q).r/2560.;
    float pixels=sd/max(fwidth(sd),.000124);
    if(polish>=4){
        float footprint=.793*length(fwidth(q)*aspect);
        float range=clamp(fwidth(sd),.607*footprint,1.34*footprint);
        pixels=sd/max(.00017,range);
    }
    float face=smoothstep(-.55,.55,pixels);
    float activation=rise(q);
    float ink=face*activation;
    float downstroke=exp(-abs(sd)*178.)*activation;
    vec3 eye=normalize(localPos-origin);
    vec3 wave=waves(surface);
    if(polish>0)wave=filteredWaves(surface,dFdx(surface),dFdy(surface));
    vec2 tide=impulse(surface);
    vec2 slope=wave.yz+tide.y*vec2(.33+.0852*cos(2.13*(surface.x-.73)),1.);
    float dist=length(surface);
    float smoothness=height*(1.-smoothstep(8.,34.,dist));
    slope+=smallWaves(surface)*.684;
    if(polish==1)slope*=.834;
    if(polish>=2)slope*=.912;
    float lobes=1.-.79*smoothstep(-.006,.009,sd)*activation;
    vec3 n=normalize(vec3(-slope.x*smoothness*lobes,-1.,-slope.y*smoothness*lobes));
    vec3 relief=normalize(cross(dFdy(localPos),dFdx(localPos)));
    if(relief.y>.0)relief=-relief;
    float bevel=bell(sd,.0078)*activation;
    if(polish>=3)relief=liquidShoulder(sd,activation,q,slope*smoothness);
    n=normalize(mix(n,relief,(polish>3?.873:.72)*bevel));
    vec3 reflection=reflect(eye,n);
    float fresnel=pow(max(.0,1.-abs(dot(eye,n))),4.8);
    vec2 mirror=capture(reflection);
    float fallback=mirror.y;
    mirror.y=min(.413,mirror.y);
    vec2 flow=texture(current,source).rg;
    float edge=smoothstep(.51,.89,texture(edges,source).r);
    float foam=smoothstep(.631,.93,source.y)*(1.-smoothstep(.28,.65,source.x));
    vec2 velocity=energy*edge*flow*vec2(.031,.046)*foam;
    vec2 uv=source+.011*n.xz*energy*edge;
    vec3 base=advection(uv,velocity);
    vec3 hidden=texture(concealed,source).rgb;
    base=mix(hidden,base,smoothstep(.02,.93,mask.r));
    vec3 originalColor=light(base);
    float blur=max(.0,.63+log2(4096.*field.z/res.x));
    float divergence=length(fwidth(mirror)*vec2(4096.,2304.));
    blur=max(blur,clamp(log2(1.+divergence)*.73,.0,6.83));
    vec3 reflected=aerial(mirror,blur);
    if(polish==1)reflected=aerial(mirror,max(1.49,min(7.16,log2(1.+divergence)*.939)));
    if(polish>=2)reflected=filteredSky(mirror,blur);
    reflected*=vec3(.75,.847,.971);
    vec3 deep=vec3(.0051,.0182,.046);
    vec3 lake=reflected*(.26+.66*fresnel)+deep*(.93-.65*fresnel);
    float reflectionWeight=smoothness*(.53+.22*fresnel)*(1.-.68*foam);
    if(polish>0)reflectionWeight*=1.-.127*smoothstep(.08,.35,smoothness);
    vec3 c=mix(originalColor,lake,reflectionWeight);
    vec3 cold=mix(vec3(.096,.19,.39),vec3(.255,.472,.79),fresnel);
    float negative=clamp(colorWash,.0,1.);
    c*=mix(vec3(1.),cold,negative);
    float shade=exp(-max(.0,-sd)*91.)*(1.-face)*activation;
    c*=1.-.39*shade;
    if(activation>.0){
        float rim=exp(-abs(pixels)*1.14);
        vec3 dye=pow(max(vec3(.011),vec3(1.02,1.18,1.37)-reflected.bgr),vec3(1.4));
        vec3 frosted=vec3(.32,.44,.58)+.36*dye;
        vec3 glass=reflected*1.17+vec3(.001,.043,.12);
        vec3 enamel=mix(frosted,glass,smoothstep(.47,1.,fresnel)*.5);
        if(metal==1)enamel=mix(dye*.61,glass,.34);
        if(metal==2)enamel=mix(vec3(.002,.003,.022),reflected*.14,.4);
        float glossy=pow(max(.0,1.-abs(dot(eye,n))),6.);
        vec3 line=vec3(.012,.098,.271)+glossy*vec3(.89,.73,.54);
        float edgeTime=bell(activation-.33,.29);
        float track=bell(q.x+.12*q.y+.41-1.12*mod(time,6.8),.032);
        if(polish>=4){
            float side=bell(sd-.0037,.00356);
            float vein=bell(sd-.0103,.0052);
            float glaze=1.-.769*bell(sd-.00331,.0027);
            float seam=abs(dot(eye,n));
            float glance=smoothstep(.0,.066,seam);
            float top=bell(q.y-.49,.43);
            vec3 caustic=mix(vec3(.132,.411,.814),vec3(.923,.891,.646),glance);
            vec3 farBlue=vec3(.012,.107,.223)+reflected*vec3(.514,.629,.826);
            vec3 body=vec3(.328,.585,.826)+.212*(1.-top)+.28*farBlue;
            vec3 skyBody=vec3(.683,.842,.993)+.23*farBlue;
            float core=bell(sd-.034,.023);
            float upper=bell(q.y-.212,.147);
            float billow=.5+.5*cos(q.x*13.7-q.y*11.05+time*2.073);
            if(polish==4){
                enamel=mix(enamel,body,.312);
                enamel=mix(enamel,farBlue,.42*side*(.42+.58*glance));
                enamel+=.072*caustic*vein;
                rim=exp(-abs(pixels)*1.11);
            }else{
                float silver=.54+.17*billow+.19*upper-.29*core;
                enamel=mix(body,skyBody,silver);
                enamel=mix(enamel,farBlue,.73*side*(.39+.61*glance));
                enamel+=.229*caustic*vein*(.57+.43*billow);
                rim=exp(-abs(pixels)*.941);
                line=vec3(.008,.065,.222)+glossy*vec3(.647,.589,.413);
            }
        }
        c=mix(c,enamel,ink);
        c+=line*downstroke*.44;
        c+=rim*activation*(vec3(.41,.57,.79)+track*vec3(1.27,1.28,1.12));
        c+=vec3(.31,.581,.92)*track*ink;
        c+=edgeTime*vec3(.446,.871,.948)*ink;
    }
    float streak=bell(mirror.x-.7,.127)*bell(mirror.y-.207,.026);
    c+=vec3(1.14,.568,.33)*streak*smoothness*.098;
    c=revealLake(c,source);
    color=vec4(c,mask.g);
}
