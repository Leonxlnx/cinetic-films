in vec2 st;
out vec4 fragColor;
uniform sampler2D plate;
uniform vec2 outputSize;
uniform float clock;
uniform float grain;
void main(){
 vec3 c=sqrt(max(texture(plate,st).rgb,vec3(.0)));
 float g=hash(gl_FragCoord.xy+fract(clock*3.1)*90.)-.5;
 float fg=hash(gl_FragCoord.xy*.917)-.5;
 c+=grain*(.009*g+.021*fg);
 fragColor=vec4(c,1.);
}
