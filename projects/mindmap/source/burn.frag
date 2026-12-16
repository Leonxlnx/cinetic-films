in vec2 uv0;
out vec4 Frag;
uniform vec2 size;
uniform sampler2D film;
uniform int frameID;
float noise(vec2 p3){
    vec3 p=fract(vec3(p3.xyx)*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
void main(){
    vec3 c=texture(film,uv0).rgb;
    float f=float(frameID%1024);
    vec2 uv=gl_FragCoord.xy;
    float n=noise(uv+vec2(f,f*2.35))+noise(uv)-1.;
    c=pow(max(vec3(.0),c),vec3(.625));
    c+=n*(.0038+.006*(1.-c.g));
    Frag=vec4(c,1.);
}

