#version 430
in vec3 vertex;
in vec3 normal;
in float material;
in vec2 texcoord;
uniform vec4 anchor;
uniform mat3 turn;
uniform float strain;
out vec3 localPos;
out vec3 unitNormal;
out vec3 pos;
out vec2 st;
out vec2 screenPos;
flat out int kind;
void main(){
    vec3 p=vertex;
    vec3 n=normal;
    kind=int(material+.5);
    if(kind>=5){
        vec2 delta=p.xy-vec2(-38.,-3.);
        vec2 w=delta/vec2(150.,179.);
        float sag=-69.*strain*exp(-dot(w,w))*texcoord.x;
        p.z+=sag;
        n.xy+=2.*sag*n.z*delta/vec2(150.*150.,179.*179.);
    }
    localPos=p;
    unitNormal=turn*normalize(n);
    pos=turn*p*anchor.z;
    vec2 xy=anchor.xy+pos.xy*anchor.w/(anchor.w-pos.z);
    screenPos=xy;
    st=texcoord;
    gl_Position=vec4((xy/vec2(1920.,1080.))*2.-1.,clamp(-pos.z*.00082,-.99,.99),1.);
}
