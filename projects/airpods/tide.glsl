// The storm and the roof surfaces sample one wavefront in the same space.
// At the transition the final roof vertex lies on the same capillary surface.
float burst(vec2 q,float t,float frequency,float speed,float carrier){
    if(t<=0.)return .0;
    float r=sqrt(dot(q,q)+.016);
    float k=6.75*frequency;
    float wave=k*r-carrier*sqrt(frequency)*t;
    float x=(r-speed*t)/(.69+.27*t);
    float env=exp(-x*x);
    float falloff=smoothstep(.0,.17,t)*exp(-.311*t);
    return (.157*sin(wave)+.038*sin(wave*1.65+.74))*env*falloff;
}
float pressure(vec2 q,float t,vec4 src,float audioLow,float attack){
    float drum=burst(q,t,.98,4.34,26.01);
    drum+=burst(q,t-.44,1.16,1.69,13.7)*.98;
    drum+=burst(q-src.xy,t-1.78,1.06,1.61,13.5);
    drum+=burst(q-src.xy,t-2.96,.87,1.61,13.5);
    drum+=burst(q-src.zw,t-3.85,1.12,1.61,13.5);
    drum+=burst(q,t-4.81,1.,1.61,13.5)*.87;
    drum+=.016*sin(2.07*q.x+t*1.17)*sin(2.74*q.y+t*1.79);
    return drum*(.91+.13*audioLow+.09*attack);
}
vec3 pressureNormal(vec2 q,float t,vec4 src,float audioLow,float attack,float amplitude){
    vec2 h=vec2(.004,.0);
    float dx=pressure(q+h.xy,t,src,audioLow,attack)-pressure(q-h.xy,t,src,audioLow,attack);
    float dz=pressure(q+h.yx,t,src,audioLow,attack)-pressure(q-h.yx,t,src,audioLow,attack);
    return normalize(vec3(-dx*amplitude,.008,-dz*amplitude));
}
