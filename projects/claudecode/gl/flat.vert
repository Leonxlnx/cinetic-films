#version 330
out vec2 vPoint;
void main(){
    vec2 p = vec2((gl_VertexID & 1), (gl_VertexID >> 1));
    vPoint=p*vec2(1920.,1080.);
    gl_Position=vec4(p*2.-1.,0.,1.);
}

