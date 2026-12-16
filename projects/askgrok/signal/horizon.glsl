vec3 horizon(vec2 p,float t,float lod){
    // A compact artwork shown as an image message. The same horizon goes into the mailing.
    vec2 g=p/80.;
    float day=clamp((t-288.)/91.,-.5,2.);
    float a=atan(g.x,2.4-g.y);
    float d=distance(g,vec2(.104,2.78))-2.16;
    float glow=bell(g.x-.1,.77);
    float slope=1.77*d+.26*cos(4.1*a+day);
    vec3 haze=mix(vec3(.035,.081,.174),vec3(.018,.31,.456),gauss(g*vec2(.83,1.66)));
    float fil=nv(vec2(a*132.,slope*1.72)-t*.014);
    float fire=nv(vec2(a*34.,slope*2.7)+t*.01);
    float flick=nv(vec2(a*413.,slope*.74)-t*.027);
    float boost=.63*fil+.31*fire+.22*flick;
    vec3 c=haze+(pow(max(boost,.1),1.85)*vec3(.25,.87,.91)+vec3(.0,.13,.153))*glow*bell(d-.15,.37);
    c+=vec3(.02,.2,.26)*glow*bell(d,.11);
    c*=1.-glow*.42*bell(g.y-.08,.37);
    c+=glow*vec3(.86,1.,.91)*airy(d,.031);
    c+=vec3(.31,.44,.68)*gauss((g+vec2(.93,.68))/vec2(.84,.24))*.21;
    vec3 lower=vec3(.016,.039,.08)+vec3(.036,.16,.28)*bloom(d,.13);
    return mix(c,lower,ss(.0,-.013,d));
}
