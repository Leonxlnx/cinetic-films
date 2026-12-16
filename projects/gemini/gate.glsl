// A subexposure follows the computer camera between sample centers.
// When a text box becomes a message, the controls stay with their corners.
in vec2 st;
out vec4 fragColor;
uniform vec2 outputSize;
uniform vec2 jitter;
uniform vec4 centerTime;
uniform vec4 early;
uniform vec4 late;
uniform sampler2D canvas;
const vec2 margin=vec2(2280.,1320.);
vec2 registerAt(vec2 xy,vec4 target,vec2 weights){
    float zoom=centerTime.z/target.z;
    vec2 shift=(centerTime.w-target.w)*centerTime.z*weights;
    return (xy-target.xy)*zoom+centerTime.xy+shift;
}
void main(){
    vec2 pos=(st-.5-jitter)*FRAME;
    vec2 local=(pos-centerTime.xy)/centerTime.z;
    float answer=centerTime.w;
    float start=-122.+292.*answer;
    float finish=max(start+29.,239.-134.*answer);
    float right=smoothstep(start,finish,local.x);
    float top=1.-smoothstep(-102.,-70.,local.y);
    float bottom=smoothstep(23.,max(33.,64.-56.*answer),local.y);
    vec2 anchor=vec2(mix(292.,-134.,right),7.*top-56.*bottom);
    vec2 px=outputSize/FRAME;
    vec2 a=registerAt(pos,early,anchor);
    vec2 b=registerAt(pos,late,anchor);
    vec2 d=(b-a)*px;
    float reach=length(d);
    vec2 shift=jitter*FRAME;
    // Keep transverse antialiasing. Tessellate the shutter in the
    // direction of motion without displacing samples along its length.
    shift+=d*dot(jitter*outputSize,d)/max(.001,dot(d,d))/px*smoothstep(1.19,3.54,reach);
    float taps=clamp(ceil(1.07*reach),1.,32.);
    vec3 exposure=vec3(.0);
    for(int i=0;i<int(taps);i++){
        vec2 q=mix(a,b,(float(i)+.5)/taps)+shift;
        vec3 c=textureLod(canvas,.5+q/margin,0.).rgb;
        exposure+=c*c;
    }
    fragColor=vec4(sqrt(exposure/taps),1.);
}
