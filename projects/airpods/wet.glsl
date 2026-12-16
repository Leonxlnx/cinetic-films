uniform float wetContrast;
float streak(vec3 r,vec3 aim,vec3 side,float width,float height){
    vec3 n=normalize(aim),u=normalize(cross(side,n)),v=cross(n,u);
    vec2 p=vec2(dot(r,u),dot(r,v))/max(.001,dot(r,n));
    vec2 spread=vec2(width,height);
    vec2 aa=clamp(.42*fwidth(p),vec2(.0),vec2(.93));
    float rough=.036*max(.04,1.38-wetContrast);
    vec2 low=sqrt(spread*spread+aa*aa+rough*rough);
    float energy=(width*height)/(low.x*low.y);
    return energy*exp(-dot(p/low,p/low))*smoothstep(.01,.25,dot(r,n));
}

vec3 wet(vec3 r,float rig,float now){
    vec3 up=vec3(0.,1.,0.);
    float dx=sin(rig+now*.36)*.24;
    vec3 sky=vec3(.014,.028,.068)*(.25+.75*max(.0,r.y));
    sky+=vec3(.14,.28,.8)*streak(r,vec3(-.68+dx,.61,-1.),up,.72,.72);
    sky+=vec3(.23,.66,1.)*7.7*streak(r,vec3(-.71+dx,.24,-1.),up,.041,.88);
    sky+=vec3(.64,.9,1.)*6.2*streak(r,vec3(-.83+dx,.18,-1.),up,.012,.67);
    sky+=vec3(.12,.22,.93)*7.2*streak(r,vec3(.87+dx,.46,-1.),vec3(.05,1.,.0),.087,.97);
    sky+=vec3(.89,.94,1.)*7.4*streak(r,vec3(.58+dx,.52,-1.),vec3(.71,.32,0.),.041,.54);
    sky+=vec3(.34,.18,1.)*4.3*streak(r,vec3(1.,.97,.41),up,.62,1.);
    sky+=vec3(.78,.93,1.)*2.9*streak(r,vec3(.17,1.,-.12),vec3(.34,0.,1.),.29,.042);
    sky+=vec3(.23,.46,1.)*1.6*streak(r,vec3(-.2,.25,-1.),vec3(1.,0.,0.),.016,.26);

    // Before the camera falls to the low angle, narrow blue softboxes remain
    // overhead, continuous with the light reflected from the concert of roofs.
    float loft=1.-smoothstep(.97,2.1,now);
    sky+=vec3(.11,.42,.99)*loft*streak(r,vec3(.37,1.,-.12),vec3(.0,.0,1.),.69,1.18)*1.6;
    sky+=vec3(.03,.61,1.)*loft*streak(r,vec3(-.69,.99,.1),vec3(.0,.0,1.),.14,.91)*3.9;
    return sky*(.51+.49*wetContrast);
}
