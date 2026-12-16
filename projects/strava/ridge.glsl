// The front plane and side walls share the same DEM depth test. No title
// matte can overdraw a ridge in front of this object.
uniform vec3 xAxis, yAxis, zAxis, origin;
uniform float rimBlend, haze;
#ifdef RIDGE_VERTEX
in vec3 loc, nr;
out vec3 where,n;
out float face,z;
void main(){
    where=origin+xAxis*loc.x+yAxis*loc.y+zAxis*loc.z;
    n=normalize(normalize(xAxis)*nr.x+normalize(yAxis)*nr.y+normalize(zAxis)*nr.z);
    face=max(0.,nr.z);
    z=1.+loc.z;
    gl_Position=project(where);
}
#endif
#ifdef RIDGE_FRAGMENT
in vec3 where,n;
in float face,z;
out vec4 fragColor;
void main(){
    vec3 dp=where-eye;
    vec3 dir=normalize(dp);
    float phase=max(0.,dot(dir,sun));
    float flare=pow(phase,15.);
    float back=pow(phase,43.);
    float sunLight=max(0.,dot(n,sun));
    vec3 sky=vec3(.46,.51,.57)+vec3(.08,.095,.105)*n.z;
    vec3 bounce=vec3(1.,.75,.43)*(.52*sunLight+.34*flare+.19*back);
    vec3 edgeColour=mix(sky,vec3(.975,.495,.275),rimBlend)+bounce;
    edgeColour*=.86+.14*z;
    vec3 paint=vec3(.964,.977,.986)+vec3(.067,.041,.013)*(.12+flare+.21*back);
    vec3 col=mix(edgeColour,paint,face);
    float h=max(.04,length(dp)*.000062);
    col=mix(col,atmosphere(dir),haze*h*(1.-.52*face));
    fragColor=vec4(clamp(col,0.,1.),length(dp)/10000.);
}
#endif
