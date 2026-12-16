#version 330
uniform vec3 uOrigin,uRight,uDown;
uniform vec4 uBody;
out vec2 vCoord;
void main(){
    vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)-.5;
    vCoord=p*(uBody.xy+uBody.zw*2.);
    vec3 v=uOrigin+uRight*vCoord.x+uDown*vCoord.y;
    gl_Position=vec4(v.xy/vec2(960.,540.)-v.zz,0.,v.z);
}

