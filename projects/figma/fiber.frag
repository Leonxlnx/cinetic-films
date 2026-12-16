#version 430
uniform vec2 res;
uniform vec4 crop;
in vec2 q;
in vec3 base;
in float alpha;
in float thickness;
in float curl;
out vec4 fragColor;
void main(){
    vec2 p=gl_FragCoord.xy*1920./res.x;
    if(p.x<crop.x||p.y<crop.y||p.x>crop.z||p.y>crop.w)discard;
    float shift=4.*q.x*(1.-q.x)*curl;
    float w=thickness*(1.-.49*q.x);
    float a=alpha*(1.-smoothstep(max(.0,w-.61),w+.64,abs(q.y-shift)))*smoothstep(0.,.14,q.x)*(1.-smoothstep(.72,1.,q.x));
    fragColor=vec4(clamp(base,0.,1.)*a,a);
}
