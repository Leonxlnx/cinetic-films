uniform sampler2D directions;
uniform float frame;
uniform float first;
uniform int count;
uniform float lens;
out vec2 st;
out vec3 axes;
out vec4 cues;
out vec4 params;
out vec3 front;
vec4 tick(int index, int t,float u){
    return mix(texelFetch(directions,ivec2(index,t),0),texelFetch(directions,ivec2(index,t+1),0),u);
}
void main(){
    float tm=clamp(2.*(frame-first),0.,float(textureSize(directions,0).y-1)-.0001);
    int t=int(floor(tm));
    float u=tm-float(t);
    int j=gl_InstanceID;
    int sorted=int(texelFetch(directions,ivec2(4*count+j/4,int(floor(tm+.5))),0)[j%4]);
    int start=4*sorted;
    vec4 c=tick(start,t,u);
    vec4 dirX=tick(start+1,t,u);
    vec4 dirY=tick(start+2,t,u);
    cues=tick(start+3,t,u);
    vec2 p=vec2(0.,0.);
    if(gl_VertexID==1||gl_VertexID==4)p=vec2(1.,0.);
    if(gl_VertexID==2||gl_VertexID==3)p=vec2(0.,1.);
    if(gl_VertexID==5)p=vec2(1.,1.);
    st=(p-.5)*2.+.5;
    front=normalize(cross(dirX.xyz,dirY.xyz));
    vec3 pos=c.xyz+(st.x-.5)*dirX.xyz+(st.y-.5)*dirY.xyz;
    float w=(lens-pos.z)/lens;
    params=vec4(c.w,dirX.w,dirY.w,length(dirX.xyz));
    axes=vec3(pos.z,w,length(dirY.xyz));
    gl_Position=vec4(pos.xy/vec2(960.,540.),.0,w);
}
