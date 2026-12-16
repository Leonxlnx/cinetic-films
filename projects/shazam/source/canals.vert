in vec4 curve;
uniform vec4 surge;
uniform float progress;
out vec3 world;
out vec3 wing;
out vec3 flowNormal;
out vec4 bank;
out float flood;
out float froth;
out vec2 flow;
const float R=34.697/108.;
const float HALF=11.254/108.;
const float FIRST=-35.206/108.;
const float STOP=PI*R+14.167/108.;
vec3 movingSurface(vec4 node,bool writeState){
    float arm=gl_InstanceID==0?1.:-1.;
    float s=node.x;
    float q=node.y;
    float z=node.z;
    float top=node.w;
    float u=clamp(s,FIRST,STOP);
    float theta=clamp(s/R,0.,PI);
    vec2 d=vec2(-R*sin(theta)-min(s,0.)+max(0.,s-R*PI),R*cos(theta));
    vec2 center=rotated(d,PI*.25)+vec2(-17.442,7.2)/108.;
    vec2 tangent=rotated(vec2(-cos(theta),-sin(theta)),PI*.25);
    vec2 side=vec2(-tangent.y,tangent.x);
    float cap=(s-u)/HALF;
    float width=HALF*sqrt(max(.0,1.-cap*cap));
    float path=s+.23*arm;
    float intro=smoothstep(.0,.609,progress-19.257-.151*(path+.35)-.103*(1.-arm));
    float height=surge.y;
    float phase=progress-19.;
    float tide=phase*.487+.27*surge.w;
    // Deep water traverses the curves. A high cap travels first, followed by
    // progressively tighter waves which break into foam on the outside lane.
    float p1=sin(14.86*(path+tide)+q*.67);
    float p2=sin(37.53*(path+tide*.79)+q*2.7+.61*sin(phase*4.79));
    float p3=sin(68.32*(path+tide*.653)-q*3.1+1.86*arm);
    float p4=cos(113.7*(path+tide*.487)+q*3.77-1.11*arm);
    float broad=.91+.096*p1+.059*p2+.028*p3;
    float ridge=pow(max(.0,p2*.63+p1*.37),3.);
    float edge=max(abs(q),abs(cap));
    float surf=height*(broad+.091+.012*p4+ridge*.188)+.016*(1.-edge*edge);
    float rail=sin(37.18*s+4.35*phase+z*2.19)+.46*p4;
    float swell=.0042*rail*smoothstep(.0,.979,z)+.012*p1*z*z;
    vec2 xy=center+side*q*width;
    xy+=intro*(swell*side+.0061*p3*z*z*tangent);
    xy+=intro*(.00633*p2+.011*ridge)*q*(1.-z)*side;
    float h=.002+surf*z*intro;
    // Final contact with the lens is a rushing curl on the left-hand bend.
    float curl=exp(-sq((s+.136)*12.))*smoothstep(22.84,23.71,progress);
    h+=intro*z*curl*max(.0,.51-.28*q+.21*p1)*.178;
    if(writeState){
        wing=norm(vec3((q*side+tangent*cap)*arm*(1.-top),top));
        bank=vec4(s,q,z,top);
        flow=vec2(s+tide+.017*p1,q*.133+.0315*p2);
        flood=intro;
        froth=clamp(ridge+.29*p3+.19*p4+.26*edge*edge+curl,.0,1.);
    }
    return vec3(xy*arm,h);
}
void main(){
    world=movingSurface(curve,true);
    const vec4 ds=vec4(.0019,.0,.0,.0);
    vec4 dq=vec4(.0,.034*curve.w,-.018*sign(curve.y)*(1.-curve.w),.0);
    vec3 along=movingSurface(curve+ds,false)-movingSurface(curve-ds,false);
    vec3 across=movingSurface(curve+dq,false)-movingSurface(curve-dq,false);
    flowNormal=norm(cross(along,across));
    if(length(flowNormal)<.21)flowNormal=wing;
    gl_Position=project(world);
}
