// The traveling version moves the time first and preserves a continuous surface.
// The alternate version carries each whole row through an offset drum.
in vec2 domain;
uniform float clock;
uniform int act;
uniform int style;
uniform int mode;
uniform float fold;
uniform mat3 turning;
uniform vec4 glass;
uniform vec2 jitter;
uniform vec2 pitch;
uniform vec2 swaps;
out vec2 uv;
out vec3 local;
out vec4 travel;
float smooth5(float t){
 t=sat(t);return t*t*t*(t*(t*6.-15.)+10.);
}
float bounce(float t){
 float edge=max(t-.9,.0);
 return 1.+.099*exp(-edge*5.73)*sin(edge*14.64)*smoothstep(.76,1.,t);
}
vec3 path(float x,float edge){
 float time=clock;
 float sheet=x/1920.+.5;
 float span=pitch.y*304.;
 float y=act==2?-span:act==0?.0:span;
 float z=.0;
 float size=1.;
 float roll=.0;
 float energy=.0;
 float highlight=.0;
 for(int k=0;k<2;k++){
    bool front=act==k;
    if(!front&&act!=2)continue;
    float start=swaps[k];
    float q=.635*sheet+.235*smoothstep(.204,.35,sheet)+.13*smoothstep(.65,.801,sheet);
    float t=(time-start-(style==0?.531:0.)*clamp(q,-.21,1.229))/(style==0?.441:.724);
    float u=smooth5(t);
    float up=front?1.:-1.;
    float wave=sin(PI*u);
    float onset=smoothstep(-.19,.08,t);
    float tail=1.-smoothstep(.89,1.69,t);
    float carrier=sin(PI*sat(t));
    float glow=onset*tail;
    float registration=bounce(t);
    if(style==0){
        y-=span*up*u*registration;
        z+=up*(187.*wave+81.*carrier);
        roll+=up*(-.527*wave+.161*sin(TAU*u));
        size-=.117*carrier;
        energy+=up*wave;
    }else{
        y-=span*up*(.5-.5*cos(PI*u))*registration;
        z+=up*277.*wave;
        float phase=(sheet-.5)*1.79+.41;
        roll+=up*(.442*cos(phase)-.219)*wave;
        y+=up*38.*sin(phase)*carrier;
        energy+=up*carrier;
    }
    highlight+=up*glow;
 }
 travel=vec4(energy,highlight,size,roll);
 float width=137.*pitch.x*size;
 if(mode==1){
    float s=smooth5(fold+(.069+.068*cos(3.12*x*.001+1.23))*sin(fold*PI));
    float flex=sin(PI*s);
    if(act==1){
       y=mix(.0,span,s);
       width=mix(540.,137.,s);
       z=63.*flex;
    }else{
       float at=smooth5(fold+(.13*float(act==0)-.101)*sin(PI*fold));
       float first=act==2?-994.:-702.;
       y=mix(first,y,at);
       z=-61.*sin(PI*at);
    }
    roll=.211*flex*sin(2.71*x*.001+6.27*fold);
    y+=39.*flex*sin(.00471*x+6.8*fold);
 }
 y+=width*edge*cos(roll);
 z+=width*edge*sin(roll);
 return vec3(x,y,z);
}
void main(){
 local=path(domain.x,domain.y);
 vec3 q=turning*(local-vec3(glass.xy,.0));
 float d=glass.z-q.z;
 uv=vec2(domain.x,domain.y*144.);
 gl_Position=vec4(q.xy*glass.w/(FRAME*.5)+2.*jitter*d,d*1.0001-6.,d);
}
