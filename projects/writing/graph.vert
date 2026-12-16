in vec2 cell;
out vec2 tex;
out vec2 world;
out float compression;
uniform vec2 origin;
uniform vec2 extent;
uniform vec2 stop;
uniform vec2 radial;
uniform vec2 sweep;
uniform vec2 optical;
uniform vec2 pan;
uniform float angle;
uniform float zoom;
uniform float arc;
uniform float tilt;
uniform int mode;
vec2 rotate(vec2 p,float a){return vec2(cos(a)*p.x-sin(a)*p.y,sin(a)*p.x+cos(a)*p.y);}
void main(){
    tex=cell;
    compression=0.;
    vec2 p=origin+rotate((cell-.5)*extent,tilt);
    if(mode==1){
        // A selected fragment tightens from its leading edge until it fits in its period.
        float lead=mix(cell.x,1.-cell.x,step(.0,arc));
        float a=smoothstep(.0,.68,sweep.x-lead*.32);
        float b=pow(a,1.52);
        float height=(cell.y-.5)*extent.y;
        vec2 base=p-vec2(0.,height);
        float d=distance(base,stop);
        vec2 axis=base-stop;
        vec2 v=vec2(-axis.y,axis.x)/max(.001,d);
        vec2 q=mix(base,stop,b)+v*(b-b*b)*(arc*.71+axis.y*.29);
        q+=vec2(.0,height)*(1.-b)*(1.-b);
        p=q;
        compression=a;
    }
    if(mode==2){
        float phase=(p.x-stop.x)/extent.y;
        float gate=exp(-phase*phase*9.)*sweep.x;
        p.y-=gate*extent.y*.103;
        p.x+=gate*(p.x-stop.x)*.16;
        compression=gate;
    }
    if(mode==3){
        float dist=length((p-stop)/radial);
        float force=exp(-dist*dist)*sweep.x;
        p=stop+(p-stop)*(1.+force*.16);
        compression=force;
    }
    world=p;
    p=rotate(p-pan,angle)*zoom+optical;
    gl_Position=vec4(p/vec2(960.,540.),.0,1.);
}
