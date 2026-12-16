in vec2 st;
out vec4 fragColor;
uniform sampler2D canvas;
void main(){
    fragColor=texture(canvas,st);
}
