#version 430
uniform sampler2D icon;
uniform float shine;
in vec2 uv;
in vec3 where;
in vec4 local;
out vec4 color;

float bell(float r){return exp(-r*r);}
void main(){
    if(local.z>1.61)discard;
    vec4 raw=texture(icon,uv,-.18);
    float t=local.y;
    vec3 light=local.x<0.?vec3(.75,1.,.51):vec3(.76,.58,1.);
    float amount=1.-.7*(1.-cos(t));
    float specular=.18*bell((t-.65)*4.1)+.24*bell((t-1.42)*13.);
    vec3 ink=raw.rgb*amount+specular*light;
    float level=1.-smoothstep(1.32,1.58,local.z);
    ink*=1.-.24*shine*bell(local.w*.161);
    ink+=shine*light*.035*bell(local.w-.71);
    float a=raw.a*level;
    color=vec4(pow(clamp(ink,0.,1.),vec3(2.2)),a);
}
