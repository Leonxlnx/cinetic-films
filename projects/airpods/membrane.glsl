// Both the folded sheet and its releasing filaments are sampled on this
// exact surface. The two stereo envelopes perturb opposite sides.
uniform vec4 gsMotion; // score clock, lift, release, drum
uniform vec3 gsLeft,gsRight;
uniform float gsThickness,gsRoll,gsPhase;
uniform vec3 gsCamber;
// Cross-wave phase controls the corrugation of the sheet. Use identical
// coordinates to anchor the brightest filaments on a refracted ridge.
float groove(float u,float lane){
    return 17.45*lane+.73*sin(8.7*u-gsMotion.x*.81)+.84*gsMotion.x;
}
float actualSplit(float u,float lane){
    float delay=.06+.24*u+.047*lane+.023*sin(lane*8.46);
    return smoothstep(delay,.78+.19*u,gsMotion.z);
}
vec3 prismatic(vec3 camera,vec3 normal,float u,float lane){
    vec3 n=normalize(normal),v=normalize(-camera);
    if(dot(n,v)<.0)n=-n;
    vec3 travel=refract(-v,n,.696);
    float edge=pow(.5+.5*cos(groove(u,lane)-.34),13.);
    float card=exp(-pow(abs((travel.y+.37*travel.x+.15)*3.2),2.));
    float w=.5+.5*cos(8.3*u+lane*.83+gsMotion.x*1.37);
    vec3 spectrum=mix(vec3(.16,.27,.87),vec3(.11,.84,.97),w);
    return spectrum*edge*(.44+.56*card);
}
vec3 membrane(float u,float lane,float side){
    float x=(u-.5)*16.84;
    float t=gsMotion.x+gsPhase*(1.-gsMotion.z);
    float raised=gsMotion.y;
    float free=gsMotion.z;
    vec3 channel=mix(gsLeft,gsRight,smoothstep(-1.3,1.3,x));
    float low=.82+.17*channel.x+.082*gsMotion.w;
    float middle=.34+.24*channel.y;
    float high=.061+.103*channel.z;
    float broad=low*sin(x*.83+t*2.09)
              +middle*sin(x*1.34-t*1.57)+high*sin(x*2.82+t);
    float tilt=gsRoll*(.91*sin(.69*x+1.93*t-.16)+.31*cos(1.11*x-1.26*t))
               *(.21+.79*raised)+.16*lane;
    float bend=1.12*lane*(1.+.12*sin(.92*x-2.02*t));
    float thickness=.047*side;
    float veil=.054*sin(lane*5.41+t*3.62+x*.83)+.013*sin(groove(u,lane));
    float y=(bend*sin(tilt)+(thickness+veil)*cos(tilt))*gsThickness;
    float z=(bend*cos(tilt)-(thickness+veil)*sin(tilt))*gsThickness;
    float floorY=-3.27*(1.-raised);
    float depth=-4.14+.72*cos(x*.61+t*.94+.38)*raised;
    float level=floorY+(broad-.19*x)*(.03+.97*raised);
    // Keep the crest behind the stem shoulder. The correction only moves
    // the whole surface normal to the road while the pair is in frame.
    float center=exp(-pow(abs((x-.29)*.61),2.));
    level+=raised*(1.-free)*dot(gsCamber,vec3(1.,-.19*x,center));
    return vec3(x,level+y,depth+z);
}
