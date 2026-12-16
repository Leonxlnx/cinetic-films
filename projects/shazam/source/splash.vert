in vec4 sphere;
in vec3 lean;
#ifdef FLIGHT
in vec3 velocity;
#else
const vec3 velocity=vec3(.0);
#endif
flat out vec3 displacement;
flat out vec4 marble;
flat out vec3 slant;
void main(){
    const vec2 quad[6]=vec2[](vec2(-1.,-1.),vec2(1.,-1.),vec2(1.,1.),vec2(-1.,-1.),vec2(1.,1.),vec2(-1.,1.));
    marble=sphere;
    slant=lean;
    displacement=velocity;
    vec3 rate=transpose(stage)*velocity;
    vec2 motion=.56*(abs(rate.xy)+abs(rate.z));
    vec2 shift=quad[gl_VertexID]*(sphere.w*1.41+motion);
    vec3 surface=sphere.xyz+stage*vec3(shift,0.);
    gl_Position=project(surface);
}
