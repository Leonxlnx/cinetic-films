in vec4 rail;
in float index;
uniform float clock;
uniform float start;
uniform vec2 jitter;
out vec4 pos;
out vec4 angle;
out vec3 local;
float ease(float x){
 x=sat(x);return x*x*x*(x*(x*6.-15.)+10.);
}
// An upper blade projects a shadow across the printed face below it.
out vec4 above;
vec4 upperBlade(float x,float u,float n){
 float j=floor(n/4.);
 float rib=mod(n,4.);
 float wave=.51*u+.092*j+.047*rib+.039*sin(TAU*u+j*1.89);
 float a=PI*ease((clock-start-wave)/.557);
 float k=sin(a);
 float crown=11.6*k*sin(.014*x+n*.714+3.16*clock);
 return vec4(cos(a),k,(n-5.5)*90.,crown);
}
void main(){
 float x=rail.x;
 float u=sat(x/1920.+.5);
 float row=floor(index/4.);
 float key=mod(index,4.);
 float delay=.51*u+.092*row+.047*key+.039*sin(TAU*u+row*1.89);
 float t=(clock-start-delay)/.557;
 float a=PI*ease(t);
 float k=sin(a);
 float h=45.-1.3*k;
 float w=1.1+11.8*k;
 float y=(index-5.5)*90.;
 vec2 yz=turn(rail.yz*vec2(h,w),a);
 bool closed=t<=0.||t>=1.;
 if(closed)yz=rail.yz*vec2(45.,w)*(t<=0.?1.:-1.);
 float z=yz.y+11.6*k*sin(.014*x+index*.714+3.16*clock);
 vec3 q=vec3(x,y+yz.x,z);
 local=q;
 above=upperBlade(x,u,index-1.);
 angle=vec4(k,cos(a),row,index);
 // Carry the extra edge ink into the artwork coordinates too. Its
 // projection closes sub-pixel gaps in an almost flat group of strips.
 float pad=.79*(1.-smoothstep(.058,.352,k));
 pos=vec4(x,y+rail.y*(45.+pad)*rail.w,rail.z,rail.w);
 float d=1981.1-z;
 q.y+=pad*rail.y*cos(a);
 gl_Position=vec4(q.xy*1980./(FRAME*.5)+2.*jitter*d,d*1.0001-6.,d);
}
