#version 430
out vec2 uv;
uniform vec3 point;
void main(){
    vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    vec2 p=point.xy+(v*128.-vec2(34.,30.))*point.z;
    gl_Position=vec4((p-vec2(960.,540.))/vec2(960.,-540.),0.,1.);
    uv=v;
}
