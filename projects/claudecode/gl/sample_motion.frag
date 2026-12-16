#version 330
// A temporal footprint in measured sound coordinates. The three homographies
// correspond to the same acoustic instant and signed level at each sample time.
uniform sampler2D uPicture;
uniform mat3 uFront,uNow,uBack;
uniform vec2 uOutput;
in vec2 vPoint;
out vec4 fragColor;
vec2 projectAt(mat3 basis,vec3 pos){
    vec3 screen=basis*pos;
    return screen.xy/max(.01,screen.z);
}
void main(){
    const vec2 size=vec2(1920.,1080.);
    vec2 uv=vPoint/size;
    vec3 pos=inverse(uNow)*vec3(vPoint,1.);
    vec2 travel=projectAt(uBack,pos)-projectAt(uFront,pos);
    float count=length(travel)*uOutput.x/1920.;
    if(count<.56){
        fragColor=vec4(texture(uPicture,uv).rgb,1.);
        return;
    }
    vec2 delta=travel/size;
    int n=int(clamp(3.+count*1.39,3.,21.));
    vec3 result=vec3(.0);
    float weight=.0;
    for(int i=0;i<21;i++){
        if(i==n)break;
        float t=(float(i)+.5)/float(n)-.5;
        float w=1.-.75*t*t;
        vec3 sampleColor=texture(uPicture,uv+t*delta).rgb;
        result+=sampleColor*sampleColor*w;
        weight+=w;
    }
    fragColor=vec4(sqrt(result/weight),1.);
}
