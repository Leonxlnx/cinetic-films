#version 330
in vec2 vPoint;
out vec4 fragColor;
uniform sampler2D uPicture;
void main(){fragColor=texture(uPicture,vPoint/vec2(1920.,1080.));}

