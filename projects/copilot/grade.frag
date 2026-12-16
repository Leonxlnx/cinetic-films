#version 430
uniform sampler2D pic;
uniform float now,grain,scale;
uniform vec2 gate;
in vec2 uv;
out vec4 color;

float hash(vec2 p) {
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
    n+=dot(n,n.yzx+19.19);
    return fract((n.x+n.y)*n.z);
}
void main() {
    vec3 c=texture(pic,uv).rgb;
    if(abs(scale-1.5)<.001){
        // Three source pixels to two output pixels per dimension.
        vec2 d=(1.-mod(floor(gl_FragCoord.xy),2.)*2.)/(12.*gate*scale);
        c=texture(pic,uv+d).rgb;
    }
    vec3 v=pow(clamp(c,0.,1.),vec3(1./2.2));
    float l=hash(gl_FragCoord.xy+fract(now*19.)*53.);
    float n=hash(gl_FragCoord.yx+fract(now*23.)*47.);
    color=vec4(clamp(v+(l-n)*(grain/152.),0.,1.),1.);
}
