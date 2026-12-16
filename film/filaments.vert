#version 430
// A spiralling shell of points lands on the geographic graticule. Back-surface points are occulted.
uniform vec2 res;
uniform vec3 axis;
uniform vec4 globe;
uniform float time;
uniform vec4 build;
const float pi=3.14159265359;
out vec3 hue;
out float lum;
out vec2 q;
out float edge;
float noise(float x){return fract(sin(x*112.257+7.61)*17519.785);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 world(vec3 w){
 w.zx=rot(-radians(axis.x))*w.zx;
 w.yz=rot(radians(axis.y))*w.yz;
 w.xy=rot(-radians(axis.z))*w.xy;
 return w;
}
vec3 track(float id,float beat,out float pass){
 float lon=2.*pi*mod(id,216.)/216.;
 float lat=asin((floor(id/216.)+.5)/54.-1.);
 float h=noise(id);
 float delay=.64+.85*sin(lon*2.-lat*1.6)+.76*h+.73*cos(3.*lat+lon*.55);
 float arrival=36.+delay;
 pass=smoothstep(arrival-3.85,arrival,beat);
 float a=1.-pass;
 // centrifugal separation before the surface locks
 float r=1.003+a*a*(1.71+noise(id+400.)*.39);
 lon-=a*(1.2+.49*cos(lat*4.))+.065*a*h;
 lat+=a*.29*cos(2.*lon+1.6*lat)+a*a*.12*(h-.5);
 return world(vec3(cos(lat)*sin(lon),sin(lat),cos(lon)*cos(lat)))*r;
}
vec2 project(vec3 n){
 float d=globe.w;
 return globe.xy+n.xy*vec2(1.,-1.)*globe.z*sqrt(d*d-1.)/(d-n.z);
}
void main(){
 float id=float(gl_InstanceID);
 float b=time*13./6.;
 float h=noise(id+142.);
 float arrival;
 vec3 n=track(id,b,arrival);
 vec2 a=project(n);
 float tmp;
 vec2 p=project(track(id,b-.038,tmp));
 vec2 delta=a-p;
 float speed=length(delta);
 vec2 unit=delta/(speed+.0001);
 vec2 norm=vec2(-unit.y,unit.x);
 float size=(.42+1.08*h*h)*(.57+.43*arrival);
 edge=min(13.,speed*.82);
 vec2 quad=vec2((gl_VertexID==1||gl_VertexID==2||gl_VertexID==4)?1.:-1.,(gl_VertexID==2||gl_VertexID==4||gl_VertexID==5)?1.:-1.);
 q=quad*vec2(edge+3.,3.);
 vec2 xy=a+(q.x*unit+q.y*norm)*size;
 float dist=length(a-globe.xy)/globe.z;
 float vis=(n.z<1./globe.w)?smoothstep(.995,1.025,dist):1.;
 float born=smoothstep(34.15+h*.52,35.42+h*.44,b);
 float exit=1.-smoothstep(37.1+.44*h+min(1.,n.x)*.59,39.+n.x*.31,b);
 float depth=smoothstep(-1.6,1.3,n.z);
 hue=mix(vec3(.09,.39,1.),vec3(.62,.95,1.32),h);
 lum=.75*born*exit*vis*(.16+.84*depth)*(.55+.55*h)*(1.-.55*arrival);
 gl_Position=vec4((xy/vec2(1920,1080))*2.-1.,0.,1.);
}
