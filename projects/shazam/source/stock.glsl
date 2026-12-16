uniform sampler2D art;
uniform float progress;
uniform vec4 marks;
uniform vec4 chorus;
uniform vec4 surge;
const vec3 oil=vec3(.008,.010,.014);
const vec3 sun=vec3(1.321,.14,.037);
const vec3 cream=vec3(1.74,1.52,1.01);
const vec3 waveBlue=vec3(.006,.103,.38);
const vec3 cyan=vec3(.006,.429,.594);
// Coordinates follow the printed stock, origin at the top left.
vec3 photograph(vec2 uv){
    return texture(art,vec2(uv.x,1.-uv.y)).rgb;
}
vec3 silk(vec2 uv,vec3 photo){
    vec2 st=rotated(uv-.5,.319);
    float intensity=lum(photo);
    float reds=photo.r-1.6*max(photo.g,photo.b);
    float fruit=smoothstep(.062,.178,reds)*smoothstep(.336,.405,uv.y);
    float solar=smoothstep(.289,.638,intensity);
    vec3 surface=mix(vec3(.006,.023,.074),waveBlue,smoothstep(.04,.247,intensity));
    surface=mix(surface,cyan,smoothstep(.11,.416,intensity));
    surface=mix(surface,cream,smoothstep(.36,.79,intensity));
    float edge=.377-.095*(uv.x-.5);
    float warm=1.-smoothstep(edge-.004,edge+.004,uv.y);
    vec3 clouds=mix(vec3(.25,.019,.039),sun,smoothstep(.057,.318,intensity));
    clouds=mix(clouds,cream,smoothstep(.37,.95,intensity));
    float solarDisc=length(uv-vec2(.329,.217));
    float sunEdge=smoothstep(.104,.105,solarDisc);
    clouds=mix(cream,clouds,sunEdge);
    float glint=smoothstep(.031,.396,photo.g);
    vec3 type=mix(vec3(.89,.026,.013),vec3(2.03,.099,.009),glint);
    vec3 c=mix(mix(surface,clouds,warm),type,fruit);
    vec2 dots=st*104.;
    float rate=max(length(dFdx(dots)),length(dFdy(dots)));
    float n=texture(fields,st*3.1).r-.5;
    float ink=.183-.08*intensity;
    float hole=1.-smoothstep(ink-.08,ink+.08,length(fract(dots+.5)-.5));
    float fiber=1.-.161*(1.-smoothstep(.18,.44,rate))*hole+.11*n;
    return c*fiber;
}
vec3 printed(vec2 uv){
    vec3 tex=photograph(uv);
    vec3 pigments=silk(uv,tex);
    float x=marks.x*1.521-(.042+uv.x*.414+.823*uv.y);
    float hot=exp(-sq(x*32.));
    float line=smoothstep(-.075,.046,x);
    return mix(tex,pigments,line)+hot*vec3(1.1,.721,.381)*marks.y;
}
vec3 vinyl(vec2 p,float turn,vec3 r){
    float radius=length(p);
    vec2 direction=p/max(.0001,radius);
    float a=atan(p.y,p.x)-turn;
    float cone=dot(direction,normalize(vec2(.95,.33)+r.xy*.39));
    float beam=exp(-sq(cone*3.83));
    float slash=exp(-sq(cone*13.4));
    float shadow=pow(.5+.5*dot(direction,vec2(-.83,.56)),3.);
    vec3 light=mix(vec3(.75,.206,.113),vec3(.185,.389,.973),shadow);
    float spacing=radius*371.+.15915*a;
    float d=max(abs(dFdx(spacing)),abs(dFdy(spacing)));
    float groove=cos(spacing*6.283185);
    float ridges=sin(radius*961.+2.12*sin(radius*116.))*(1.-smoothstep(.165,.459,d*.453));
    float trail=texture(fields,vec2(cos(a),sin(a))*radius*1.2).b;
    float track=.5+.5*groove*(1.-smoothstep(.153,.461,d));
    float glint=.036+.012*ridges+.113*track+.042*trail;
    vec3 base=vec3(.011,.013,.024);
    base+=light*(beam+.876*slash)*glint+.011*track;
    float trim=abs(radius-.978);
    float first=abs(radius-.363);
    base+=vec3(.013,.029,.041)*(exp(-sq(trim*417.))+exp(-sq(first*302.)));
    base*=1.-.29*(1.-smoothstep(.0,.004,abs(radius-.608)));
    vec2 ring=rotated(p,-turn);
    if(radius<.329){
        vec2 uv=ring*vec2(1.,-1.)/.66+.5;
        base=vec3(1.16,.135,.021);
        float solar=length(uv-vec2(.427,.355));
        base=mix(base,cream,1.-smoothstep(.203,.214,solar));
        for(int i=0;i<5;i++){
            float s=float(i);
            float horizon=.47+.091*s+.042*cos(.93*s+uv.x*7.7);
            vec3 ink=mix(cyan,waveBlue,s*.236);
            base=mix(base,ink,smoothstep(horizon-.013,horizon+.013,uv.y));
        }
        float rim=exp(-sq((radius-.304)*166.));
        base*=.69+.144*track+.17*trail+.13*rim;
        base*=.061+.939*smoothstep(.016,.022,radius);
        base+=vec3(.143,.118,.074)*exp(-sq((radius-.0181)*672.));
    }
    return base;
}
