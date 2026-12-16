#version 430
in vec2 uv;
out vec4 outColor;
uniform mat4 unproject;
uniform vec3 eye;
uniform float now,night,radius,speed,defocus;
float sat(float v){return clamp(v,0.,1.);}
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
    vec3 ground=eye+dist*dir;
    vec2 xz=ground.xz;
    float r=length(xz*vec2(1.,.72));
    float q=smoothstep(radius-3.5,radius+1.6,r);
    vec3 sky=vec3(.0012,.0016,.003)+vec3(.04,.011,.002)*exp(-abs(dir.y+.026)*13.);
    vec3 color=vec3(.005,.005,.006);
    float x=abs(xz.x);
    float z=xz.y;
    float aa=max(.0005,fwidth(x)*.68);
    float asy=sign(xz.x);
    float local=mod(x,.29)-.145;
    float lane=floor(x/.29);
    float rnd=hash(vec2(lane,asy));
    float lengthV=2.74+rnd*1.2;
    float autoV=mod(-z*asy+now*speed*(4.4+3.1*rnd)+rnd*19.+.18,lengthV)-.18;
    float tail=exp(-abs(autoV)*(1.55+.6*rnd))*smoothstep(-.153,.038,autoV);
    float mark=step(.53,fract(z*1.4))*streak(abs(local)-.144,.003,aa);
    float twin=abs(local)-.044;
    vec3 source=mix(vec3(1.,.032,.003),vec3(1.,.78,.44),step(0.,asy));
    float beam=streak(twin,.007,aa);
    float core=streak(twin,.014,aa)*exp(-abs(autoV)*16.);
    vec3 traffic=source*((tail*beam*3.4+core*12.)+.37*tail*exp(-abs(twin)*49.));
    color+=traffic+.028*mark+vec3(.003,.001,.0005);
    float curb=streak(x-1.6,.026,aa);
    color+=vec3(1.,.42,.09)*(.13*curb+.19*streak(x-.059,.011,aa));
    float h=abs(fract(z*.57)-.5);
    color+=vec3(1.,.23,.045)*curb*exp(-h*24.)*2.;
    if(x>1.684){
        float crossroad=abs(mod(z+.56,1.12)-.56);
        float laneLight=streak(crossroad-.49,.012,aa);
        color=vec3(.008,.006,.003)+vec3(.92,.24,.057)*laneLight*exp(-mod(x+now*speed*2.7+floor(z)*.78,1.4)*3.);
    }
    color=mix(color,sky,smoothstep(8.,62.,dist));
    if(dir.y>0.)color=sky;
    color*=night*q;
    color+=vec3(.00055,.00072,.001);
    outColor=vec4(color,min(340.,dist));
}
