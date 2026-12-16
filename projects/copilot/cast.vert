#version 430
#include "lens.glsl"
uniform sampler2D atlas;
uniform vec4 die;
uniform vec4 gauge;
uniform int edition;
uniform float unfold,slit,progress,thickness,rounding;
in vec4 section;
in vec4 rim;
out vec3 where;
out vec3 fiber;
out float fold;
flat out int piece;
flat out int face;

float ramp(float v){return smoothstep(0.,1.,v);}
vec2 control(int i,int j){
    vec4 c=texelFetch(atlas,ivec2(i,12+j),0);
    return mix(c.xy,c.zw,ramp(.31));
}
vec2 cubic(int base,float y,int j){
    float k=1.-y;
    return control(base,j)*k*k*k+3.*control(base+1,j)*y*k*k+
           3.*control(base+2,j)*y*y*k+control(base+3,j)*y*y*y;
}
// Shared edges of the lower row. The camera, rear-ink die and first folded
// surface all use the same cubic rulings and physical height correction.
vec3 hinge(float v,int n){
    float j=float(n);
    float k=.5/6.;
    float phase=6.283185*(.5/6.);
    float tilt=sin(phase)*v*v;
    float h=-44.*cos(phase-.73)+103.*v*(1.-v)+12.*cos(v*4.3)-j*14.;
    h+=80.*sin(phase+2.6*v)*v*ramp(.31)+12.*sin(v*4.4)*.41;
    vec3 q=vec3(cubic(n*8,v,n),h);
    q.y+=slit+.41*46.*tilt;
    q.x+=.41*47.*tilt;
    q.z+=.41*182.*tilt;
    q.xy=vec2(960.,540.)+(q.xy-vec2(960.,540.))*(1.-q.z/extent.x);
    float p=ramp(progress);
    float lift=sin(3.14159265*p);
    vec3 plane=vec3(die.xy+(vec2(j,v)-.5)*die.zw,0.);
    plane.x+=lift*(97.*sin(v*3.14159265)-48.*v);
    plane.y-=lift*28.*v;
    plane.y+=(1.-p)*die.w*.48*lift;
    plane.z+=lift*(38.*sin(k*5.)+19.+89.*v);
    return mix(plane,q,p);
}
void main(){
    float u=section.x;
    float v=(section.y-gauge.z)/(gauge.w-gauge.z);
    float size=die.w/(gauge.w-gauge.z);
    piece=int(section.z);
    face=int(section.w);
    vec3 a=hinge(v,0);
    vec3 b=hinge(v,1);
    int h=int(piece==1);
    vec3 t=normalize(hinge(v+.5/72.,h)-hinge(v-.5/72.,h));
    vec3 x=normalize(vec3(t.y,-t.x,0.));
    vec3 z=normalize(cross(x,t));
    float delay=1.84*float(h);
    float stepper=smoothstep(45.35+delay,57.66+delay,unfold);
    float angle=1.614*stepper*float(piece);
    vec3 pivot=h==0 ? a : b;
    float slide=0.;
    if(edition>=4&&piece!=0){
        // Bring each leaf exactly edge-on at this camera, even as the rib
        // curves underneath it. Otherwise one digit lingers over the fold.
        vec3 eye=aim+transpose(turn)*vec3(0.,0.,extent.x);
        vec3 ray=normalize(eye-pivot);
        float heading=atan(dot(ray,x),dot(ray,z));
        float delta=edition==4 ? .35 : (edition==5 ? .42 : .95);
        float lead=delta*float(h);
        stepper=smoothstep(43.6+lead,55.72+lead,unfold);
        angle=(1.57079632679*float(piece)+heading)*stepper;
        // The hinge itself curves. Include the sightline's component along
        // its tangent so even the far corner lands back on that same edge.
        float reach=max(.01,length(vec2(dot(ray,x),dot(ray,z))));
        slide=-float(piece)*dot(ray,t)/reach*pow(stepper,1.9);
    }
    vec3 dir=normalize(x*cos(angle)-z*sin(angle)+t*slide);
    float delta=u-(h==0 ? gauge.x : gauge.y);
    vec3 pt=pivot+dir*(delta*size);
    if(piece==0){
        pt=mix(a,b,(u-gauge.x)/(gauge.y-gauge.x));
        dir=normalize(b-a);
    }
    vec3 front=normalize(cross(dir,t));
    vec3 down=normalize(cross(front,dir));
    vec3 rolled=(rim.x*dir+rim.y*down)*rounding;
    float w=rim.z*thickness+rim.w*rounding;
    where=pt+size*(rolled-w*front);
    // Keep the new ink in front of the registered first sheet by 0.06 px.
    where.z+=.06;
    fiber=vec3(section.xy,w/max(.0001,thickness));
    fold=edition>=4 ? 1.614*stepper : abs(angle);
    gl_Position=project(where);
}
