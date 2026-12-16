#version 430
#include "dusk.glsl"
in vec2 uv;
out vec4 color;
void main(){
    vec3 look=cameraRay(uv);
    vec2 source=capture(look);
    float level=max(.0,log2(4096.*field.z/res.x));
    vec3 base=aerial(source,level);
    base=revealSky(base,source,texture(original,source).a);
    float below=texture(banks,source).g;
    float actor=dot(texture(actors,source),vec4(1.));
    float shifted=smoothstep(.001,.043,length(origin));
    vec3 hidden=light(texture(concealed,source).rgb);
    base=mix(base,hidden,actor*below*shifted);
    color=vec4(base,1.);
}
