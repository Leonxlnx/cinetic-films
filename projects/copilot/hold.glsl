// Tension leaves the sheet at the outside where the two ink colors return.
// Frequencies are low enough for twelve separate cuts to share the same edge.
float tensionWave(float u,float s,float frame){
    float z=(2.*u-1.)*s;
    float first=2362.+59.*z;
    float last=2477.4+74.*abs(z)+5.*s;
    float print=exp(-pow(abs((frame-first)/42.),2.));
    float echo=exp(-pow(abs((frame-last)/37.),2.));
    float rest=1.-smoothstep(2564.,2606.,frame);
    float wide=exp(-pow(abs((frame-2460.)/88.),2.));
    return (.87*print+.66*echo+.18*wide)*rest;
}
float toneWave(float u,float s,float frame){
    float z=(2.*u-1.)*s;
    float first=2362.+59.*z;
    float last=2477.4+74.*abs(z)+5.*s;
    float front=exp(-pow(abs((frame-first+12.)/10.2),2.));
    float release=exp(-pow(abs((frame-last+8.)/12.3),2.));
    return front*.67+release*.55;
}
