#version 430
in vec2 uv;
uniform vec3 eye,axis,head,up;
uniform float lens,clock,stock;
uniform sampler2D pulp,stone;
out vec4 color;
float box(vec2 p,vec2 b){
    vec2 q=abs(p)-b;
    return length(max(q,0.))+min(max(q.x,q.y),0.);
}
void main(){
    vec3 d=normalize(head*lens+axis*(uv.x*2.-1.)+up*(1.-2.*uv.y)*.5625);
    float z=max(.00001,-d.y);
    vec3 pos=eye+d*((eye.y+stock+.017)/z);
    float closeUp=smoothstep(-.034,.39,z);
    float o=1.-smoothstep(-.05,.184,box(pos.xz,vec2(1.,.572)));
    float sh=1.-smoothstep(-.051,.174,box(pos.xz-vec2(.59,.451),vec2(1.18,.754)));
    vec4 fibres=texture(pulp,pos.xz*.78)-.5;
    vec4 coarse=texture(stone,pos.xz*.42)-.5;
    float paper=coarse.g*.045+fibres.r*.064;
    float path=smoothstep(-.348,.67,pos.x-.251*pos.z+.9);
    vec3 floor=mix(vec3(.409,.019,.012),vec3(.924,.123,.025),path)*(1.+paper);
    floor*=1.-.33*sh;
    floor=mix(floor,floor*vec3(.25,.136,.083),o);
    vec3 upper=vec3(.431,.018,.012)+vec3(.171,.052,.016)*(1.-smoothstep(-.4,.432,d.x+.48*d.y));
    color=vec4(mix(upper,floor,closeUp),1.);
}
