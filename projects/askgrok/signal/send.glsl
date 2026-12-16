flat in vec4 paint;
in vec2 facePt;
flat in vec4 exposure;
void main(){
    float f=frame;
    float mag=exposure.x;
    float aa=(.654*1080./size.y+exposure.z)/mag;
    vec2 p=facePt;
    float d=rr(p,vec2(170.,118.),31.)-7.37;
    float cut=31.2-.716*(length(vec2(p.x,8.5))-8.5);
    float slit=abs(p.y-cut)*.825;
    float edge=cover(d,aa);
    float slitDr=clamp(1.7/mag,8.,21.);
    float cleft=cover(slit-slitDr,aa);
    float flap=ss(-12.,12.,p.y-cut);
    float dark=.812*ss(30.,4.,d+40.)+.189;
    float tone=.884+.116*flap-.092*p.y/118.;
    vec3 color=paint.rgb*tone;
    color+=vec3(.114,.112,.127)*airy(d+13.,13.)*exposure.y;
    color=mix(color,vec3(.018,.069,.154),cleft*ss(-.3,-1.873,d*mag)*.94);
    color+=vec3(.066,.111,.16)*exposure.w;
    float alpha=paint.a*edge;
    if(alpha<.001)discard;
    fragColor=vec4(color,alpha);
}
