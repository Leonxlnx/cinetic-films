#version 430
#include ball
out vec2 q;
out vec3 base;
out float alpha;
out float thickness;
out float curl;
uint hash(uint x){
    x^=x>>16u;x*=0x7feb352du;x^=x>>15u;
    x*=0x846ca68bu;x^=x>>16u;return x;
}
float rand(uint x){return float(hash(x))*(1./4294967295.);}
void main(){
    uint id=uint(gl_InstanceID);
    float y=rand(id*211u+1u)*2.-1.;
    float az=rand(id*233u+9u)*6.2831853;
    float r=sqrt(max(0.,1.-y*y));
    vec3 p=vec3(r*cos(az),y,r*sin(az));
    vec3 n=world(p);
    vec3 eye=normalize(vec3(0.,0.,lens)-deform(n));
    vec3 normal=normalize(undeform(n));
    float face=dot(normal,eye);
    vec3 tangent;
    float sd=seamDistance(p,tangent);
    float d=abs(sd);
    if(face<-.1||d<.036||clearance(n)<-.004){
        gl_Position=vec4(3,3,3,1);return;
    }
    float k=rand(7u+id*197u);
    float a=rand(71u+id*113u)*6.2832;
    vec3 drift=vec3(-sin(az),0.,cos(az));
    vec3 axis=drift*cos(a)+cross(p,drift)*sin(a);
    float detail=pileDetail();
    // Some ends curve over the edge of the rubber seam.
    axis=mix(axis,-tangent*sign(sd),.43*detail*(1.-smoothstep(.047,.079,d)));
    float glintAmt=rand(id*193u+11u);
    float stretch=(.006+(.007+.035*pow(k,9.))*rand(23u+id*131u));
    vec3 direction=world(axis)*(.009+.025*glintAmt*glintAmt)*(1.+.08*detail);
    float seed=rand(211u+id*11u);
    vec3 tail=n*.998-direction*.43;
    vec3 tip=n*(1.+stretch)+direction*.57;
    if(lift<.18){
        // Sweep nap radially away from the contact and lie it down.
        float press=(1.-smoothstep(.0,.083,clearance(n)))*min(1.,indentation()*22.);
        vec3 side=n-up*dot(n,up);
        tip+=side*(.033*press);
        float height=radii().y;
        tail+=up*max(.0,-clearance(tail)+.0001)/height;
        tip+=up*max(.0,-clearance(tip)+.0004)/height;
    }
    vec2 begin=project(tail);
    vec2 end=project(tip);
    vec2 dv=end-begin;
    float length2D=length(dv);
    vec2 norm=vec2(-dv.y,dv.x)/max(.001,length2D);
    vec2 coords=vec2((gl_VertexID==1||gl_VertexID==2||gl_VertexID==4)?1.:0.,(gl_VertexID==2||gl_VertexID==4||gl_VertexID==5)?1.:-1.);
    float pixel=1920./res.x;
    float width=(.00055+.0009*seed)*sphere.z;
    curl=(rand(id*137u+13u)-.5)*(.0042+.0013*detail)*sphere.z/pixel;
    q=vec2(coords.x,coords.y*(width/pixel+1.15+abs(curl)));
    vec2 pos=mix(begin,end,coords.x)+q.y*pixel*norm;
    thickness=max(.23,width/pixel);
    float shade=rand(21u+id*149u)-.4;
    base=glint(normal,eye,ground(n))+shade*(.31+.041*detail)+vec3(.0,.015,.022);
    base+=vec3(.14,.08,.23)*(1.-smoothstep(.0,.3,abs(face)));
    alpha=smoothstep(-.10,.004,face)*mix(.91,.42+.074*detail,smoothstep(.1,.45,face));
    alpha*=smoothstep(.034,.048,d)*(.51+.45*seed)*min(1.,length2D/pixel);
    gl_Position=vec4((pos/vec2(1920.,1080.))*2.-1.,0.,1.);
}
