// A circular aperture in plate pixels. A low-radius prefilter followed by two
// rotated groups keeps the white mark clean as the rack crosses its contour.
vec3 frameLens(sampler2D plane,vec2 uv,float stops) {
    if(stops<.033)return textureLod(plane,uv,0.).rgb;
    float span=exp2(stops)-1.;
    float mip=log2(max(1.,1.+.361*span));
    vec2 l=span/vec2(textureSize(plane,0));
    vec3 out0=.115*textureLod(plane,uv,mip).rgb;
    vec2 axis=vec2(.920505,.390731);
    for(int i=0;i<6;i++) {
        vec2 halfStep=vec2(axis.x*.8660254-.5*axis.y,axis.x*.5+.8660254*axis.y);
        out0+=.0940*textureLod(plane,uv+axis*l*.405,mip).rgb;
        out0+=.0535*textureLod(plane,uv+halfStep*l*.841,mip+.231*smoothstep(.35,2.4,stops)).rgb;
        axis=vec2(axis.x*.5-.8660254*axis.y,axis.x*.5+.8660254*axis.y);
    }
    return out0;
}
