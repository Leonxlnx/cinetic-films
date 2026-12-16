in vec2 uv;
out vec3 world;
out vec3 normal;
out float foam;
uniform float breaker;
uniform float splash;
void wave(inout vec3 p,inout vec2 n,vec2 x,vec2 d,float length,float amp,float phase){
    float k=6.2831853/length;
    float t=dot(d,x)*k-sqrt(k*9.81)*sec+phase;
    p.y+=amp*sin(t);
    n+=amp*k*d*cos(t);
    p.xz+=.42*amp*d*cos(t);
}
void main(){
    float z=.028+115.*pow(uv.y,3.8);
    // Octic distribution widens the apron at oblique camera angles.
    float x=uv.x*(z*(1.71+3.46*sq(sq(sq(uv.x))))+1.92);
    vec3 p=vec3(x+eye.x,0.,eye.z-z);
    vec2 old=p.xz;
    vec2 n=vec2(0.);
    float a=1.+.27*breaker;
    wave(p,n,old,vec2(.274,.961),4.,.078*a,1.78);
    wave(p,n,old,vec2(-.65,.76),2.1,.035*a,1.2);
    wave(p,n,old,vec2(.913,.41),.844,.014,2.7);
    wave(p,n,old,vec2(.497,.868),.396,.009,.4);
    wave(p,n,old,vec2(-.498,.86),.242,.0046,4.2);
    float d=old.y-.95-.94*old.x+.17*sin(old.x*3.-sec*2.);
    float bell=exp(-d*d*.8);
    p.y+=breaker*bell;
    n+=breaker*bell*(-1.6*d)*vec2(-.94,1.);
    float churn=0.;
    for(int i=0;i<4;i++){
        vec4 foot=feet[i];
        vec2 delta=(old-foot.xy)*vec2(1.25,2.4);
        float r=length(delta);
        float puff=foot.w;
        float hollow=exp(-r*r*5.);
        float lip=exp(-sq((r-.85)*4.1));
        float w=sin(r*9.-sec*7.+float(i)*.83);
        float drop=(.069+.082*puff)*foot.z;
        float rise=(.044+.069*puff)*foot.z;
        p.y+=rise*lip+foot.z*(.027*w*exp(-r))-hollow*drop;
        n+=vec2(1.25,2.4)*delta/max(.012,r)*(10.*r*drop*hollow-33.*(r-.85)*lip*rise+.177*foot.z*exp(-r)*cos(r*9.-sec*7.+float(i)*.83));
        churn+=rise*lip*8.;
    }
    float wake=exp(-.82*abs(old.x)-2.4*abs(old.y+6.12*warmth));
    p.y+=splash*wake*(sin(old.x*9.+old.y*6.-sec*12.)*.14+.10);
    foam=churn+splash*wake+breaker*bell*.62+max(0.,p.y*.84);
    normal=vec3(-n.x,1.,-n.y);
    world=p;
    gl_Position=project(p);
}
