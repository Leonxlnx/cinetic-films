#version 430
uniform vec2 shiftClip;
in vec3 vertex;
in vec2 rim;
uniform vec3 eye,axis,head,up;
uniform float lens,clock,stock;
uniform int count;
out vec3 where;
out vec4 detail;
out vec2 uv;
out vec3 paper;
flat out int signature;
flat out float side;
float rand(float x){return fract(sin(x*133.723+981.33)*43658.534);}
float bell(float x){return exp(-x*x);}
void main(){
    int k=gl_InstanceID;signature=k;
    float row=float(k);
    float v=(row+vertex.y)/float(count);
    float s=(row+.5)/float(count);
    float x=vertex.x;
    float z=vertex.z;
    float t=clock-25.;
    float phase=t-.36*x-.12*v;
    float open=smoothstep(.43,1.46,phase);
    float wind=smoothstep(.12,.79,t);
    float fan=bell((t-1.159)/.623);
    float linger=smoothstep(1.38,1.87,t)*(1.-smoothstep(3.21,4.04,t));
    float kick=t-1.153+.431*(s-.5);
    float turn=bell((t-3.68)/.34);
    float flare=wind*(.123*fan+.009*linger+.126*turn);
    float outstretch=(.161*fan+.023*linger+.053*turn)*wind;
    float recoil=wind*exp(-kick*kick*5.87);
    float book=wind*min(1.0,12.*(1.-s));
    float layer=rand(row+55.98)-.5;
    float sx=flare*(sin(10.*s+2.18*t)+.21*sin(17.2*s-.51*t))+.00141*(rand(row)-.5);
    float sz=outstretch*(sin(6.01*s+1.55*t-.68*x)+.153*cos(21.3*s-1.72*t+.31*x));
    float wave=.034*wind*fan*sin(x*3.491-6.15*t+3.46*v)+.009*wind*sin(5.34*v+.792*x+t*2.7)*linger;
    wave+=.046*wind*turn*sin(x*3.386-4.47*t+3.*v);
    float irregular=(rand(row+210.)-.5)*.002+sin(11.*x+row*77.21)*.00031;
    sz+=irregular*wind;
    float fray=.00028*wind*sin(83.4*v+3.*x)*sin(21.*x+34.8*v);
    float drift=.91*recoil+.31*turn;
    sz+=drift*(.037*sin(42.*s+.65*sin(17.2*s)+t*7.)+.054*layer);
    sx+=drift*.056*layer+.0042*wind*layer;
    wave*=clamp((1.-v)*2.1,0.,1.);
    float level=1.-(1.-smoothstep(.0,.44,s))*smoothstep(27.948,28.483,clock);
    vec3 loc=vec3(x+sx*book*level,(wave+fray)*level-v*stock,z+sz*level);
    if(rim.x>2.)loc.y+=.000149;
    if(k==0&&vertex.y<.2&&rim.y>.1)loc.y-=.0028;
    where=loc;
    detail=vec4(s,vertex.y,rim.y,open);
    side=rim.x;
    paper=vec3(fan,linger,turn);
    uv=side>2.?vec2(x*.5+.5,.5-z/1.125):vec2(x*.5+.5,v);
    vec3 d=loc-eye;
    float depth=dot(d,head);
    gl_Position=vec4(dot(d,axis)*lens,dot(d,up)*lens*1.7777778,
                     ((65.+.024)*depth-2.*.024*65.)/(65.-.024),depth);
    gl_Position.xy+=shiftClip*gl_Position.w;
}
