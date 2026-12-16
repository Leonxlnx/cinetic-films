#version 330
in vec2 uv;
out vec4 col;
uniform vec3 eye;
uniform mat3 rays;
uniform vec2 hinge;
uniform float height;
uniform vec3 whitebalance;
float sq(float a){return a*a;}
float g(float a){return exp(-a*a);}
float r2(vec2 a){return dot(a,a);}
float rr(vec2 p,vec2 h,float r){
 vec2 b=abs(p)-(h-r);
 return min(max(b.x,b.y),0.)+length(max(b,0.))-r;
}
void main(){
 vec3 d=normalize(rays*vec3(uv*2.-1.,1.));
 float plane=-8.75-height;
 float t=max(0.,(plane-eye.y)/min(-.0001,d.y));
 vec2 p=eye.xz+d.xz*t;
 // luminous cove and the soft cast of the raised glass
 float floorBounce=1.-smoothstep(-.06,.15,d.y);
 vec3 c=vec3(.967,.979,.987)+.022*floorBounce;
 float castLid=.072*exp(-r2((p-vec2(20,-19))/vec2(251.,153.)));
 float wing=.089*hinge.x*exp(-r2((p-vec2(51.,-91.+49.*hinge.y))/vec2(213.,94.)));
 float edge=max(0.,rr(p-vec2(2.,-3.),vec2(149.,104.),12.7));
 float k=1./(1.+.037*height);
 float ao=.40*exp(-edge/(5.2+.67*height))+.11*exp(-edge/(23.+.69*height));
 float feet=exp(-r2((abs(p)-vec2(127.,83.))/vec2(12.,9.)));
 float shadow=castLid+wing+(ao+.41*feet)*k;
 float surround=exp(-r2((p-vec2(-62.,-15.))/vec2(361.,279.)));
 c-=vec3(1.,.844,.697)*(shadow+.012*surround);
 col=vec4(clamp(c*whitebalance,0.,1.),1.);
}
