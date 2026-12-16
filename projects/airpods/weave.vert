#version 430
uniform mat4 P,MV;
uniform vec3 crown,slope;
uniform float pitch,signal,bass,pulse,excitement,now;
uniform int nodes,tube,grid;
#ifdef STRANDS
uniform float pixels;
sample out vec3 opposite;
sample out vec3 thread;
out float stepPx;
sample out vec3 local,pos,N,T;
#else
out vec3 local,pos,N,T;
#endif
out vec2 crossSection;
out float relay;
flat out float filament;
const float pi=3.14159265359;
const float tau=6.28318530718;
float envelope(vec2 q){
    float r=length(q);
    float wave=sin(73.*r-now*12.25);
    return (.27+.73*pulse)*.00063*wave*excitement;
}
void main(){
    int k=gl_InstanceID%grid;
    bool X=gl_InstanceID<grid;
    float f=float(gl_VertexID/tube)/float(nodes);
    float at=(f-.5)*float(grid);
    float side=float(k-grid/2)+.5;
    float phase=tau*float(gl_VertexID%tube)/float(tube);
    float factor=X?1.:-1.;
    vec2 axis=X?vec2(1.,0.):vec2(0.,1.);
    vec2 q=(axis*at+axis.yx*side)*pitch;
    float turn=pi*(at-.5+float(k));
    float height=pitch*.182*factor*cos(turn);
    float bend=dot(vec3(q.x*q.x,q.x*q.y,q.y*q.y),crown)+dot(vec3(q,1.),slope);
    vec2 incline=2.*q*crown.xz+q.yx*crown.y+slope.xy;
    float dz=dot(incline,axis)-.182*pi*factor*sin(turn);
    vec3 travel=normalize(vec3(axis,dz));
    vec3 up=vec3(axis.y,-axis.x,0.);
    vec3 across=cross(up,travel);
    vec3 normal=across*cos(phase)+up*sin(phase);
    float thickness=pitch*.178;
    vec3 point=vec3(q,bend+height+envelope(q))+normal*thickness;
    N=mat3(MV)*normal;
    T=mat3(MV)*travel;
    local=point;
    crossSection=vec2(cos(phase),sin(phase));
    relay=factor*cos(turn);
    filament=side+factor*14.;
    pos=(MV*vec4(point,1.)).xyz;
    gl_Position=P*vec4(pos,1.);
#ifdef STRANDS
    // Locate the nearest strand traveling across this one. Work around
    // the centreline so the same contact patch survives a change of focus.
    float k2=floor(at);
    vec2 other=q+axis*(k2+.5-at)*pitch;
    float rev=pi*(side-.5+k2+float(grid/2));
    float high=-pitch*.182*factor*cos(rev);
    float dome=dot(vec3(other.x*other.x,other.x*other.y,other.y*other.y),crown)+dot(vec3(other,1.),slope);
    vec3 otherPos=vec3(other,dome+high+envelope(other));
    opposite=mat3(MV)*((otherPos-point)/pitch);
    thread=mat3(MV)*normalize(vec3(axis.yx,dot(incline,axis.yx)+.182*pi*factor*sin(rev)));
    stepPx=pixels*.5*abs(P[1][1]*pitch/min(-.0001,pos.z));
#endif
}
