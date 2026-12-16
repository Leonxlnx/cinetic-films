#version 430
in vec2 uv;
out vec4 col;
uniform sampler2D exposed;
uniform float seed;
uniform vec2 res;
float rnd(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec3 c=texture(exposed,uv).rgb;
 float l=dot(c,vec3(.21,.72,.07));
 float noise=(rnd(res*uv+seed*.75488)-.5)+(rnd(res*uv.yx-seed*.297)-.5);
 c+=noise*(.003+.008*smoothstep(.02,.23,l))*(1.-smoothstep(.64,.99,l));
 col=vec4(c,1);
}
