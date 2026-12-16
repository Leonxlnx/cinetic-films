#version 430
uniform mat4 P,MV;
in vec3 vert,norm;
in vec2 tex;
in float mt;
out vec3 pos,N;
out vec2 pixel;
flat out int mat;
void main(){
    pixel=tex;
    mat=int(mt+.5);
    N=mat3(MV)*norm;
    pos=(MV*vec4(vert,1.)).xyz;
    gl_Position=P*vec4(pos,1.);
}
