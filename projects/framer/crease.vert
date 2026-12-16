#version 430
in vec2 coord;
uniform vec3 view;
uniform vec4 ridge;
uniform vec2 fold;
uniform float clock;
out vec2 uv;
out vec3 local;
out vec3 point;
out vec2 panel;
void main(){
    float x=coord.x-ridge.x;
    float a=coord.y-ridge.y-x*fold.x;
    float y=a/fold.y;
    float s=x/ridge.z;
    float weight=1.-smoothstep(.765,1.03,abs(s));
    float trim=min(min(coord.x-1295.,1586.-coord.x),min(coord.y-62.,244.-coord.y));
    weight*=smoothstep(.0,7.,trim);
    float profile=max(0.,1.-abs(y));
    float lift=weight*ridge.w*mix(profile,exp(-y*y*2.7),.114);
    float lean=weight*ridge.w*y*exp(-y*y*1.41);
    vec2 shift=vec2(0.,-.23*lean+.068*lift);
    float z=view.z;
    vec2 p=(coord-view.xy)*z/vec2(960.,-540.);
    vec2 q=(coord-view.xy+shift)*z/vec2(960.,-540.);
    uv=p*vec2(.5,-.5)+.5;
    float eye=790.;
    float dz=eye-lift;
    gl_Position=vec4(eye*q,.3*dz-216.,dz);
    point=vec3(coord+shift,lift);
    local=vec3(a,weight,lift);
    panel=coord;
}
