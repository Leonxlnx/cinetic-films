out vec2 uv;
uniform vec3 anchor;
uniform vec2 proportion;
void main(){
    const vec2 quad[6]=vec2[](vec2(0.,0.),vec2(1.,0.),vec2(1.,1.),vec2(0.,0.),vec2(1.,1.),vec2(0.,1.));
    uv=quad[gl_VertexID];
    vec3 world=anchor+vec3((uv.x-.5)*proportion.x,uv.y*proportion.y,0.);
    gl_Position=project(world);
    uv.y=1.-uv.y;
}
