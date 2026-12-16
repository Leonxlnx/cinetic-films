// One ordered draw of all vector surfaces. The 1920 × 1080 camera never changes its origin.
in vec4 area;
in vec4 paint;
in vec4 style;
in vec4 loc;
in vec4 bounds;
in vec4 flair;
out vec2 at;
out vec2 metric;
out vec2 pt;
flat out vec4 paint0;
flat out vec4 material;
flat out vec4 select0;
flat out vec4 polish;
flat out vec2 halfbox;
flat out vec4 location;
void main(){
    vec2 anchor=vec2(float(gl_VertexID&1),float((gl_VertexID&2)>>1));
    float sigma=max(0.,style.z);
    float d=style.x==0.?2.73*sigma+3.:0.;
    vec2 dimensions=area.zw*.5;
    halfbox=dimensions;
    vec2 offset=(anchor*2.-1.)*(dimensions+d);
    at=mix(loc.xy,loc.zw,anchor);
    metric=offset;
    vec2 x=rot(offset,flair.x);
    vec2 p=area.xy+dimensions+x;
    pt=p;location=loc;
    paint0=vec4(rgb(paint.rgb),paint.w);material=style;select0=bounds;polish=flair;
    gl_Position=vec4((p+jitter)/vec2(960.,540.)-1.,0.,1.);
}
