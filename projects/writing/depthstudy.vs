in vec3 inkPos;
in vec2 tangent;
out vec3 surfaceNormal;
out vec3 place;
out vec3 at;
uniform mat3 spin;
uniform vec3 move;
uniform vec3 eye;
uniform float lens;
uniform vec2 focus;
uniform float leftX;
uniform float em;
uniform vec3 relief;
uniform float sway;
uniform vec4 dotDisk;
void main(){
    float d=inkPos.z;
    // The full stop has its own, shorter relief. The letter and dot share
    // the same face and perspective, but their widths vary greatly.
    float swing=sway;
    if(dotDisk.z>.0 && distance(inkPos.xy,dotDisk.xy)<dotDisk.z){
        if(dotDisk.w>0.)d*=dotDisk.w;
        else{
            vec3 start=spin*vec3(dotDisk.xy*em+vec2(leftX,0.),0.)+move-eye;
            vec3 end=start+spin*relief;
            vec2 shift=lens*(end.xy/(lens-end.z)-start.xy/(lens-start.z));
            d*=min(1.,-dotDisk.w*em/max(.01,length(shift)));
            swing=0.;
        }
    }
    vec3 surface=vec3(inkPos.xy*em+vec2(leftX,0.),0.);
    vec3 p=surface+relief*d;
    p.xy+=swing*vec2(d*(1.-d)*(-.12*surface.y-76.),(d-.5*d*d)*(.12*surface.x+34.));
    vec3 travel=relief+swing*vec3((1.-2.*d)*(-.12*surface.y-76.),(1.-d)*(.12*surface.x+34.),0.);
    vec3 axis=vec3(tangent,0.)+swing*vec3(-.12*tangent.y*d*(1.-d),.12*tangent.x*(d-.5*d*d),0.);
    surfaceNormal=spin*cross(axis,travel);
    place=spin*p+move;
    at=inkPos;
    p=place-eye;
    float w=lens-p.z;
    gl_Position=vec4((p.xy*lens+focus*w)/vec2(960.,540.),-p.z*.345,w);
}
