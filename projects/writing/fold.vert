in vec3 pos;
in vec3 normal;
in vec2 code;
out vec2 ui;
out vec3 world;
out vec3 aim;
uniform mat3 spin;
uniform vec3 move;
uniform vec3 eye;
uniform float lens;
uniform vec2 focus;
void main(){
  world=spin*pos+move;
  vec3 p=world-eye;
  ui=code;
  aim=spin*normal;
  float w=lens-p.z;
  gl_Position=vec4((p.xy*lens+focus*w)/vec2(960.,540.),-p.z*.345,w);
}
