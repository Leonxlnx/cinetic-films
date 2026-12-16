// The last counter in FOX opens directly on the sunburst. The four lower
// rules then lift the concert frequency plot through the orange negative.
in vec2 st;
out vec4 fragColor;
uniform vec2 jitter;
uniform int cut;
uniform float edge;
uniform sampler2D fromPlate;
uniform sampler2D toPlate;
void main(){
 vec2 uv=st-jitter;
 vec2 p=(uv-.5)*FRAME;
 vec3 a=texture(fromPlate,st).rgb;
 vec3 b=texture(toPlate,st).rgb;
 vec3 color;
 float t=edge;
 if(cut==0){
    float close=smoothstep(2.562,3.094,t);
    float first=.0;
    float dilation=exp(close*close*2.868);
    vec2 q=turn(p,close*.267)/dilation;
    float impact=.42*exp(-(t-1.664)*6.418)*cos(21.5*(t-1.664));
    float pitch=.098+.032*cos(t*2.7)+.143*impact;
    vec2 r=turn(q,pitch);
    r.y+=76.;
    r/=1.-.076*impact;
    float swing=.00413*r.x-2.861*t-.196;
    r.y+=(42.+48.*impact)*sin(swing+.00071*r.y)*(.917+.427*sat(abs(r.y)*.00169));
    r.x-=18.*sin(.00462*r.y+2.18*t);
    r=mix(r,q+vec2(461.,.0),close);
    // The four original strokes open onto the sun through the inside of
    // the printed O in FOX. aperture.py measures its two radii after slant.
    vec2 z=r-vec2(461.588,.0);
    z.x+=z.y*.076;
    float expose=smoothstep(2.437,2.742,t);
    float blow=.84*smoothstep(2.973,3.121,t);
    float angle=-7.03*(t+.658);
    vec2 tracer=.74*vec2(42.25,98.5)*vec2(cos(angle),sin(angle))*(1.-expose);
    vec2 hit=abs(z-tracer);
    vec2 unit=vec2(hit.x/42.25,max(.0,hit.y-23.5*expose)/75.);
    float dist=.372*(pow(pow(unit.x,2.3)+pow(unit.y,2.3),1./2.3)-expose)-blow;
    float cover=aa(dist);
    float stripe=aa(abs(dist)-.032);
    color=mix(a,b,cover);
    color=mix(color,vec3(1.,.923,.724),stripe*.87);
 }else{
    float p1=smoothstep(5.723,6.303,t);
    float bends=sin(PI*p1);
    float lane=601.-p1*1384.+127.*sin(p.x*.005-t*6.2)*bends;
    float distance=p.y-lane;
    float cover=smoothstep(-1.6,1.6,distance);
    float ruler=lines(distance,7.+5.*bends,27.);
    float ink=ruler*aa(abs(distance-39.)-50.);
    color=mix(a,b,cover);
    color=mix(color,vec3(.83,.976,.481),ink);
 }
 fragColor=vec4(color,1.);
}
