// The front of the generator, including pointAt(), is shared between
// the photographic and real-time hosts. This passage evaluates it once.
uniform int baseIndex;
uniform ivec2 shapeSize;
out vec4 plantSample;
void main(){
    int rowWidth=grid.x+1;
    int count=rowWidth*(grid.y+1);
    int index=baseIndex+gl_InstanceID*count+gl_VertexID;
    ivec2 texel=ivec2(index%shapeSize.x,index/shapeSize.x);
    vec2 uv=vec2(gl_VertexID%rowWidth,gl_VertexID/rowWidth)/vec2(grid);
    float id=float(gl_InstanceID);
    plantSample=vec4(pointAt(uv,id),phase(id));
    gl_Position=vec4((vec2(texel)+.5)*2./vec2(shapeSize)-1.,0.,1.);
    gl_PointSize=1.;
}
