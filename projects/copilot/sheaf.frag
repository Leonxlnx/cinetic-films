#version 430
uniform vec3 ink;
uniform float run,opacity,thick;
uniform sampler2D icon;
in vec2 uv;
in vec3 where;
in vec4 local;
out vec4 color;
void main(){
    vec4 print=texture(icon,uv,-.28);
    float v=local.x;
    float shape=smoothstep(.02,.38,v);
    float alpha=shape*print.a*opacity;
    if(alpha<.005)discard;
    vec3 normal=normalize(cross(dFdx(where),dFdy(where)));
    float bounce=1.-abs(normal.z);
    float shine=exp(-pow(abs((local.w-run)*4.2),2.));
    vec3 paper=ink*(.968+.034*cos(local.y*3.1));
    paper*=1.-.41*bounce;
    paper+=vec3(.09,.12,.19)*bounce+shine*(.16+.42*bounce);
    if(thick>0.)paper=paper*.35+vec3(.13,.21,.24)*shine;
    color=vec4(pow(clamp(paper,0.,1.),vec3(2.2)),alpha);
}
