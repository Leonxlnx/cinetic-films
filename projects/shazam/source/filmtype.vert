in vec3 p;
in vec3 n;
in vec2 uv;
in vec2 kind;
uniform vec3 origin;
uniform vec4 glyphs[24];
uniform float progress;
out vec3 local;
out vec3 world;
out vec3 normal;
out vec2 st;
out vec3 body;
vec3 swing(vec3 x,vec3 a){
    x.yz=rotated(x.yz,a.x);
    x.zx=rotated(x.zx,a.y);
    x.xy=rotated(x.xy,a.z);
    return x;
}
void main(){
    int idx=2*int(kind.y+.1);
    vec4 pose=glyphs[idx];
    vec4 ang=glyphs[idx+1];
    local=p;
    vec3 point=vec3(p.x,p.y,(p.z-1.)*pose.w);
    point.x+=point.z*.036*sin(progress*3.1+pose.x*5.);
    world=origin+pose.xyz+swing(point,ang.xyz);
    normal=swing(n,ang.xyz);
    st=uv;
    body=vec3(kind.x,ang.w,pose.x);
    gl_Position=project(world);
}
