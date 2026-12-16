// The last two rolls meet in the center. Tension leaves the sheet at
// the last recorded beat, exactly over the physical seam between halves.
uniform int seamStyle;
float station(float u){
    return 2477.4-96.*pow(abs(2.*u-1.),.86);
}
float settleRoll(float u,float f){
    float end=station(u);
    float wait=1.-smoothstep(end-48.,end+1.,f);
    float release=exp(-pow(abs((f-end+8.)/8.4),2.));
    return wait+.28*release;
}
float flashRoll(float u,float f){
    return exp(-pow(abs((f-station(u)+8.)/9.3),2.));
}
