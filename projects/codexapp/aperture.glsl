uniform sampler2D fore;
uniform vec4 focus;
out vec4 outPixel;
void main(){
    vec2 uv=gl_FragCoord.xy/size;
    vec4 c=textureLod(fore,uv,.0);
    float z=c.a;
    float dz=z-focus.x;
    float k=abs(dz)*focus.y;
    float radius=focus.w*(1.-exp(-k/focus.w));
    float pixel=radius*size.x/1920.;
    if(pixel<.42){
        outPixel=vec4(c.rgb,1.);
        return;
    }
    vec2 scale=radius/vec2(1920.,1080.);
    float mip=max(.0,log2(max(.01,pixel))-.782);
    vec3 sum=textureLod(fore,uv,mip).rgb*.25;
    float weight=.25;
    const int taps=9;
    vec2 azimuth=vec2(.91232,.40946);
    for(int i=0;i<taps;i++){
        float r=.331+.663*sqrt((float(i)+.328)/float(taps));
        vec2 shift=uv+azimuth*scale*r;
        vec4 sample0=textureLod(fore,shift,mip);
        float tz=abs(sample0.a-focus.x);
        float mask=smoothstep(.04,.31,tz);
        float knee=dz>.0?1.:.074+.926*mask;
        float contribution=knee*(1.-.317*r);
        sum+=sample0.rgb*contribution;
        weight+=contribution;
        azimuth=vec2(azimuth.x*-.737369-azimuth.y*.67549,azimuth.x*.67549-azimuth.y*.737369);
    }
    outPixel=vec4(mix(c.rgb,sum/max(.0001,weight),smoothstep(.41,1.39,pixel)),1.);
}
