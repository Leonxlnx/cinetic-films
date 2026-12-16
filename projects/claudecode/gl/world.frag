#version 330
in vec2 vPoint;
out vec4 fragColor;
uniform vec3 uBase,uCone;
uniform vec4 uLamp;
uniform vec4 uField;
float hash12(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
void main(){
    vec2 r=(vPoint-uLamp.xy);
    r.x+=uField.z*r.y;
    r/=uLamp.zw;
    vec2 edge=(vPoint-vec2(960.,540.))/vec2(1150.,860.);
    float d=dot(r,r);
    vec3 base=mix(uBase,uCone,exp2(-1.28*d));
    base*=1.-uField.y*dot(edge,edge);
    float grain=hash12(floor(vPoint)+vec2(271.,541.))-.5;
    float fibre=hash12(floor(vPoint*vec2(.17,.58)))-.5;
    base+=(grain+.56*fibre)*uField.x;
    fragColor=vec4(base,1.);
}

