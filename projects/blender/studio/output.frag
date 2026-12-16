#version 330
// SHARED
in vec2 uv;
out vec4 outColor;
uniform sampler2D source;
uniform float grain,vignette,glow;
void main(){
    vec3 c=texture(source,uv).rgb;
    if(vignette>.0001){
        vec2 q=uv-.5;
        c*=1.-vignette*dot(q,q);
    }
    if(glow>.0001){
        vec3 sum=vec3(0.);
        vec2 d=vec2(1.,0.);
        for(int i=0;i<12;++i){
            vec3 q=texture(source,uv+d*float(i+2)*sx/res).rgb;
            sum+=q*smoothstep(.77,1.,luminance(q));
            d=mat2(-.73737,.67549,-.67549,-.73737)*d;
        }
        c+=sum*(glow/12.);
    }
    c+=(hash(gl_FragCoord.xy)-.5)*grain;
    outColor=vec4(c,1.);
}
