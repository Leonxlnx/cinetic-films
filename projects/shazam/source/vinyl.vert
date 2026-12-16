in vec3 p;
in vec3 n;
uniform vec3 spindle;
out vec3 world;
out vec3 normal;
out vec2 disc;
out float relZ;
void main(){
    disc=p.xy;
    relZ=p.z;
    world=spindle+vec3(p.xy*1.681,p.z);
    normal=n;
    gl_Position=project(world);
}
