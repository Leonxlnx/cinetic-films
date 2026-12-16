#version 430
in vec2 uv;
uniform sampler2D editor;
uniform float dim;
out vec4 color;
void main(){
    vec3 ui=texture(editor,uv).rgb;
    color=vec4(mix(ui,ui*vec3(.15,.16,.17),dim),1.);
}
