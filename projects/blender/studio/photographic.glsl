// Camera-stage lights. The flag and light strip share their coordinates
// with all surfaces, including two spherical cells and the floor reflection.
// photo = treatment, strip travel, flag opening, dark stage fraction.
uniform float railPower;
float keyWindow(vec3 p){
    float cutoff=mix(-106.,114.,photo.z);
    float hit=p.x-.33*p.y-.37*p.z;
    float edge=1.-smoothstep(cutoff-19.,cutoff+26.,hit);
    return .13+.87*edge;
}
vec3 silk(vec3 p,vec3 r,float rough){
    // A tall soft strip on a motorized rail. Axis U is the short side.
    vec3 u=normalize(vec3(.9798,0.,.20));
    vec3 v=normalize(vec3(-.2,0.,.9798));
    vec3 center=vec3(mix(-217.,221.,photo.y),-171.,46.);
    float spread=.0068+.85*rough*rough;
    float edge=panel(p,r,center,u,v,vec2(8.7,98.),spread);
    float slash=panel(p,r,center+u*15.25,u,v,vec2(.88,91.),spread*.82);
    vec3 top=vec3(-12.,-25.,188.);
    float high=panel(p,r,top,vec3(1.,0.,0.),vec3(0.,1.,0.),vec2(105.,21.),spread*1.3);
    vec3 cold=vec3(.866,.971,1.);
    return railPower*(7.83*cold*edge+3.1*vec3(.92,.948,1.)*slash)+1.68*vec3(1.,.945,.862)*high;
}
vec3 lensRail(vec3 p,vec3 r,float rough){
    // The thin glass reflects a broader image than the anodized barrel.
    vec3 u=normalize(vec3(.9798,0.,.20));
    vec3 v=normalize(vec3(-.2,0.,.9798));
    vec3 center=vec3(mix(-217.,221.,photo.y),-171.,46.);
    float strip=panel(p,r,center,u,v,vec2(10.3,89.),.019+rough*rough);
    float soft=panel(p,r,center-u*8.15,u,v,vec2(24.,101.),.048+rough*rough);
    return railPower*(strip*vec3(.018,.089,.136)+soft*vec3(.008,.015,.022));
}
vec3 fillCards(vec3 p,vec3 r,float rough,vec3 lit){
    float key=keyWindow(p);
    float front=inside(abs(r.z),.14,.20)*sat(-r.y);
    float flag=1.-(.25+.55*photo.w)*front;
    float low=1.-.72*inside(abs(r.z+.33),.16,.31)*sat(r.y);
    float edge=smoothstep(.15,.55,r.z);
    vec3 cooler=vec3(.24,.30,.41)*.089*edge;
    vec3 reflectors=(key*.77+.23)*lit*flag*low+cooler;
    return reflectors+silk(p,r,rough);
}
vec3 keyDay(vec3 p,vec3 a,vec3 b,vec3 c){
    // Real projected key shadow. Keep a little warm daylight inside the
    // shadow while a neutral silk above the top controls shapes the metal.
    float beam=keyWindow(p);
    float edge=1.-smoothstep(.0,.90,max(0.,abs(p.x)-38.)/20.);
    vec3 v=a*beam*(1.09-.13*photo.w)+b*(.61+.28*beam-.14*photo.w)+c;
    return v+vec3(.038,.034,.022)*edge*beam;
}
vec3 finishMetal(vec3 c,float rough,float metal){
    vec3 hi=vec3(1.012,1.,.985);
    float mf=mix(1.,.81+.13*rough,metal);
    return c*hi*mf;
}

