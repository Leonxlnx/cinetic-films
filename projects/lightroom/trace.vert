#version 430
#include "dusk.glsl"
uniform vec3 canvas;
uniform float gain;
in vec2 start,crest,land,jitter;
in float side;
in vec3 tint;
noperspective out float curveY;
noperspective out vec3 hue;
noperspective out float stroke;
const int divisions=9;
vec2 imprint(float t, out vec4 signal){
    // The local lift clock matches the one on the surface of the ten.
    float row=float(start.y>.677);
    float course=mix(.46*(1.-start.y)+.41*(start.x-.13),.497+.654*(start.x-.198),row);
    float lag=.018*cos(start.x*14.+start.y*24.);
    float release=2.478+course*.787-lag+.131*jitter.y;
    float lock=3.831+.413*square(crest.x-.587)*3.2+.276*jitter.x;
    float first=smoothstep(release,lock,t);
    float up=4.116+.486*abs(crest.x-.592)+.229*jitter.y;
    float crossing=smoothstep(up,up+.779+.126*jitter.x,t)*side;
    float valve=5.238+(1.-side)*.369+.319*(land.x*2.-.229)+.112*jitter.y;
    float last=smoothstep(valve,valve+.632+.123*jitter.x,t);
    vec2 print=canvas.xy+(start-.5)*canvas.z;
    vec3 hill=skyRay(crest);
    vec2 echo=capture(vec3(hill.x,-hill.y,hill.z));
    vec2 ridge=mix(echo,crest,crossing);
    vec2 p=mix(mix(print,ridge,first),land,last);
    float i=crest.x;
    float flutter=jitter.y-.5;
    // Curl of the departing letter fragments. The heading of each bundle
    // remains the same as the corresponding section of the real ridge.
    float fling=sin(pi*first);
    p.x+=fling*(.066*sin(i*8.112+first*3.48)+.018*flutter);
    p.y+=fling*(.073*sin(i*14.12+first*3.86)+.044*flutter-.026+.019*side);
    float turn=sin(pi*crossing);
    p.x+=turn*(.027*cos(i*12.+crossing*2.7)+flutter*.021);
    p.y+=turn*.021*sin(i*26.7+crossing*4.3);
    float finish=sin(pi*last);
    p+=finish*vec2(.039*sin(i*13.47+last*4.77)+.013*flutter,
                    .051*sin(i*14.38+last*2.04)+.076*flutter);
    vec3 d=skyRay(p);
    // Homogeneous world point on the moving lake. The reflected point at
    // y=1 goes to infinity exactly where the ray touches the horizon.
    float weight=max(.0,d.y);
    float lift=mix(.044,.018,row)*(1.-smoothstep(.0,.07,first));
    d.y-=weight*lift;
    vec4 projected=emitPosition(d+origin*(1.-weight));
    signal=vec4(smoothstep(release-.033,release+.139,t)*(1.-smoothstep(.722,1.,last)),
                crossing,fling+.9*turn+.64*finish,last);
    return projected.xy/projected.w;
}
void main(){
    float u=float(gl_VertexID/2)/float(divisions);
    float lane=float(gl_VertexID%2)*2.-1.;
    float interval=.086+.141*jitter.x;
    float sampleTime=time-u*interval;
    vec4 action,b;
    vec2 p=imprint(sampleTime,action);
    vec2 prev=imprint(sampleTime-.006,b);
    vec2 vector=(p-prev)*res*.5;
    float speed=length(vector);
    vec2 dir=speed<.00014?normalize(vec2(cos(31.*jitter.y),sin(31.*jitter.y))):vector/speed;
    vec2 normal=vec2(-dir.y,dir.x);
    float crestLock=smoothstep(3.84,4.14,time)*(1.-smoothstep(.0,.234,action.w));
    float quietEdge=crestLock*(1.-smoothstep(.061,.48,speed));
    float width=max(.924,res.x*(.00045+.00045*square(jitter.x)))*(1.+quietEdge*.61);
    float taper=.366+.634*pow(1.-u,.461);
    vec2 edge=normal*lane*taper*width;
    vec2 extension=dir*(1.-2.*u)*(.55+.35*jitter.y+.53*quietEdge);
    gl_Position=vec4(p+(edge+extension)*2./res,0.,1.);
    float sparse=square(jitter.x)*.714+.176;
    // Cool under-reflection, then the original warm tint of the real sky.
    vec3 lake=vec3(.073,.536,1.76);
    vec3 sky=vec3(1.79,.663,.208);
    vec3 dye=mix(lake,sky,.16+.71*action.y+.127*jitter.y);
    vec3 tone=mix(dye,vec3(1.,.989,.884),.53*square(jitter.x));
    float still=1.-smoothstep(.041,.641,speed);
    float amount=mix(.121,.262,action.y)+.105*still+.178*quietEdge;
    amount*=gain*(.81+.41*res.x/1920.);
    hue=tone*mix(vec3(1.),tint,.376)*sparse*amount*action.x;
    stroke=.34+.66*pow(1.-u,1.182);
    curveY=lane;
}
