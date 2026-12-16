// Read the floating-point radiometric average exactly once after the
// last temporal specimen sample. Preserve premultiplied edge coverage.
uniform sampler2D exposureSum;
out vec4 fragColor;
vec3 encodeDisplay(vec3 light){
    vec3 srgb=1.055*pow(max(light,vec3(0.)),vec3(1./2.4))-.055;
    return mix(light*12.92,srgb,step(vec3(.0031308),light));
}
void main(){
    vec4 data=texelFetch(exposureSum,ivec2(gl_FragCoord.xy),0);
    float alpha=clamp(data.a,0.,1.);
    vec3 colour=encodeDisplay(data.rgb/max(data.a,.0001));
    fragColor=vec4(clamp(colour,0.,1.)*alpha,alpha);
}
