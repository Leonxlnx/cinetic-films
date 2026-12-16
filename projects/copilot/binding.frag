#version 430
uniform vec3 ink;
uniform sampler2D icon;
in vec2 uv;
in vec3 where;
in vec3 bend;
out vec4 color;
void main(){
    float t=bend.x;
    float p=bend.y;
    float a=texture(icon,uv,-.25).a;
    float transmission=1.-smoothstep(1.34,1.595,p);
    float alpha=a*transmission;
    if(alpha<.005)discard;
    vec3 n=normalize(cross(dFdx(where),dFdy(where)));
    float fade=smoothstep(.04,.18,t);
    float turn=abs(n.z);
    float paper=1.-.41*(1.-turn)*fade-.061*fade*t;
    vec3 edge=mix(vec3(.64,.99,.48),vec3(.53,.43,1.),smoothstep(.0,460.,bend.z));
    float violet=exp(-pow(abs((p-1.228)*8.8),2.));
    vec3 body=ink*paper+edge*(.136*violet);
    color=vec4(pow(clamp(body,0.,1.),vec3(2.2)),alpha);
}
