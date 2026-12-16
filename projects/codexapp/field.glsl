out vec4 outPixel;
void main(){
    vec2 xy=plane(gl_FragCoord.xy);
    if(clipDistance(xy)>0.)discard;
    if(pos.w==6.&&crop.z<1919.99){
        float c=(crop.z-crop.x)*.019;
        vec2 corner=max(vec2(.0),xy-crop.zw+c);
        if(dot(corner,corner)>c*c)discard;
    }
    vec2 uv=xy/vec2(1920.,1080.);
    vec2 p=(xy-pos.xy)/pos.z;
    vec2 sp=ortho(vec3(p,-.32)).xy;
    vec2 cast1=textureLod(castMap,sp,3.14).rg;
    vec2 cast2=textureLod(castMap,sp,5.25).rg;
    float obsc=.188*cast1.y+.273*cast2.y;
    float bloom=bell(length(p-.29*sun())/.88);
    vec3 base=mix(rgb(vec3(.972,.98,.997)),rgb(vec3(.904,.94,.998)),uv.y*.64+.2*uv.x);
    vec3 shadow=vec3(.318,.614,1.)*bloom;
    base=mix(base,shadow,(.23*bloom+.016*cast2.g)*sat(act.x));
    base*=1.-obsc*mix(.03,.54,sat(act.x));
    vec3 dusk=vec3(.004,.012,.05)+.15*vec3(.028,.116,.64)*(1.2-uv.y);
    dusk+=vec3(.025,.109,.29)*(.46*bloom+.21*cast2.g);
    dusk*=1.-.86*obsc;
    if(finish>=3){
        vec2 anchor=rot(p,opts.x);
        float shaft=bell((anchor.y-.066+.29*anchor.x)/.56)*bell((length(p)-.686)/.38);
        base=base*.943+vec3(.009,.027,.063)*shaft;
        base*=1.-obsc*.19*sat(act.x);
        base+=vec3(.138,.23,.49)*smoothstep(.15,.43,cast2.y)*shaft*sat(act.x);
        vec2 mark=sp*2.-1.;
        dusk=vec3(.0026,.0048,.017)+vec3(.009,.066,.328)*bell((mark.y-.026*mark.x+.32)/.44)*bell((length(p)-.42)/.92);
        dusk+=vec3(.023,.16,.29)*(.26*bloom+.18*cast2.g);
        dusk*=1.-.91*obsc;
        // Projected absorption and a soft focus ridge in the transmitted key.
        // Derivatives of a cubic B-spline on the interior of caster mip 4
        // use two bilinear pairs per row to stay continuous under motion.
        if(act.x>.0001 && dot(p,p)<4.4) {
            vec2 grid=vec2(textureSize(castMap,4));
            vec2 st=sp*grid-.5, t=fract(st);
            vec2 row=floor(st)-.5;
            vec2 t2=t*t,t3=t2*t;
            vec2 b0=1.-3.*t+3.*t2-t3;
            vec2 b1=4.-6.*t2+3.*t3;
            vec2 b2=1.+3.*t+3.*t2-3.*t3;
            vec2 b3=t3;
            vec2 da=1.-2.*t+t2,db=4.*t-3.*t2;
            vec2 dc=1.+2.*t-3.*t2,dd=t2;
            vec2 a=(row+b1/(b0+b1))/grid;
            vec2 b=(row+2.+b3/(b2+b3))/grid;
            vec2 c=(row+db/(da+db))/grid;
            vec2 d=(row+2.+dd/(dc+dd))/grid;
            float ax=textureLod(castMap,vec2(c.x,a.y),4.).y;
            float bx=textureLod(castMap,vec2(d.x,a.y),4.).y;
            float cx=textureLod(castMap,vec2(c.x,b.y),4.).y;
            float dx=textureLod(castMap,vec2(d.x,b.y),4.).y;
            float ay=textureLod(castMap,vec2(a.x,c.y),4.).y;
            float by=textureLod(castMap,vec2(a.x,d.y),4.).y;
            float cy=textureLod(castMap,vec2(b.x,c.y),4.).y;
            float dy=textureLod(castMap,vec2(b.x,d.y),4.).y;
            vec2 g=mix(vec2(bx-ax,by-ay),vec2(dx-cx,dy-cy),(b2.yx+b3.yx)/6.);
            g*=.714*(da+db);
            float h=sat(.5+(cast2.r-.5*cast2.g)*3.);
            vec2 sampleAt=sp-g*(.014+.021*h);
            vec2 caustic=textureLod(castMap,sampleAt,3.27).rg;
            float energy=bell((caustic.g-.54)/.412)*dot(g,g);
            float outline=sat(cast1.y-.92*cast2.y);
            float k=sat(act.x)*(1.-smoothstep(3.9,4.4,dot(p,p)));
            vec3 tint=vec3(-.131,-.016,.138)*obsc*(.72+.54*h);
            vec3 beam=vec3(.214,.304,.372)*energy;
            float pool=.44+.39*h-.21*dot(sun(),g);
            base+=k*(tint+beam*pool+vec3(.024,.043,.103)*outline);
            dusk+=k*(vec3(.002,.021,.067)*energy*pool+vec3(.0,.004,.014)*outline);
        }
    }
    outPixel=vec4(adaptiveSky(base,dusk,opts.w),1.);
}
