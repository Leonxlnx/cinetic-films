#version 330
uniform vec4 packet[39];
out vec2 pos;
out vec2 local;
flat out vec2 bounds;
flat out vec4 prog;
flat out vec4 ref;
flat out float strip;
void main(){
    const vec2 dir[6]=vec2[](vec2(-1.,1.),vec2(-1.,-1.),vec2(1.,-1.),vec2(1.,-1.),vec2(-1.,1.),vec2(1.,1.));
    int idx=gl_InstanceID;
    int k=idx*3;
    vec4 box=packet[k];
    prog=packet[k+1];
    ref=packet[k+2];
    bounds=box.zw;
    strip=float(idx);
    local=dir[gl_VertexID]*(bounds+vec2(6.));
    pos=box.xy+local;
    gl_Position=vec4(pos/vec2(960.,-540.)+vec2(-1.,1.),.0,1.);
}
