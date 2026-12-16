#version 430
uniform sampler2D camera;
uniform float weight;
in vec2 uv;
out vec4 outColor;
void main(){
    vec3 col=texelFetch(camera,ivec2(gl_FragCoord.xy),0).rgb;
    outColor=vec4(col*weight,0.);
}
