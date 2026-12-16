#version 430
in vec2 coord;
uniform vec3 extent,axisRot;
uniform float clock;
uniform int pleats;
out vec2 uv;
out vec3 where;
out vec3 crease;
float lift(float time,int fold,float x){
    float q=float(fold)+.5-.5*float(pleats);
    float amt=abs(q)/(.5*float(pleats)-.5);
    float relative=clock-15.675-.18*amt-.067*x*sin(q*.51);
    float grip=smoothstep(.058,.72,relative);
    return 1.56945*(1.-grip)-.073*exp(-pow(abs(relative-.75)*17.,2.));
}
void main(){
    int j=gl_InstanceID;
    float x=coord.x-.5,y=coord.y;
    float w=extent.z;
    float len=w*9./16./float(pleats);
    vec2 p=vec2(0.);
    float a=0.;
    for(int k=0;k<pleats;k++){
        float side=float(k%2)*2.-1.;
        float angle=side*lift(clock,k,x);
        vec2 shift=vec2(cos(angle),sin(angle))*len;
        if(k<j)p+=shift;
        if(k==j){p+=shift*y;a=angle;}
        p-=shift*.5;
    }
    vec3 loc=vec3(x*w,p);
    float arc=sin(y*3.14159265);
    loc.z+=2.15*arc*sin(a)*cos(a);
    loc.yz=mat2(cos(axisRot.y),-sin(axisRot.y),sin(axisRot.y),cos(axisRot.y))*loc.yz;
    loc.xz=mat2(cos(axisRot.x),-sin(axisRot.x),sin(axisRot.x),cos(axisRot.x))*loc.xz;
    loc.xy=mat2(cos(axisRot.z),sin(axisRot.z),-sin(axisRot.z),cos(axisRot.z))*loc.xy;
    where=loc;
    float eye=2420.;
    float dz=eye-loc.z;
    vec2 shift=(extent.xy-vec2(960.,540.))/vec2(960.,-540.);
    vec2 q=loc.xy*eye/vec2(960.,-540.)+shift*dz;
    gl_Position=vec4(q,.27*dz-740.,dz);
    uv=vec2(coord.x,(float(j)+y)/float(pleats));
    crease=vec3(a,y,float(j));
}
