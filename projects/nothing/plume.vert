#version 330
in vec3 position;
in vec3 normal;
in vec3 local;
in vec3 surface;
uniform mat3 rot;
uniform vec3 a;
uniform vec2 xy;
uniform float s, focal, phase, apertureRatio;
#ifdef OCCLUSION_PASS
uniform mat3 toLamp;
#endif
centroid out vec3 vNorm;
centroid out vec3 vBase;
centroid out vec3 vLocal;
centroid out vec3 vView;
centroid out vec3 vOrig;
flat out float vCode;
flat out float vExtra;
flat out float vSide;
mat2 turn(float d){
    float c=cos(d); float u=sin(d);
    return mat2(c,u,-u,c);
}
vec3 joint(float alpha){
    return vec3(0.,sin(alpha),cos(alpha));
}
void main(){
    vec3 loc=position;
    vec3 n=normal;
    float code=surface.x;
    float side=surface.z;
    if(code>=9.){
        // Sequential rotations about shoulder, elbow and wrist. The leading edge
        // changes its camber during recovery, then extends at the top of the stroke.
        float z=abs(loc.z)-11.;
        float back=smoothstep(-.40,.82,cos(phase-.22));
        float a1=.14+1.05*sin(phase)+.055*side;
        float a2=.075+1.20*sin(phase-.29)-.32*back;
        float a3=.08+1.28*sin(phase-.65)-.72*back;
        float t=clamp(z/110.,0.,1.);
        float sweep=back*.36+.053*sin(phase+.3);
        float offset=smoothstep(.22,.85,t);
        vec2 hand=vec2(loc.x-4.,max(0.,z-27.));
        vec2 flex=turn(sweep)*hand;
        float d=27.+flex.y;
        z=mix(z,d,smoothstep(18.,36.,z));
        loc.x+=flex.x-hand.x;
        vec3 hinge=vec3(loc.x,1.9,11.);
        float q=clamp(z,0.,26.);
        float r=clamp(z-26.,0.,23.);
        float u=z-q-r;
        float middle=mix(a1,a2,smoothstep(9.,37.,z));
        float pitch=mix(middle,a3,smoothstep(31.,64.,z));
        float h=loc.y-1.9;
        float twist=(.033-.18*cos(phase-.32))*smoothstep(.0,.44,t);
        h+=(loc.x+4.)*twist;
        vec3 base=hinge+q*joint(a1)+r*joint(a2)+u*joint(a3);
        vec3 p=base+vec3(0.,cos(pitch),-sin(pitch))*h;
        loc=vec3(p.x,p.y,p.z*side);
        n.z*=side;
        n.xz=turn(sweep)*n.xz;
        n.xy=turn(twist)*n.xy;
        n.zy=turn(pitch)*n.zy;
        n.z*=side;
    }else if(code>5.5&&code<6.5){
        float splay=.89+.11*sin(phase-.85);
        loc.z*=splay;
        loc.y+=mix(.0,3.8,local.x)*sin(phase-.55);
        n.xy=turn(-.133*sin(phase-.55))*n.xy;
    }
    float damp=1.-.84*smoothstep(-15.,34.,position.x);
    float pitch=.033*sin(phase-.22)*damp;
    loc.xy=turn(pitch)*loc.xy;
    loc.y-=1.46*damp*sin(phase);
    n.xy=turn(pitch)*n.xy;
    vBase=loc;vOrig=position;
    vNorm=n;
    vLocal=local;
    vCode=code;
    vExtra=surface.y;
    vSide=side;
#ifdef OCCLUSION_PASS
    vec3 ray=toLamp*loc;
    gl_Position=vec4(ray*vec3(1./136.,1./136.,-1./151.),1.);
#else
    vec3 v=rot*(loc-a);
    float d=focal/s;
    vView=vec3(0.,0.,d)-v;
    float w=d-v.z;
    vec2 p=xy/vec2(960.,-540.)+vec2(-1.,1.);
    vec2 q=v.xy*focal/vec2(960.,540.);
    gl_Position=vec4(p*w+q,w*1.0979021-.5874126*d,w);
    gl_Position.x*=apertureRatio;
#endif
}
