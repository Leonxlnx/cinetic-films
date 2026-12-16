#version 430
in vec2 uv;
out vec4 outColor;
uniform mat4 unproject;
uniform vec3 eye;
uniform float now,night,radius,speed,color,shape,front,pulse,body,read,vanish;
uniform sampler2D song;
uniform int daylight;
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float streak(float x,float w,float aa){
    return (1.-smoothstep(w-aa,w+aa,abs(x)))*min(1.,1.66*w/(aa+.00002));
}
void main(){
    vec4 far=unproject*vec4(uv*2.-1.,1.,1.);
    vec3 dir=normalize(far.xyz/far.w-eye);
    float dist=-eye.y/min(-.0001,dir.y);
    vec2 xz=eye.xz+dist*dir.xz;
    if(daylight!=0)xz=(uv-.5)*vec2(4.,64.);
    float r=length(xz*vec2(1.,.72));
    float q=smoothstep(radius-3.5,radius+1.6,r);
    float wave=1.-smoothstep(front-2.1,front+2.1,r);
    float ice=color*wave;
    float morph=shape*wave;
    vec3 sky=vec3(.0012,.0016,.003)+vec3(.04,.011,.002)*exp(-abs(dir.y+.026)*13.);
    sky=mix(sky,vec3(.00072,.0019,.004)+vec3(.002,.021,.089)*exp(-abs(dir.y+.026)*14.),color);
    vec3 col=vec3(.003,.004,.006);
    float laneScale=mix(1.,.19,morph);
    float z=xz.y;
    float x=abs(xz.x)/laneScale;
    float asy=sign(xz.x);
    float aa=max(.0005,fwidth(x)*.63);
    float lane=floor(x/.29);
    float rnd=hash(vec2(lane,asy));
    float local=mod(x,.29)-.145;
    float velocity=4.8+3.1*rnd;
    float lengthV=2.51+rnd*1.01;
    float raw=(-z*asy+now*speed*velocity+rnd*19.)/lengthV;
    float unit=floor(raw);
    float tag=hash(vec2(unit+41.*asy,lane+17.));
    float offset=.09+tag*.287;
    float distance=(fract(raw)-offset)*lengthV;
    float bend=.013*sin(z*.49+lane*11.+asy*3.11)+.017*(tag-.5);
    float tail=exp(-abs(distance)*(1.56+.83*tag))*smoothstep(-.19,.011,distance);
    tail*=1.-smoothstep(.78,.999,fract(raw));
    float mark=step(.53,fract(z*1.4))*streak(abs(local)-.144,.003,aa);
    float twin=abs(local+bend)-(.038+.015*tag);
    vec3 source=mix(vec3(1.,.029,.001),vec3(1.,.78,.44),step(0.,asy));
    source=mix(source,vec3(.85,.89,1.),step(.83,tag)*step(0.,asy));
    float beam=streak(twin,.007,aa);
    float core=streak(twin,.014,aa)*exp(-abs(distance)*16.);
    vec3 traffic=source*((tail*beam*3.1+core*12.)+.29*tail*exp(-abs(twin)*49.));
    if(daylight!=0){
        // A top view with no perspective, using the same vehicle identities
        // and clock as the beauty camera. Rough reflections filter this plate.
        float band=1.-smoothstep(1.56,1.70,x);
        outColor=vec4(traffic*band*q,1.);
        return;
    }
    vec3 blue=mix(vec3(.081,.21,1.),vec3(.094,.71,1.),step(0.,asy));
    if(ice>.0){
        float beat=texture(song,vec2((lane+.5)/6.,read+z*.00028)).r;
        vec3 score=blue*(.81+.28*beat)*(tail*beam*3.3+core*7.7+.3*tail*exp(-abs(twin)*32.));
        score+=blue*(beam*2.87+.331*exp(-abs(twin)*32.))*beat*beat;
        traffic=mix(traffic,score,ice);
    }
    col+=traffic+.037*mark+vec3(.003,.001,.0005);
    float curb=streak(x-1.6,.026,aa);
    vec3 sunset=mix(vec3(1.,.38,.078),blue,ice);
    col+=sunset*(.14*curb+.21*streak(x-.059,.011,aa));
    float h=abs(fract(z*.57)-.5);
    col+=sunset*curb*exp(-h*24.)*2.;
    if(x>1.684){
        float crossroad=abs(mod(z+.56,1.12)-.56);
        float laneLight=streak(crossroad-.49,.012,aa);
        col=vec3(.008,.006,.003)+sunset*laneLight*exp(-mod(x+now*speed*2.7+floor(z)*.78,1.4)*3.);
        vec3 gloss=vec3(.0014,.003,.012)+blue*(.027+.047*exp(-abs(xz.x)*1.47));
        col=mix(col,gloss,ice);
    }
    col=mix(col,sky,smoothstep(8.,62.,dist));
    if(dir.y>0.)col=sky;
    col*=night*q*(1.-vanish);
    col+=vec3(.00055,.00072,.001);
    outColor=vec4(col,min(340.,dist));
}
