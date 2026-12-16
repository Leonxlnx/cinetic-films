// Respect the clip plane. Every metre of the road has a round endcap.
layout(lines) in;
layout(triangle_strip,max_vertices=4) out;
in vec2 arcLimits[];
flat out vec2 segment,distanceAlong;
noperspective out vec2 local;
flat out float radius;
void put(vec4 position,vec2 origin,vec2 shift,vec2 axis,vec2 info,float halfStroke){
    vec2 side=vec2(-axis.y,axis.x);
    vec2 q=shift.x*axis+shift.y*side;
    gl_Position=position;
    gl_Position.xy+=2.*q/res*position.w;
    segment=origin;
    local=vec2((position.xy/position.w-gl_in[0].gl_Position.xy/gl_in[0].gl_Position.w)*.5*res+q);
    distanceAlong=info;
    radius=halfStroke;
    EmitVertex();
}
void main(){
    vec4 a=gl_in[0].gl_Position;
    vec4 b=gl_in[1].gl_Position;
    if(min(a.w,b.w)<1.2||a.w>11800.||arcLimits[0].x>journey)return;
    vec2 direction=(b.xy/b.w-a.xy/a.w)*res*.5;
    float lengthPx=length(direction);
    if(lengthPx<.001)return;
    vec2 axis=direction/lengthPx;
    float r=widthPx*clamp(1.17*pow(860./max(a.w,90.),.74),.17,1.35)*res.y/2160.;
    float pad=r+1.5;
    if(max(abs(a.x),abs(a.y))>1.3*a.w&&max(abs(b.x),abs(b.y))>1.3*b.w)return;
    vec2 info=vec2(arcLimits[0].x,arcLimits[1].x);
    put(a,direction,vec2(-pad,-pad),axis,info,r);
    put(a,direction,vec2(-pad, pad),axis,info,r);
    put(b,direction,vec2( pad,-pad),axis,info,r);
    put(b,direction,vec2( pad, pad),axis,info,r);
    EndPrimitive();
}
