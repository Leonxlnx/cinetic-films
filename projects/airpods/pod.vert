#version 430
uniform mat4 P,MV;
uniform int part,wire;
in vec3 vert,norm;
in vec2 tex;
in float mt;
in vec4 visibility;
out vec4 sky;
out vec3 pos,N;
out vec2 uv;
flat out int mat;
void main(){
    uv=tex;
    mat=int(mt+.5);
    N=mat3(MV)*norm;
    sky=vec4(mat3(MV)*visibility.xyz,visibility.w);
    bool underlay=wire==1&&part==1&&mat==3&&tex.y<.34&&tex.x>.43;
    pos=(MV*vec4(underlay?vert-norm*.011:vert,1)).xyz;
    gl_Position=P*vec4(pos,1);
}
