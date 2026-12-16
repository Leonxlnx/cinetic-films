#version 430
uniform sampler2D icon;
uniform float opacity,pressure,hue;
in vec2 uv;
out vec4 color;
vec3 linear_(vec3 x){return pow(clamp(x,0.,1.),vec3(2.2));}
float rect(vec2 p,vec2 size,float r){
    vec2 h=abs(p)-(size-r);
    return length(max(h,0.))+min(max(h.x,h.y),0.)-r;
}
float bell(float x){return exp(-x*x);}
float cover(float d,float aa){return 1.-smoothstep(-aa,aa,d);}
void main(){
    vec2 p=(uv-.5)*vec2(640.,416.);
    float aa=max(.12,.65*fwidth(p.x));
    float lower=37.-32.*pressure;
    float f=rect(p+vec2(0.,lower),vec2(208.,112.),32.);
    float b=rect(p,vec2(219.,114.),36.);
    float s=rect(p-vec2(0.,8.),vec2(224.,116.),36.);
    float d=rect(p-vec2(4.,24.),vec2(218.,108.),37.);
    float contact=exp(-max(0.,d)*.054);
    float shadow=exp(-max(0.,d)*.028);
    float norm=1.-abs(p.x)/220.;
    vec2 key=(p+vec2(0.,lower))/vec2(416.,224.);
    vec3 accent=mix(vec3(.32,.68,1.),vec3(.59,1.,.51),hue);
    float depth=clamp(f/max(5.,lower),0.,1.);
    float edgeLight=bell((f-1.)/3.);
    vec3 body=vec3(.055,.058,.068)+.047*norm;
    body+=accent*(.03+.1*(1.-depth)+.13*edgeLight);
    vec3 caustic=accent*bell((s+4.)/4.5)*(.16+.48*pressure);
    vec3 shell=vec3(.245,.250,.266)-p.y*.0003;
    shell+=.053*norm;
    shell+=vec3(.108)*bell((f+6.)/4.)+vec3(.33)*bell((f+2.)/1.3);
    shell-=.042*bell((f+15.)/8.);
    shell+=accent*pressure*(.17+.28*bell((f+4.)/4.));
    vec4 raw=texture(icon,key+.5);
    float embossed=texture(icon,key+.5+vec2(0.,.005)).a;
    shell*=1.-.33*embossed;
    shell=mix(shell,vec3(.973,.986,1.),raw.a);
    float shape=cover(min(s,f),aa);
    vec3 ink=mix(vec3(.007)+caustic,body,cover(b,aa));
    ink=mix(ink,shell,cover(f,aa));
    color=vec4(linear_(ink),opacity*mix(.48*shadow+.36*contact,1.,shape));
}
