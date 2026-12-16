// A table of actual deformed vertices serves both cameras. The central
// differences use only the current organ and instance. Closed tubes wrap.
uniform highp sampler2D shapeAtlas;
uniform int organ;
uniform ivec2 grid;
uniform int baseIndex;
out vec3 worldPos;
out vec3 worldNormal;
out vec3 veinDir;
out vec2 st;
out vec4 species;

vec4 readShape(ivec2 at){
    int width=grid.x+1;
    int base=baseIndex+gl_InstanceID*width*(grid.y+1);
    int index=base+at.y*width+at.x;
    int pitch=textureSize(shapeAtlas,0).x;
    return texelFetch(shapeAtlas,ivec2(index%pitch,index/pitch),0);
}
vec3 organSample(ivec2 q){
    if(organ!=0){
        if(q.x<0)q.x=grid.x-1;
        if(q.x>grid.x)q.x=1;
    }
    return readShape(clamp(q,ivec2(0),grid)).xyz;
}

void main(){
    float id=float(gl_InstanceID);
    ivec2 where=ivec2(gl_VertexID%(grid.x+1),gl_VertexID/(grid.x+1));
    vec4 entry=readShape(where);
    vec3 p=entry.xyz;
    #if defined(SUN_PASS)
    gl_Position=vec4(toLight(p),1.);
    #else
    st=vec2(where)/vec2(grid);
    worldPos=p;
    ivec2 dx=ivec2(1,0),dy=ivec2(0,1);
    vec3 d=organSample(where+dx)-organSample(where-dx);
    vec3 v=organSample(where+dy)-organSample(where-dy);
    if(organ>=3&&(where.y==0||where.y==grid.y)&&dot(d,d)<1.e-12){
        // The spherical poles collapse to a point. Use the ring next to it.
        ivec2 ring=ivec2(where.x,where.y==0?1:grid.y-1);
        d=organSample(ring+dx)-organSample(ring-dx);
    }
    worldNormal=normalize(cross(d,v)+vec3(0.,1.e-12,0.));
    veinDir=normalize(v+vec3(0.,1.e-10,0.));
    species=vec4(id,h1(id+73.),entry.a,max(0.,id-4.)/23.);
    #ifndef BROWSER
    if(exhibit.x>.5&&exhibit.x<2.5&&organ==0)species=vec4(id+8.,h1(id+71.),.96,.14);
    #endif
    gl_Position=project(p);
    #endif
}
