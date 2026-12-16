float gaussianBand(float pos,float center,float width){
    float d=abs(fract(pos-center+.5)-.5);
    float band=max(.0004,.56*fwidth(pos));
    float response=width/sqrt(width*width+band*band);
    return response*gauss(d/sqrt(width*width+band*band))*(1.-smoothstep(.15,.43,band));
}
vec3 projected(vec2 uv,float view){
#ifndef PHYSICAL_RIBS
    if(nViews<.5)return texture(finder,uv).rgb;
#endif
    float a=clamp(view,0.,1.)*(nViews-1.);
    float see=floor(a);
    float resp=smoothstep(.424,.576,fract(a));
    vec3 c0=texture(negative,vec3(uv,see)).rgb;
    vec3 c1=texture(negative,vec3(uv,min(see+1.,nViews-1.))).rgb;
    return mix(c0,c1,resp);
}

// The angle, sub-column filtering, pigment and reflective top layer are
// shared between the physical macro surface and the finished print.
vec3 emulsion(vec3 loc,vec2 uv,float theta,float actual,vec3 env,float light,float fresnel,float grit){
    float angle=mix(theta,actual,.045);
    float view=(22.78-angle)/43.;
    float x=(loc.x+34.8)/.29;
    float dw=fwidth(x);
    float visible=1.-smoothstep(.137,.319,dw);
    float detail=1.-smoothstep(.022,.137,dw);
    float line=wave(x)*visible;
    float peak=gaussianBand(x,.5+.28*sin(.031*actual)+.06*lamp,.087)*visible;
    float edge=gaussianBand(x,0.,.065)*visible;
    float grain=smoothNoise(loc.xy*vec2(23.3,17.2));
    float slopeLift=.0016*(1.-smoothstep(.009,.051,dw));
    vec2 shift=vec2(sin(TAU*x)*slopeLift,.0);
    vec3 image=projected(uv+shift,view);
    vec3 pigment=mix(image,vec3(.951,.941,.902),.037+.012*grain);
    pigment*=.899+.089*light;
    pigment+=.009*grit+.015*line+.036*peak-.041*edge;
    pigment*=1.-.026*wave(loc.x*10.4+loc.y*12.69)*detail;
    vec3 sheen=env*(.026+.134*fresnel);
    float rake=gauss((uv.x-.48+.96*theta/43.+.18*uv.y-lamp*.42)*6.);
    return pigment+sheen+vec3(.049,.059,.073)*rake;
}
