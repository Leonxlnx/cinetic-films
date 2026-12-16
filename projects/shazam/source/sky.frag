in vec2 q;
out vec4 color;
uniform sampler2D coast;
void main(){
    vec3 r=gaze();
    vec3 sky=heavens(r,0.);
    vec3 mist=mix(vec3(.11,.35,.74),vec3(.34,.55,.44),warmth);
    float h=smoothstep(-.32,.01,r.y);
    float u=.502+atan(r.x,-r.z)*.376;
    float v=.967-r.y*2.88;
    vec4 plate=texture(coast,vec2(abs(mod(u,2.)-1.),v));
    vec3 hill=plate.rgb*plate.rgb;
    hill=hill*mix(vec3(.46,.79,1.2),vec3(.49,.34,.43),warmth);
    hill+=mix(vec3(.004,.024,.044),vec3(.15,.077,.085),warmth);
    float mask=plate.a*step(.0,v)*step(v,1.);
    sky=mix(sky,hill,mask*.94);
    color=vec4(mix(mist,sky,h),1.);
}
