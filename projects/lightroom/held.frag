#version 430
in vec2 uv;
uniform sampler2D pic;
uniform float time;
out vec4 color;
void main(){
    float aperture=smoothstep(-.012,.362,time);
    vec2 p=vec2(.596,.417)+(uv-vec2(.596,.417))*(1.-.104*aperture);
    vec3 c=texture(pic,p).rgb;
    vec3 base=mix(c/12.92,pow(max((c+.055)/1.055,vec3(.0)),vec3(2.4)),step(vec3(.04045),c));
    color=vec4(base,1.);
}
