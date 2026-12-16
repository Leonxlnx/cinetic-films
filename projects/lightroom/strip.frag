#version 430
#include "loupe.glsl"
in vec2 uv;
out vec4 color;
uniform sampler2D pane,day,dusk,water,graph,bar,cursor;
uniform vec3 field;
uniform vec2 res;
uniform vec4 pointer;
uniform vec4 action;
uniform vec3 stateAt;
uniform int state;
uniform float time;
vec3 linearLight(vec3 c){
    return mix(c/12.92,pow(max((c+.055)/1.055,vec3(0.)),vec3(2.4)),step(vec3(.04045),c));
}
float inside(float d,float px){return 1.-smoothstep(-.56*px,.56*px,d);}
float box(vec2 p,vec2 span){return max(abs(p.x)-span.x,abs(p.y)-span.y);}
float segment(vec2 v,vec2 a,vec2 b){
    vec2 d=b-a;
    return length(v-a-d*clamp(dot(v-a,d)/dot(d,d),0.,1.));
}
vec3 exposure(vec2 doc,vec3 bg){
    vec2 p=(doc-vec2(858.,43.))/vec2(286.,120.);
    if(box(p-.5,vec2(.5))>.0)return bg;
    vec3 count=textureLod(graph,vec2(p.x,.5),.0).rgb;
    vec3 delta=(1.-p.y)-count;
    vec3 w=instrumentWidth(delta,res.x);
    vec3 stroke=1.-smoothstep(vec3(.0),w*1.22,abs(delta));
    vec3 border=stroke.r*vec3(.776,.067,.042)+stroke.g*vec3(.025,.61,.087)+stroke.b*vec3(.025,.188,.89);
    vec3 fill=(1.-smoothstep(-.003,.003,delta))*.125;
    bg=vec3(.019);
    vec2 side=vec2(min(doc.x-858.,1144.-doc.x),doc.y-43.);
    float a=max(abs(side.x-7.),abs(side.y-7.));
    if(a<5.2)bg=vec3(.048);
    if(a<5.2&&side.y>4.5+abs(side.x-7.)*1.17&&side.y<9.)bg=vec3(.012);
    return bg+border+fill*vec3(.54,.65,1.);
}
vec3 filmstrip(vec2 doc,float px){
    vec3 bg=linearLight(vec3(.103));
    if(doc.y<511.)bg=vec3(.0078);
    if(doc.y>642.&&doc.y<688.)bg=linearLight(texture(bar,(doc-vec2(133.,642.))/vec2(724.,46.),-.42).rgb);
    if(doc.y>688.)bg=linearLight(vec3(.136));
    for(int j=0;j<2;j++){
        vec2 center=vec2(j==0?391.:594.,575.);
        vec2 q=doc-center;
        float hit=float(state==0?j==0:j==1);
        vec2 frame=vec2(96.,54.);
        float d=box(q,frame);
        float weight=inside(abs(d-2.67)-1.5,px);
        vec3 cue=vec3(.958);
        if(d<=.0){
            vec2 st=q/(frame*2.)+.5;
            vec3 val=j==0?texture(day,st,-.17).rgb:texture(dusk,st,-.17).rgb;
            float over=action.x*float(j==1);
            bg=linearLight(val)*(1.+.139*over-.211*action.y*float(j==1));
        }
        bg=mix(bg,cue,weight*hit);
        if(!bool(hit))bg=mix(bg,vec3(.26),action.x*weight);
    }
    return bg;
}
vec3 imageAt(vec2 doc,float px,vec3 bg){
    vec2 view=(doc-vec2(143.,98.))/vec2(704.,396.);
    if(box(view-.5,vec2(.5))>.0)return bg;
    if((state==0||state==3)&&doc.x>763.4&&doc.x<847.57&&doc.y<280.4)return bg;
    vec3 pic=state==0?texture(day,view,-.13).rgb:texture(dusk,view,-.13).rgb;
    float lake=texture(water,view).r;
    float alpha=stateAt.y;
    if(alpha>.0){
        float mark=lake*alpha;
        pic=mix(pic,vec3(1.,.04,.046),.53*mark);
        vec2 p=doc-vec2(365.,362.);
        float badge=inside(box(p,vec2(9.8,7.66)),px);
        float icon=inside(box(p,vec2(7.7,5.61)),px);
        vec3 pin=mix(vec3(.97),vec3(.18,.55,.951),icon);
        float wave=sin(p.x*.77)*.84;
        float ripple=min(abs(p.y-1.42-wave),abs(p.y+1.66-wave));
        pin=mix(pin,vec3(.97),inside(ripple-.71,px)*inside(abs(p.x)-5.67,px));
        pic=mix(pic,pin,badge*stateAt.z);
    }
    return linearLight(pic);
}
void main(){
    vec2 doc=field.xy+(uv-.5)*field.z*vec2(1.,.5625);
    float px=field.z/res.x;
    vec2 at=doc/vec2(1200.,775.);
    vec3 panel=artwork(pane,at,-.63);
    if(doc.y<.0)panel=vec3(.17647);
    if(doc.x>1200.)panel=vec3(.16);
    vec3 bg=linearLight(panel);
    if(state!=1)bg=exposure(doc,bg);
    if(doc.y>=510.&&doc.x<857.)bg=filmstrip(doc,px);
    bg=imageAt(doc,px,bg);
    if(state==1){
        float target=inside(box(doc-vec2(1001.,235.),vec2(139.,18.)),px);
        bg+=target*(action.z*.017-action.w*.013);
    }
    if(state==2){
        vec2 q=doc-vec2(889.,376.);
        float tickbox=inside(box(q,vec2(6.11))-.14,px);
        if(stateAt.x>.0){
            float d=min(segment(q,vec2(-3.48,.06),vec2(-.34,2.95)),segment(q,vec2(-.34,2.95),vec2(4.32,-3.9)));
            vec3 tick=mix(vec3(.025,.25,.82),vec3(.009,.027,.08),inside(d-1.13,px));
            bg=mix(bg,tick,tickbox*stateAt.x);
        }else bg+=tickbox*(.026*action.z-.016*action.w);
        vec2 hit=doc-vec2(1087.,498.);
        hit.x=max(abs(hit.x)-19.5,.0);
        float over=inside(length(hit)-16.5,px);
        bg*=1.+over*(.13*action.x-.19*action.y);
    }
    if(pointer.w>.0){
        vec2 p=((doc-pointer.xy)/pointer.z+vec2(31.,29.))/vec2(176.,216.);
        vec4 pointerImage=texture(cursor,p,-.21);
        float margin=smoothstep(.0,.034,-box(p-.5,vec2(.5)));
        bg=mix(bg,linearLight(pointerImage.rgb),pointerImage.a*pointer.w*margin);
    }
    color=vec4(bg,1.);
}
