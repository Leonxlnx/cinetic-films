#version 330
// SHARED
// LIGHT
in vec2 uv;
out vec4 outColor;
uniform float gridScale,fadeGrid;
uniform vec3 ground;
// LAMINATE
float rule(float d,float w,float aa){return 1.-smoothstep(max(.001,w-aa),w+aa,abs(d));}
vec3 floorGrid(){
    vec2 px=gl_FragCoord.xy;
    vec3 ray=worldRay(px);
    float f=-eye.z/min(-.0001,ray.z);
    vec2 p=eye.xy+ray.xy*f;
    float stepSize=gridScale;
    vec2 q=p/stepSize;
    vec2 slope=max(fwidth(q),vec2(.0001));
    float zoom=uiScale*sx;
    vec2 halfline=(.47*zoom+.12)*slope;
    vec2 a=abs(fract(q+.5)-.5);
    vec2 g=1.-smoothstep(halfline*.18,halfline+slope*.56,a);
    vec2 g2=1.-smoothstep(halfline*.18,halfline+slope*.68,abs(fract(q*.1+.5)-.5)*10.);
    vec2 g3=1.-smoothstep(halfline*.18,halfline+slope*.36,abs(fract(q*10.+.5)-.5)*.1);
    float atten=smoothstep(.018,.19,-ray.z)/(1.+sq(f/max(dist*.9,310.))*.15);
    vec3 c=vec3(.251);
    float w=max(g.x,g.y)*atten;
    float major=max(g2.x,g2.y)*atten;
    float minor=max(g3.x,g3.y)*atten*inside(max(slope.x,slope.y),.004,.003);
    c+=vec3(.051*w+.045*major+.026*minor);
    vec2 aax=1.-smoothstep(halfline*.72,halfline+slope*.85,abs(q));
    c=mix(c,vec3(.488,.632,.21),atten*aax.x*.93);
    c=mix(c,vec3(.77,.274,.341),atten*aax.y*.92);
    return mix(vec3(.251),c,fadeGrid);
}
vec3 sweep(){
    vec3 ray=worldRay(gl_FragCoord.xy);
    float dy=max(.00001,-ray.z);
    float t=(eye.z-floorZ)/dy;
    vec3 p=eye+ray*t;
    vec2 xy=p.xy;
    // Seamless sweep, key falloff and a soft physical footprint. The far
    // wall meets the floor continuously beyond the contact area.
    float shadow=floorShadow(xy)*smoothstep(.0,.11,-ray.z);
    float d=length((xy-vec2(-51.,-40.))*vec2(.79,.60));
    float light=.67+.36*exp(-sq(d/185.));
    float gran=(tile(xy*6.)-.5)*.013*inside(t,dist*1.6,dist*.4);
    vec3 c=ground*(light+gran)*(1.-shadow)*(.355*surface.y+.55*surface.x+.095*surface.z);
    // Pale side return and small colored bounce from the grip.
    vec2 toGrip=(xy-vec2(-45.,-4.))*vec2(1.,.8);
    c+=grip*.063*exp(-sq(length(toGrip)/23.))*surface.x;
    float h=1.-smoothstep(.01,.20,-ray.z);
    c*=1.+h*.10;
    if(photo.x>.001)return mix(toDisplay(c),laminateFloor(p,ray,t,shadow,gran),photo.x);
    return toDisplay(c);
}
void main(){
    vec3 col;
    if(shade<1.5)col=floorGrid();
    else col=sweep();
    outColor=vec4(col,0.);
}
