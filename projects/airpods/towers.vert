#version 430
uniform mat4 VP,view;
uniform float now,night,radius;
in vec3 vert,norm;
in vec4 plot,info;
out vec3 pos;
out float depth;
flat out vec3 N;
flat out vec4 dimensions;
flat out vec3 state;
void main(){
    float dist=length(plot.xy*vec2(1.,.72));
    float q=smoothstep(radius-3.5,radius+1.6,dist);
    float h=max(.00001,q);
    vec3 local=vert*vec3(plot.z,info.y*h,plot.w);
    vec3 world=vec3(plot.x,(info.x+info.y*.5)*h-.012*(1.-q),plot.y)+local;
    depth=-(view*vec4(world,1)).z;
    pos=world;
    N=norm;
    dimensions=vec4(plot.z,plot.w,info.y*h,info.x*h);
    state=vec3(info.z,info.w,q);
    gl_Position=VP*vec4(world,1);
}
