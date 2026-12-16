#version 430
in vec2 uv;
uniform vec2 direction;
uniform float sweep,radius,clock;
uniform sampler2D brand,ed,pulp;
out vec4 color;
void main(){
    if(clock<=39.235){color=texture(ed,uv);return;}
    vec2 p=(uv-.5)*vec2(2.,1.125);
    vec3 plate=texture(brand,uv).rgb;
    float gap=sweep-dot(p,direction);
    float occlusion=1.-smoothstep(.72,1.96,gap/radius);
    float castInk=1.-smoothstep(.73,1.24,gap/radius);
    vec4 fibres=texture(pulp,p*.79)-.5;
    float finish=1.-smoothstep(40.39,40.973,clock);
    plate*=1.+(.031*fibres.r+.022*fibres.b)*finish;
    plate*=mix(vec3(1.),vec3(.811,.653,.525),finish*occlusion);
    plate*=mix(vec3(1.),vec3(.376,.231,.131),finish*castInk);
    color=vec4(plate,1.);
}
