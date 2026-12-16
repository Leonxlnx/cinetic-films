#include <dawn>
#include <letters>
#include <brand>
uniform sampler2D skyPast;
vec3 invitationLead(vec3 col,vec2 p,float f){
    float wordOn=ss(904.,926.,f);
    float extend=curve(926.,956.,f,1.86);
    float exit0=ss(990.,1012.,f);
    float markOn=ss(899.,921.,f);
    float span=limits(0).x;
    float w=limits(1).x;
    float gap=.249*90.;
    float mag=1.-.084*land(920.,981.,f,1.63)-.037*exit0;
    vec2 q=p/mag;
    float release=exit0*98.;
    float x=69.-(w+.5*gap)*extend;
    float y=-48.-release;
    vec2 base=q-vec2(x,y);
    float mask=ss(902.,921.,f-.024*base.x)*(1.-ss(993.,1007.,f-.014*base.x));
    float soft=(1.-mask)*7.94;
    float title=caption(base+vec2(.0,-22.*(1.-wordOn)),0,soft);
    vec3 daylight=mix(vec3(.881,.911,1.),vec3(.998,1.,1.),ss(-221.,123.,base.x));
    col=mix(col,daylight,title*mask);
    float a=ss(930.,946.,f-.015*(p.x-178.));
    float b=ss(994.,1010.,f-.011*(p.x-178.));
    vec2 right=base-vec2(span+w+gap,22.*(1.-a)-18.*b);
    float alignPt=limits(0).z-limits(1).z;
    right.y-=alignPt;
    float t=a*(1.-b);
    float type=caption(right,1,7.69*(1.-t));
    col=mix(col,vec3(.916,.958,.993),type*t);
    vec2 shape=q-vec2(x-span-84.,y+6.-(1.-markOn)*44.);
    float alpha=markOn*(1.-ss(991.,1006.,f));
    col=brandPrint(col,shape,13,113.1*(.73+.27*markOn),alpha,3.4*(1.-alpha));
    return col;
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    float move=curve(882.,936.,f,1.76);
    float punch=win(896.,911.,919.,963.,f);
    float lift=ss(971.,1025.,f);
    float mag=mix(1.02,1.074,move)+.528*punch-.117*lift;
    float roll=-.134*punch;
    vec2 q=rot(roll)*p/mag+vec2(55.-155.*punch,182.-133.*move+64.*lift);
    vec3 art=nearDawn(q,f,move,1080./(mag*size.y),.0);
    vec3 col=shoulder(art);
    if(f<923.){
        vec3 input0=textureLod(skyPast,st,.0).rgb;
        vec2 g=p-vec2(.0,1350.);
        float d=length(g)-1190.;
        float lightning=ss(866.,901.,f-.008*abs(p.x));
        float here=ss(902.,920.,f)*ss(902.,923.,f);
        float flame=exp(-abs(d)/max(1.,66.+191.*ss(868.,908.,f)));
        float weight=ss(870.,893.,f)*(1.-ss(893.,907.,f));
        float burn=ss(872.,902.,f-.0115*p.x-.009*abs(d));
        float fog=ss(891.,911.,f-.002*p.x);
        vec3 c=max(input0-.127-.22*vec3(.017,.2,1.),.0);
        col=mix(input0,col,max(fog,burn*(.41+.59*flame)));
        col+=.39*weight*c;
    }
    col=invitationLead(col,p,f);
    col+=.0097*(grain(gl_FragCoord.xy+f*.132)-.5);
    fragColor=vec4(col,1.);
}
