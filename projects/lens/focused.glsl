in vec2 st;
out vec4 fragColor;
uniform sampler2D image;
void main(){fragColor=vec4(texture(image,st).rgb,.0);}
