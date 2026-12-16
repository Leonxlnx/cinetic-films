#version 330
// Droplet and ligament capsules. Vertices are reference pixels in the same
// world as the spherical shell. Pressure and pinch-off live in spray.py.
uniform vec2 viewport;
uniform float pixel;
in vec3 origin,finish;
in vec4 optics;
in vec4 liquid;
flat out vec3 a,b;
flat out vec4 m,k;
void main(){
    int j=gl_VertexID;
    float x=(j==1||j==3||j==4)?1.:0.;
    float y=(j==2||j==4||j==5)?1.:0.;
    float pad=max(optics.x,optics.y)+3.27*optics.w+1.6*pixel;
    vec2 p=mix(min(origin.xy,finish.xy)-pad,max(origin.xy,finish.xy)+pad,vec2(x,y));
    gl_Position=vec4(p/viewport*2.-1.,0.,1.);
    a=origin;b=finish;m=optics;k=liquid;
}
