// A selective focus pull. The foreground alpha also keeps the ink of
// the moving answer out of the out-of-focus layer beside it.
uniform sampler2D close;
uniform sampler2D shoulder;
uniform sampler2D distancePlate;
vec3 back(sampler2D source){
    vec4 c=textureLod(source,st,0.);
    return min(one,c.rgb+vec3(.959,.952,.949)*c.a);
}
void main(){
    vec4 fg=textureLod(close,st,0.);
    float f=frame;
    float focus=ss(431.,439.,f)*ss(450.,447.,f);
    vec3 plate=mix(back(shoulder),back(distancePlate),ss(435.,443.,f));
    vec3 col=mix(fg.rgb,plate,(1.-fg.a)*focus);
    fragColor=vec4(col,1.);
}
