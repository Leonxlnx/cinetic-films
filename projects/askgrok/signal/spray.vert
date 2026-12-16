uniform sampler2D paths;
uniform sampler2D salt;
uniform float frame;
uniform int scatter;
uniform int steps;
uniform vec2 size;
uniform float quick;
out vec2 st;
out vec3 dye;
out float lift;

float ease(float a,float b,float t){
    float u=clamp((t-a)/(b-a),0.,1.);return u*u*(3.-2.*u);
}
vec4 readPath(float t,int id){
    float s=clamp((t-408.)*4.,.0,1375.);
    return mix(texelFetch(paths,ivec2(id,int(s)),0),texelFetch(paths,ivec2(id,int(s)+1),0),fract(s));
}
vec3 locate(float time,int id,float r,float a){
    vec3 n=readPath(time,id).xyz;
    vec3 tx=readPath(time,id+2).xyz;
    vec3 ty=readPath(time,id+4).xyz;
    return n+r*(cos(a)*tx+sin(a)*ty);
}
vec3 film(vec3 p){
    float f=1536./(1536.-p.z);
    return vec3(p.xy*f,f);
}
void main(){
    int j=gl_InstanceID;
    int id=j%2;
    int line=j/2;
    float signum=2.*float(id)-1.;
    ivec2 address=ivec2(j%256,j/256);
    vec4 random=texelFetch(salt,address,0);
    vec4 more=texelFetch(salt,address+ivec2(0,193),0);
    float k=float(gl_VertexID%2);
    float density=1080./size.y;
    bool snow=scatter==1;
    float u=snow ? random.x : float(gl_VertexID/2)/float(steps);
    float len=mix(27.,46.,more.y);
    float lag=(1.-sqrt(max(0.,1.-u)))*len;
    float t=frame-lag;
    float strength=ease(447.,450.,t)*ease(522.,494.,frame)*ease(1.,.27,u);
    vec3 cool=mix(vec3(.073,.51,1.08),vec3(.11,1.1,.82),more.w);
    vec3 violet=mix(vec3(.084,.121,1.),vec3(.396,.216,1.),random.y);
    vec3 pink=mix(vec3(.99,.026,.64),vec3(1.,.148,.33),random.y);
    vec3 lum=mix(cool,id==0 ? violet:pink,ease(457.,497.,frame+signum*3.));
    float orbit=(t-449.)*.085*signum;
    float a=random.z*6.2831853+orbit+.37*sin(t*.127+more.y*6.23)+u*1.1;
    float opening=ease(449.,467.,t)*ease(516.,486.,t);
    float spread=(7.+48.*opening)*(.15+1.28*pow(more.x,1.17))*(.09+1.11*ease(0.,.63,u))*ease(448.,467.,t);
    float r=spread*(1.+.26*sin(t*.33+more.w*6.28));
    if(snow)r*=.67+1.87*pow(more.z,1.61);
    if(!snow&&line<3)r*=.16;
    vec3 p=locate(t,id,r,a);
    vec3 q=film(p);
    vec2 tangent=film(locate(t+.07,id,r,a)).xy-film(locate(t-.07,id,r,a)).xy;
    vec2 dir=normalize(tangent+vec2(.0001));
    vec2 normal=vec2(-dir.y,dir.x);
    float blur=.00072*abs(p.z-125.)*q.z;
    vec2 xy;
    if(snow){
        vec2 uv=vec2(k,float(gl_VertexID/2))*2.-1.;
        float radius=(.36+.99*pow(random.w,4.0))*sqrt(q.z);
        float effective=max(radius+blur*more.z,.69*density);
        float extent=effective*(1.+1.9*pow(more.y,1.8)*ease(0.,3.2,length(tangent)));
        xy=q.xy+(uv.x*dir*extent+uv.y*normal*effective)*2.34;
        st=uv*2.35;
        float grit=1.-.6*pow(abs(sin(more.y*5.5+t*.33)),2.);
        float coeff=.166+2.99*pow(random.w,5.);
        lift=coeff*strength*grit*radius/effective;
        dye=mix(lum,vec3(1.),.18*more.w);
    }else{
        float radius=(.211+.865*pow(random.w,4.))*sqrt(q.z);
        float width=max(radius+blur*.37,density*.58);
        if(line==0){width=max(13.*q.z,density);radius=width*.015;}
        if(line==1){width=max(43.*q.z,density);radius=width*.0041;}
        float v=2.*k-1.;
        xy=q.xy+v*normal*width*2.4;
        st=vec2(.0,v*2.4);
        lift=(.169+1.21*pow(more.w,1.5))*strength*radius/width;
        if(line<2)lift=strength*(line==0?.106:.024);
        if(line==2)lift+=1.02*strength;
        dye=lum*(.68+.46*sin(t*.187+random.y*14.));
    }
    gl_Position=vec4(xy/vec2(960.,540.),.0,1.);
}
