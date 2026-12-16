in vec2 q;
uniform float progress;
uniform float volume;
out vec4 color;
void main(){
    vec3 r=gaze();
    vec3 a=mix(vec3(.006,.068,.37),vec3(.62,.014,.025),warmth);
    vec3 b=mix(vec3(.04,.31,1.11),vec3(1.38,.36,.065),warmth);
    color=vec4(mix(a,b,sat(q.x+.08+volume*.16)),1.);
}
