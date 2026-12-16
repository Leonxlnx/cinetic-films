uniform sampler2D frame;
uniform sampler2D trueDepth;
uniform float lens;
out vec4 outPixel;
void main(){
    vec2 p=gl_FragCoord.xy/size;
    float z=textureLod(trueDepth,p,0.).x;
    float n=1.-2.*z;
    float objectZ=z>.9998?-.64:n/max(.048,.324+n*lens);
    outPixel=vec4(texture(frame,p).rgb,objectZ);
}
