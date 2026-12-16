#version 430
in vec2 uv;
out vec4 color;
uniform sampler2D pic;
uniform vec2 gate;
uniform float now,halation,prism,grain,accent;
uniform float reduction,veil;
float noise(vec2 p){
    return fract(52.982*.99973*fract(dot(p,vec2(.06711056,.00583715))));
}
void main(){
    vec2 aspect=vec2(1.,.5625);
    vec2 origin=uv-.5;
    float radial=dot(origin*aspect,origin*aspect);
    vec2 dif=origin*radial*prism;
    vec2 sampleAt=uv;
    // At 3:2 the box covering a destination pixel contains one full input
    // sample and half the next. At 2:1, the bilinear center is the exact
    // 2x2 average. Both filters operate before tone mapping in linear light.
    if(reduction>1.49&&reduction<1.51){
        sampleAt+=(1.-2.*mod(floor(gl_FragCoord.xy),2.))/(12.*reduction*gate);
    }
    vec3 x=textureLod(pic,sampleAt,0.).rgb;
    if(abs(prism)>.00001){
        x.r=textureLod(pic,sampleAt+dif,0.).r;
        x.b=textureLod(pic,sampleAt-dif,0.).b;
    }
    vec3 h=textureLod(pic,uv,2.+veil).rgb*.31+textureLod(pic,uv,3.8+veil).rgb*.42+textureLod(pic,uv,5.7+veil).rgb*.27;
    x=x*(1.-.33*halation)+max(h-.19,vec3(0.))*halation;
    x*=accent;
    // Preserve polar whites and a clean low end. Compress bright silver softly.
    x=max(x,vec3(0.));
    vec3 top=1.-.265*exp(-max(x-.735,0.)/.265);
    x=mix(x,top,step(vec3(.735),x));
    x=mix(12.92*x,1.055*pow(x,vec3(.4166667))-.055,step(vec3(.0031308),x));
    float n=noise(gl_FragCoord.xy+floor(now*24.)*vec2(.754,.569));
    float m=noise(gl_FragCoord.yx+floor(now*24.)*vec2(1.71,2.38)+89.);
    x+=grain*(n+m-1.)*(.006+.012*min(1.,4.*x.g));
    color=vec4(x,1.);
}
