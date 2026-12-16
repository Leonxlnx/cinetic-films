// The cursor is an opaque foreground layer. Its white contour models a very
// narrow reflector. The reflection falls with separation from the visible face.
if(model==8 && needle.w>.0001 && turnOn>.002) {
    vec2 samplePoint=(xy-needle.xy)/max(1.,needle.z);
    if(length(samplePoint-vec2(.197,.417))<1.38){
        float gap=clamp(.613-.59*where.z,.084,1.);
        vec2 shift=gap*(vec2(.087,.217)+n.xy*.087);
        vec2 castPoint=samplePoint-shift;
        // Triangle and stem follow the vector pointer's optical footprint.
        float head=max(-castPoint.x,max((.852*castPoint.x-castPoint.y)*.754,
                         (.438*castPoint.x+castPoint.y-.694)*.913));
        vec2 base=rot(castPoint-vec2(.317,.602),-1.11);
        float stem=max(abs(base.x)-.227,abs(base.y)-.077);
        float distanceToArrow=min(head,stem);
        float blur=.051+.131*gap;
        float coverage=1.-smoothstep(-blur,blur,distanceToArrow);
        float edgeLight=bell((distanceToArrow-.06)/blur)*bell((r.x-.44*r.y-.11)/.328);
        float reflected=bell((distanceToArrow-.12)/(.274+.19*gap));
        float close=bell(length(samplePoint-vec2(.088,.001))/.211);
        float pupil=bell(length(samplePoint+n.xy*.064)/.142);
        float power=needle.w*turnOn;
        float contact=power*coverage;
        color*=1.-contact*(.419+.321*gap);
        color+=power*vec3(.146,.352,.512)*edgeLight*(.34+.42*gap);
        color+=power*vec3(.047,.063,.133)*reflected*pow(1.-ndv,2.);
        color+=power*(close*.176+pupil*.261)*vec3(.349,.837,1.);
    }
}
