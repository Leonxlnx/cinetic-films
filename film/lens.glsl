#version 430
in vec2 uv;
out vec4 fragColor;
uniform float weight;
uniform sampler2D stage,art;
vec3 pyramid(float j){
 vec2 p=exp2(j)*.68/vec2(textureSize(stage,0));
 return .25*(textureLod(stage,uv+p,j).rgb+textureLod(stage,uv-p,j).rgb+
 textureLod(stage,uv+p*vec2(1,-1),j).rgb+textureLod(stage,uv-p*vec2(1,-1),j).rgb);
}
void main(){
 vec3 m=textureLod(stage,uv,0).rgb;
 vec3 lift=pyramid(2.2)*.34+pyramid(3.9)*.26+pyramid(5.1)*.19+pyramid(6.6)*.21;
 vec3 c=m*.969+lift*.031;
 c+=max(vec3(0),lift-.27)*.11*(1.-smoothstep(.15,.83,m));
 // soft shoulder only on super-white light
 vec3 top=max(vec3(.0),c-.86);
 c=min(c,vec3(.86))+.14*(1.-exp(-top/.14));
 c=mix(c,min(m,vec3(1)),smoothstep(.87,.99,m));
 vec4 ui=textureLod(art,uv,0).bgra;
 c=ui.rgb+c*(1.-ui.a);
 fragColor=vec4(c*weight,weight);
}
