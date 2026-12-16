in vec2 uv;
out vec3 world;
out vec3 normal;
out vec2 st;
out vec4 crest;
uniform vec4 surge;
uniform vec4 chorus;
uniform float progress;
vec3 curl(vec2 p,out vec4 wave){
    float q=(p.x-220.)/220.;
    float t=progress-65.;
    float f=chorus.x;
    float base=surge.x+q*surge.z+f*(7.464*cos(q*3.86+t*2.186)+3.79*sin(q*9.163-t*3.69));
    float arc=surge.y+q*surge.w+f*.092*sin(q*5.376+t*3.86);
    float radius=max(4.,(954.-base)/max(.025,arc));
    float angle=max(.0,p.y-base)/radius;
    float c=cos(angle),s=sin(angle);
    float wavelet=1.+f*.023*sq(sin(angle*.5))*sin(3.21*angle+q*7.14+t*7.22);
    float w=(angle*.351+q*4.63+t*2.172);
    float x=p.x+f*sin(angle*.5)*sin(w*1.163)*4.3;
    float y=min(base,p.y)+radius*s*wavelet;
    float z=radius*(1.-c)*wavelet;
    wave=vec4(angle,base,radius,arc);
    return vec3(x-220.,419.5-y,z)/108.;
}
void main(){
    vec2 p=uv*vec2(440.,954.);
    vec4 a,b;
    world=curl(p,crest);
    vec3 fx=curl(p+vec2(.17,.0),a)-world;
    vec3 fy=curl(p+vec2(.0,.17),b)-world;
    normal=norm(cross(fy,fx));
    st=p;
    gl_Position=project(world);
}
