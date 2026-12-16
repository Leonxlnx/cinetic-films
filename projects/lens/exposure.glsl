// During each step of the rotating shutter, integrate the premultiplied
// device along its changing homography. This keeps individual strokes
// continuous even as the lens crosses twelve character heights a second.
in vec2 st;
out vec4 fragColor;
uniform sampler2D scene;
uniform sampler2D subject;
uniform vec2 outputSize;
uniform mat3 nearTime;
uniform mat3 farTime;
uniform vec2 border;
uniform vec2 jitter;
uniform float weight;
vec2 registered(mat3 H, vec2 xy){
    vec3 r=H*vec3(xy-.5-.5*jitter,1.);
    return .5+(r.xy/r.z+.5*jitter)/border;
}
void main(){
    vec2 p=registered(nearTime,st);
    vec2 q=registered(farTime,st);
    vec2 delta=q-p;
    float lengthPx=length(delta*border*outputSize);
    // At speed the integrated footprint itself covers the sample sites.
    // Cancel their centers before summing so adjacent time slices tile.
    p-=.5*jitter/border*smoothstep(1.16,4.84,lengthPx);
    float taps=clamp(ceil(lengthPx*1.17),1.,36.);
    vec4 sum=vec4(.0);
    for(int i=0;i<int(taps);i++){
        sum+=textureLod(subject,p+delta*((float(i)+.5)/taps),0.);
    }
    sum/=taps;
    vec3 bg=texture(scene,st).rgb;
    fragColor=vec4(bg*(1.-sum.a)+sum.rgb,1.)*weight;
}
