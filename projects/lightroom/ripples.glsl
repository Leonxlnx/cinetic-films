uniform sampler2D numeral;
uniform vec3 canvas;
uniform float height,loss,flight,colorWash;
uniform int design;
uniform int polish;
vec2 plateAt(vec2 xz){
    return .5+(capture(vec3(xz.x,1.,xz.y))-canvas.xy)/canvas.z;
}
float distanceToInk(vec2 st,float level){
    return textureLod(numeral,st,level).r/2560.;
}
float rise(vec2 st){
    float row=design==1?float(st.x>.494):float(st.y>.677);
    float course=.46*(1.-st.y)+.41*(st.x-.13);
    course=mix(course,.497+.654*(st.x-.198),row);
    float lag=.018*cos(st.x*14.+st.y*24.);
    float begin=smoothstep(.204,.536,time-course-lag);
    float end=smoothstep(2.433,2.896,time-course*.787+lag);
    return begin*(1.-end);
}
vec3 filteredWaves(vec2 xz,vec2 dx,vec2 dy){
    // Wavelength-dependent phase velocity. Curvature in the wave fronts
    // avoids a stack of long straight interference lines in the reflection.
    vec3 outValue=vec3(.0);
    for(int j=0;j<10;j++){
        float i=float(j);
        float angle=i*2.381+.633+.31*cos(i*9.41);
        float f=tau*.679*exp(i*.288);
        vec2 d=vec2(cos(angle),sin(angle));
        vec2 side=vec2(-d.y,d.x);
        float crossPhase=dot(side,xz)*(1.33+i*.179)+time*.692+i;
        float a=.0047/exp(i*.402);
        float phase=f*dot(d,xz)-sqrt(11.6*f)*time+i*42.94+1.62*sin(crossPhase);
        vec2 phaseD=f*d+side*(1.33+i*.179)*1.62*cos(crossPhase);
        float speed=max(abs(dot(phaseD,dx)),abs(dot(phaseD,dy)));
        a*=1.-smoothstep(.657,2.944,speed);
        outValue+=vec3(cos(phase),-sin(phase)*phaseD)*a;
    }
    return outValue;
}
vec3 waves(vec2 xz){return filteredWaves(xz,vec2(.0),vec2(.0));}
vec2 impulse(vec2 xz){
    vec2 p=xz-vec2(.73,6.17);
    float h=p.y+.33*p.x+sin(2.13*p.x)*.04;
    float phase=11.22*h-24.*time;
    float travel=h+1.88-2.84*time;
    float q=.019*bell(travel,.473);
    return vec2(sin(phase),11.22*cos(phase)-sin(phase)*2.*travel/square(.473))*q;
}
vec3 movingSurface(vec2 xz){
    vec2 k=plateAt(xz);
    float value=distanceToInk(k,.0);
    float strength=rise(k);
    float near=exp(-max(.0,length(xz)-7.2)*.12);
    vec3 base=waves(xz);
    float water=height*near*(1.-.91*smoothstep(-.003,.009,value)*strength);
    float wave=base.x+impulse(xz).x;
    float spread=smoothstep(-.01,.009,value);
    float row=design==1?float(k.x>.494):float(k.y>.677);
    float lift=strength*(spread*.86+.138*sqrt(spread))*mix(.044,.018,row);
    float tide=wave*water+lift;
    vec2 p2=xz;
    return vec3(p2.x,1.-tide,p2.y);
}
