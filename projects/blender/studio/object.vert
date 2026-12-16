#version 330
// SHARED
in vec3 at;
in vec3 normal;
in vec2 grid;
in vec4 meta;  // material, mechanism, stage, feature
in float param;
uniform vec3 size;
uniform float unfold;
centroid out vec3 P;
centroid out vec3 N;
centroid out vec3 rest;
centroid out vec2 coords;
flat out vec4 info;
flat out float index_;
void main(){
    int mech=int(meta.y+.5);
    int tag=int(meta.w+.5);
    vec3 p=at,n=normal;
    bool gone=meta.z>phase;
    if(tag==3 && param>=timing.z)gone=true;
    if(gone){gl_Position=vec4(3.,3.,3.,1.);return;}
    if(tag==1){
        vec3 h=vec3(56.,15.75,34.);
        vec3 corner=sign(at)*h;
        p=sign(at)*size+(at-corner)*timing.w;
    }
    if(tag==18 && operation.y>1.5){
        vec2 d=p.xz-MOUNT;
        float radius=length(d);
        if(radius<28. && radius>.1){
            float r=mix(30.35,radius,operation.z);
            p.xz=MOUNT+d*r/radius;
            p.y=mix(-20.45,p.y,operation.w);
        }
    }
    if(mech==1){
        p.xz=rotate2(p.xz-MOUNT,action.z)+MOUNT;
        n.xz=rotate2(n.xz,action.z);
    }
    if(mech==2)p.y-=action.x;
    if(mech==3 || mech>=20)p.y-=action.x+action.y;
    if(mech==4)p.z-=action.w;
    if(mech==5){
        p.xy=rotate2(p.xy-vec2(33.,0.),timing.y)+vec2(33.,0.);
        n.xy=rotate2(n.xy,timing.y);
    }
    if(mech>=20){
        float phi=float(mech-20)*TAU/9.;
        vec2 axis=MOUNT+14.75*vec2(cos(phi),sin(phi));
        p.xz=rotate2(p.xz-axis,timing.x)+axis;
        n.xz=rotate2(n.xz,timing.x);
    }
    if(unfold!=0. && meta.z>=3.0 && meta.z<7.0){
        float lead=smoothstep(2.94,7.0,meta.z);
        p.y-=unfold*lead;
    }
    if(tag==4 && extend<1.)p.y=mix(-15.9,p.y,extend);
    if(tag==5 && extend<1.)p.y=mix(-17.,p.y,extend);
    P=p;N=n;rest=at;coords=grid;info=meta;index_=param;
    vec3 v=p-target;
    float z=dist-dot(v,ez);
    vec2 pp=vec2(dot(v,ex),-dot(v,ey));
    vec2 xy=(origin*2./res-1.)*z + pp*(2.*focal/res);
    gl_Position=vec4(xy,((FAR+NEAR)*z-2.*FAR*NEAR)/(FAR-NEAR),z);
}
