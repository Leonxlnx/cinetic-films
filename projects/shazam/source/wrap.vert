in vec2 uv;
uniform vec4 folder;
uniform vec4 board;
uniform vec2 wings;
uniform float progress;
out vec3 world;
out vec3 normal;
out vec2 st;
flat out int panel;
void main(){
    panel=gl_InstanceID;
    float width=board.x;
    float R=board.y;
    float bend=board.z;
    float hinge=folder.w;
    float u=uv.x;
    float v=uv.y;
    vec3 local=vec3((uv-.5)*width,-R);
    vec3 N=vec3(.0,.0,1.);
    st=vec2(u,1.-v);
    if(panel==1||panel==5||panel==6||panel==7){
        float rim=.0;
        if(panel==5){u=1.;rim=uv.x-.5;}
        if(panel==6){v=.0;rim=uv.y-.5;}
        if(panel==7){v=1.;rim=uv.y-.5;}
        float k=bend+.038*bend*(v-.5);
        float a=hinge+k*u;
        float reach=abs(k)<.00002 ? u*cos(hinge) : (sin(a)-sin(hinge))/k;
        float height=abs(k)<.00002 ? u*sin(hinge) : (cos(hinge)-cos(a))/k;
        float curl=sin(u*PI)*bend*bend*.098*(v-.5);
        local=vec3(-width*.5-R*sin(hinge)-width*reach,(v-.5)*width,
                    -R*cos(hinge)+width*height+curl);
        N=vec3(-sin(a),-.016*bend,-cos(a));
        local+=N*rim*.013;
        if(panel==5)N=vec3(-cos(a),.0,sin(a));
        if(panel==6||panel==7)N=vec3(0.,2.*v-1.,0.);
        st=vec2(u,1.-v);
    }else if(panel==2){
        float a=hinge*u;
        local.x=-width*.5-R*sin(a);
        local.z=-R*cos(a);
        N=vec3(-sin(a),.0,-cos(a));
    }else if(panel==3||panel==4||panel==8||panel==9){
        bool low=panel==3||panel==8;
        float a=low?wings.x:wings.y;
        float side=low?-1.:1.;
        float radius=R*.793;
        float tilt=panel>7?a*v:a;
        float len=panel>7?.0:v*.391;
        local.x=(u-.5)*(width-.032-len*.712);
        local.y=(width*.5+radius*sin(tilt)+len*cos(tilt))*side;
        local.z=-R+radius*(1.-cos(tilt))+len*sin(tilt);
        N=vec3(.0,side*sin(tilt),-cos(tilt));
    }
    world=folder.xyz+local;
    normal=norm(N);
    gl_Position=project(world);
}
