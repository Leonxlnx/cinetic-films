uniform sampler2D src;
uniform sampler2D b2;
uniform sampler2D b4;
uniform sampler2D b8;
uniform sampler2D b16;
uniform sampler2D b32;
vec3 curveF(vec3 x){
    x=max(vec3(.0),x);
    vec3 v=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
    return sqrt(max(v,vec3(.0)))*.994+.012;
}
vec3 develop(vec2 p){
    vec4 u=texture(src,p);
    float wide=u.w;
    vec3 a=u.rgb;
    vec3 blur=.17*texture(b2,p).rgb+.19*texture(b4,p).rgb+.21*texture(b8,p).rgb+.23*texture(b16,p).rgb+.20*texture(b32,p).rgb;
    vec3 plane=mix(a,texture(b2,p).rgb,ss(.0,.32,wide));
    plane=mix(plane,texture(b4,p).rgb,ss(.18,.67,wide));
    plane=mix(plane,texture(b8,p).rgb,ss(.51,1.25,wide));
    plane=mix(plane,texture(b16,p).rgb,ss(1.07,2.52,wide));
    return plane*.935+(.145-.144*ss(29.,55.,frame))*blur*vec3(.76,.94,1.08);
}
void main(){
    vec2 q=st-.5;
    float r=dot(q,q);
    vec3 col=curveF(develop(st)*max(0.,1.-.44*r));
    vec2 drift=(vec2(q.x,q.y)*.0019*r)*ss(35.,7.,frame);
    if(frame<35.){
        col.r=curveF(develop(st+drift)*max(0.,1.-.44*r)).r;
        col.b=curveF(develop(st-drift)*max(0.,1.-.44*r)).b;
    }
    float n=grain(gl_FragCoord.xy+fract(frame*.0134)*vec2(119.,447.))-.5;
    col+=n*(vec3(.010)+min(vec3(.016),col*.06));
    fragColor=vec4(col,1.);
}
