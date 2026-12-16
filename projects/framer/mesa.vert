#version 430
uniform vec2 shiftClip;
in vec3 vertex;
in float wall;
uniform float height,elements,clock,lens;
uniform vec3 head,axis,eye,up,lamp;
uniform int passId;
out vec2 uv;
out vec3 local;
out vec3 where;
out vec3 shadow;
void main(){
    float x=vertex.x,z=vertex.y,k=vertex.z/elements;
    float t=clock-28.351-.18*x+.086*z;
    float lift=smoothstep(.061,.883,t);
    float y=(lift+.046*exp(-pow(abs(t-.94)*12.,2.)))*height*k;
    vec3 loc=vec3(x,y,z);
    where=loc;
    local=vec3(k,wall,vertex.z);
    uv=vec2(x*.5+.5,.5-z/1.125);
    vec2 p=(loc.xz-lamp.xz/lamp.y*y)/vec2(1.243,.804);
    vec4 depth=vec4(p,.9-6.*y,1.);
    shadow=depth.xyz*.5+.5;
    if(passId==1)gl_Position=depth;
    else{
        vec3 d=loc-eye;
        float range=dot(d,head);
        gl_Position=vec4(dot(d,axis)*lens,dot(d,up)*lens*1.7777778,
                         ((65.+.024)*range-2.*.024*65.)/(65.-.024),range);
    }
    if(passId==0)gl_Position.xy+=shiftClip*gl_Position.w;
}
