#version 430
in vec2 uv;
uniform sampler2D src;
uniform int threshold;
out vec4 outColor;
void main(){
    vec2 h=1./vec2(textureSize(src,0));
    vec3 c=texture(src,uv).rgb*.25;
    c+=.125*(texture(src,uv+h*vec2(-1,0)).rgb+texture(src,uv+h*vec2(1,0)).rgb+texture(src,uv+h*vec2(0,-1)).rgb+texture(src,uv+h*vec2(0,1)).rgb);
    c+=.0625*(texture(src,uv-h).rgb+texture(src,uv+h).rgb+texture(src,uv+vec2(h.x,-h.y)).rgb+texture(src,uv+vec2(-h.x,h.y)).rgb);
    if(threshold>0){
        float k=max(c.r,max(c.b,c.g));
        c*=smoothstep(.15,1.1,k)*min(1.,6./(k+.0001));
    }
    outColor=vec4(c,1);
}
