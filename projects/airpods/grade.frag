#version 430
in vec2 uv;
out vec4 outColor;
uniform sampler2D src,a,b,c,d,e,f;
uniform float bloom,exposure,noise,now,bias;
float hash(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
vec3 curve(vec3 x){
    // Linear mids, gentle overexposure around the studio cards, paper-white rolloff.
    vec3 u=max(vec3(0.),x-.63);
    return min(x,vec3(.63))+.37*u/(u+.37);
}
void main(){
    vec3 x=texture(src,uv).rgb;
    if(bloom>0.){
        vec3 halation=texture(a,uv).rgb*.08+texture(b,uv).rgb*.14+texture(c,uv).rgb*.16+
            texture(d,uv).rgb*.18+texture(e,uv).rgb*.2+texture(f,uv).rgb*.24;
        x+=bloom*halation;
    }
    vec2 p=uv-.5;
    x=max(vec3(0.),x*exposure*(1.-dot(p,p)*.25)+bias);
    x=curve(x);
    x=mix(1.055*pow(x,vec3(1./2.4))-.055,x*12.92,lessThanEqual(x,vec3(.0031308)));
    float n=(hash(gl_FragCoord.xy+floor(now*24.)*15.)+hash(gl_FragCoord.yx+floor(now*24.)*31.+80.)-1.);
    x+=n*noise/255.;
    outColor=vec4(x,1.);
}
