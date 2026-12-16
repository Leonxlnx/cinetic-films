// The Dallas white-light observation is tracked into an optical extension.
// The black disc remains attached to one letter position all the way out.
uniform sampler2D diskA;
uniform sampler2D diskB;
uniform sampler2D plume;
uniform sampler2D letters;
uniform vec3 fitA;
uniform vec3 fitB;
uniform vec3 letterO;
uniform float fraction;
uniform float relief;
uniform float bloom;
vec3 cameraRecord(vec2 q){
    vec2 ua=(fitA.xy+q*fitA.z+.5)/vec2(688.);
    vec2 ub=(fitB.xy+q*fitB.z+.5)/vec2(688.);
    vec3 img=mix(texture(diskA,ua).rgb,texture(diskB,ub).rgb,fraction);
    float bounds=max(abs(q.x),abs(q.y));
    return sat((img-vec3(.028))/.972)*(1.-progress(1.54,1.996,bounds));
}
vec3 wrack(vec2 p,float r,float theta,float t){
    // A logarithmic polar texture holds two coronal layers and a loop system.
    float height=max(0.,r-1.);
    float drift=min(height,2.)*(t-5.1)*.00058;
    float plumes=.18*sin(5.*theta+.83)+.115*sin(8.*theta+.41)+.073*cos(3.*theta+1.94);
    float fieldBend=(plumes+.093*cos(theta))*height/(1.14+height);
    vec2 co=vec2(theta/TAU+.5+.128*fieldBend,height/2.8);
    float rangeWeight=.37+.49*sq(cos(3.*theta+fieldBend*4.1-.14))+.42*sq(sin(5.*theta+.44));
    vec2 dx=vec2(1./4096.,0.);
    vec2 dh=vec2(0.,1./592.);
    vec3 v=textureGrad(plume,co+vec2(drift,-drift*.24),dx,dh).rgb;
    float c=textureGrad(plume,co-vec2(drift,drift*.14),dx,dh).g;
    v=(exp(vec3(v.r,c,v.b)*1.782)-1.);
    float inner=progress(.91,1.14,r);
    vec3 density=vec3(.48,.69,1.)*(v.r*.78+v.g*.63)+vec3(.84,.72,.69)*v.b*.16;
    return density*inner*(1.-progress(2.84,3.8,r))*rangeWeight;
}
vec3 atmosphere(vec2 p,vec2 q,float r){
    float align=exp(-abs(q.y)*1.67);
    float axis=exp(-.4*abs(q.x));
    vec3 dark=vec3(.00135,.00294,.00631);
    dark+=vec3(.004,.012,.029)*align*axis;
    dark+=vec3(.005,.007,.013)*max(0.,p.y/1080.);
    return dark;
}
vec3 chrome(vec2 p,vec3 under,vec2 q,float r,float t,float zoom){
    float close=progress(4.62,5.51,t);
    float intro=progress(4.34,5.28,t);
    // Each face aligns with the disc on a different easing curve.
    float order=p.x<letterO.x ? 0. : p.x<1353.? .062 : p.x<1650.? .113 : .162;
    float k=settle(4.46+order,5.65+order,t,3.8);
    vec2 focus=letterO.xy;
    vec2 centered=p-focus;
    float theta=.051*(1.-k);
    vec2 local=turn(centered,theta)*vec2(1.-.265*(1.-k),1.+.113*(1.-k))+focus;
    local.y+=mix(31.,-23.,step(letterO.x,p.x))*(1.-k);
    vec2 coord=local/gate;
    if(min(min(coord.x,coord.y),min(1.-coord.x,1.-coord.y))<-.35)return under;
    vec2 plate=texture(letters,coord,-.24).rg;
    float sdf=(plate.g*255.-128.)/(3.7*1.5);
    float side=(1.-k)*12.+2.;
    vec2 slide=normalize(centered+vec2(1.e-4))*side;
    float behind=texture(letters,(local-slide)/gate).r;
    float bevel=gaussian((sdf-.43)/(1.46+1./zoom));
    float face=plate.r;
    float shadow=behind*(1.-face);
    vec2 D=vec2(.72)/gate;
    vec2 slope=vec2(texture(letters,coord+vec2(D.x,0)).g-texture(letters,coord-vec2(D.x,0)).g,
                    texture(letters,coord+vec2(0,D.y)).g-texture(letters,coord-vec2(0,D.y)).g);
    float glint=dot(slope*25.,centered/max(1.,length(centered)));
    float ray=lum(under);
    float dist=length(centered)/letterO.z;
    float settleLight=progress(4.83,5.82,t);
    float wave=(dist-(1.26+(t-4.78)*3.54))*.76;
    float spread=exp(-max(0.,dist-1.)*.64);
    float tracing=1.-progress(.01,.84,wave);
    float front=gaussian(wave*2.9);
    vec3 edge=vec3(.58,.8,1.)*(.44*spread+.47*max(0.,glint)+.59*front);
    edge+=vec3(1.,.51,.19)*bloom*(.48+.38*glint);
    vec3 cool=vec3(.65,.801,.965);
    vec3 faceLight=mix(vec3(.94,.766,.63),cool,sat(.16+.48*progress(4.8,5.66,t)+q.y*.16));
    float turnOn=.052+.69*tracing+.37*settleLight;
    float level=turnOn*(.23+1.23*spread+.16*progress(1.,-1.,q.y))+.89*front;
    if(look==2)level*=.47;
    vec3 lit=faceLight*level+edge*bevel*1.8;
    float facing=progress(4.59+order,5.03+order,t);
    if(look>=4){
        // A broad lunar penumbra first shadows the letter faces. The light
        // still skims the bevel for an instant before the sky takes them.
        float travel=progress(6.08,7.53,t);
        float sweep=1.65-5.01*travel;
        float offset=length(centered*vec2(.004,.00391)+vec2(.23,-.14));
        float alt=sweep+offset*.72+.00049*centered.x;
        float faceDay=progress(.67,1.58,alt);
        float edgeDay=progress(.31,1.12,alt)*(1.-progress(7.19,7.48,t));
        float grazing=gaussian((alt-.93)*3.66);
        float kshadow=.0;
        for(int i=1;i<=7;++i){
            float f=float(i)/7.;
            vec2 sc=(local-centered*f*.307)/gate;
            kshadow+=textureLod(letters,sc,1.87+f*3.03).r/7.;
        }
        float reach=sat(kshadow*1.77)*progress(4.58,5.35,t)*edgeDay*(1.-progress(1.67,4.35,dist));
        under*=1.-reach*.64;
        lit=mix(under*.29+vec3(.0013,.0021,.0032),lit,faceDay);
        lit+=bevel*edgeDay*(vec3(.53,.71,1.)*.22+vec3(1.,.52,.23)*grazing*1.32)*(.35+max(0.,glint));
        facing*=edgeDay;
    }
    vec3 col=mix(under,edge*(.16+.2*front)+vec3(.006,.008,.015),shadow*facing);
    col=mix(col,lit,face*facing);
    return col;
}
void main(){
    float t=time;
    float retreat=settle(4.234,5.92,t,3.34);
    float zoom=exp(mix(log(5.62),log(1.03),retreat))*(1.-.038*(t-5.81));
    vec2 aim=mix(letterO.xy+vec2(91.,-6.),centre,progress(4.31,5.72,t));
    if(look>=4){
        float open=progress(6.08,7.946,t);
        zoom*=1.-open*.273;
        aim=mix(aim,letterO.xy+vec2(.0,11.),open);
    }
    vec2 p=turn((uv-.5)*gate,(-.213*(1.-retreat)+.004*(t-6.1)))/zoom+aim;
    vec2 q=(p-letterO.xy)/letterO.z;
    float r=length(q);
    float a=atan(q.y,q.x);
    vec3 film=cameraRecord(q);
    vec3 halo=wrack(p,r,a,t);
    float contrast=progress(4.28,5.43,t);
    float limb=progress(.993,1.013,r);
    vec3 optics=pow(film,vec3(1.84))*mix(2.28,1.42,contrast);
    optics*=mix(vec3(1.35,.90,.63),vec3(.93,1.,1.24),contrast);
    float plasma=max(0.,film.r-film.g-.036);
    optics+=vec3(3.96,.14,.023)*plasma;
    float envelope=exp(-abs(r-1.)*7.);
    float fine=gaussian((r-1.009)/.012);
    vec3 dark=atmosphere(p,q,r);
    vec3 deep=vec3(.00055,.00094,.00137)+vec3(.002,.003,.006)*pow(min(r,1.),12.);
    vec3 background=mix(deep,dark,limb);
    vec3 rays=halo*(.31*relief)+vec3(.65,.84,1.)*envelope*.26;
    rays+=vec3(.91,.84,.83)*fine*.84;
    vec3 rgb=background+optics+rays*limb;
    vec2 offset=(q-vec2(.978,.15));
    rgb+=glassFlare(offset,.54)*bloom*1.65;
    rgb+=vec3(1.,.415,.14)*bloom*.39*gaussian(length(offset)*.85);
    rgb=chrome(p,rgb,q,r,t,zoom);
    pixel=vec4(rgb,1.);
}

