#version 430
in vec2 uv;
uniform sampler2D pic,imageDepth;
uniform vec2 resolution;
uniform float focus,lens_blur,weight,clock;
uniform int preview;
out vec4 color;
float blur(vec2 p){
    float z=texture(imageDepth,p).r;
    float range=.024*65./(65.-z*(65.-.024));
    return clamp((1.-focus/range)*.012*lens_blur,-.018,.018);
}
void main(){
    vec2 st=vec2(uv.x,1.-uv.y);
    vec3 base=texture(pic,st).rgb;
    float coc=blur(st);
    vec3 sum=base;
    float den=1.;
    if(abs(coc)*resolution.x>.37){
        vec2 rotor=vec2(.5,.866);
        for(int i=0;i<16;++i){
            vec2 p=st+rotor*sqrt((float(i)+.25)/16.)*abs(coc)*vec2(1.,1.7778);
            float dz=blur(p);
            float mask=smoothstep(.03,.78,abs(dz)/(abs(coc)+1.e-6));
            sum+=texture(pic,p).rgb*mask;
            den+=mask;
            rotor=mat2(-.73737,.67549,-.67549,-.73737)*rotor;
        }
    }
    vec3 finalColor=sum/den;
    if(preview==0)finalColor=pow(max(finalColor,vec3(0.)),vec3(1.72))*weight;
    color=vec4(finalColor,weight);
}
