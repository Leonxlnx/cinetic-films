#version 430
in vec2 coord;
uniform vec4 extent;
uniform vec3 axisRot;
uniform float roll,clock,wave,fx,openness,closeUp;
out vec2 uv;
out vec3 where;
out vec3 surface;
flat out int which;
void main(){
    int j=gl_InstanceID;which=j;
    float x=coord.x-.5,y=coord.y-.5;
    float z=extent.w;
    float w=extent.z;
    float phase=float(j)-roll;
    // Open the unprinted part of the proof only after its leading edge has left the palette.
    float split=mix(1.,openness,float(j>0))*mix(1.,1.-closeUp,float(j<6));
    float sweep=mix(.5,y,split);
    if(j>1&&openness<.999)split=smoothstep(.92,1.,openness);
    if(j==5&&closeUp>0.)sweep=mix(.5,y,1.-smoothstep(.0,.68,closeUp));
    if(j>0&&openness<1.)sweep=mix(-.5,y,split);
    float phi=.51;
    float a=phi*(phase+wave*(x+.28*sin(x*3.35))+.05*fx*sin(8.*x+clock*11.));
    float r=.5*z/tan(.5*phi);
    float l=sweep*z;
    float lift=r*(cos(a)-1.)-l*sin(a);
    vec3 loc=vec3(x*w,r*sin(a)+l*cos(a),lift);
    loc.yz=mat2(cos(axisRot.y),-sin(axisRot.y),sin(axisRot.y),cos(axisRot.y))*loc.yz;
    loc.xz=mat2(cos(axisRot.x),-sin(axisRot.x),sin(axisRot.x),cos(axisRot.x))*loc.xz;
    loc.xy=mat2(cos(axisRot.z),sin(axisRot.z),-sin(axisRot.z),cos(axisRot.z))*loc.xy;
    where=loc;
    float eye=2740.;
    float dz=eye-loc.z;
    vec2 shift=(extent.xy-vec2(960.,540.))/vec2(960.,-540.);
    vec2 p=loc.xy*eye/vec2(960.,-540.)+shift*dz;
    gl_Position=vec4(p,.27*dz-740.,dz);
    uv=coord;
    surface=vec3(a,split,sweep);
}
