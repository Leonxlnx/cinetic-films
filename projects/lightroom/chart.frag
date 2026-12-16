#version 430
#include "loupe.glsl"
uniform vec2 res;
in vec2 uv;
out vec4 color;
uniform sampler2D profile;
uniform sampler2D panel;
uniform float develop,frameLight;
uniform sampler2D photo;
uniform vec4 box;
uniform float opacity,phase,lines;
void main(){
    vec2 p=(uv-box.xy)/box.zw+.5;
    vec3 base=pow(texture(photo,uv).rgb,vec3(2.2));
    vec2 v=uv-.5;
    vec3 darkness=mix(vec3(.0005,.0011,.005),vec3(.005,.012,.029),exp(-dot(v,v)*9.));
    darkness=mix(darkness,vec3(.019,.019,.019),lines);
    vec3 bg=mix(base,darkness,phase);
    vec3 pop=texture(profile,vec2(p.x,.5)).rgb;
    vec3 delta=(1.-p.y)-pop;
    vec3 a=instrumentWidth(delta,res.x);
    vec3 stroke=1.-smoothstep(vec3(.0),a*1.22,abs(delta));
    vec3 halo=exp(-abs(delta)/.034)*.125;
    vec3 fill=(1.-smoothstep(-.003,.003,delta))*.125;
    vec3 value=(stroke+halo+fill)*vec3(.90,.77,1.11);
    vec3 border=stroke.r*vec3(.776,.067,.042)+stroke.g*vec3(.025,.61,.087)+stroke.b*vec3(.025,.188,.89);
    vec3 ink=border+fill*vec3(.54,.65,1.);
    value=mix(value,ink,smoothstep(.28,1.,lines));
    float valid=step(.0,p.x)*step(p.x,1.)*step(.0,p.y)*step(p.y,1.);
    if(develop>.0){
        vec2 doc=vec2(858.,43.)+p*vec2(286.,120.);
        vec2 at=doc/vec2(1200.,775.);
        float d=max(abs(p.x-.5)*2.,abs(p.y-.5)*2.);
        float spread=clamp(1.0-(d-1.)*.22,0.,1.);
        float rack=clamp(develop*2.7+.55*spread-.58,0.,1.);
        float fog=(1.-rack)*5.5;
        vec3 ui=artwork(panel,at,fog-.63);
        if(at.y<0.)ui=vec3(.17647);
        if(at.x>1.)ui=vec3(.16);
        vec2 view=(doc-vec2(143.,98.))/vec2(704.,396.);
        if(view.x>=0.&&view.x<=1.&&view.y>=0.&&view.y<=1.&&!(doc.x>763.4&&doc.x<847.57&&doc.y<280.4)){
            ui=texture(photo,view,fog).rgb;
        }
        float gloss=exp(-abs(doc.y-162.)*.115)*.017;
        vec3 substrate=mix(ui/12.92,pow((ui+.055)/1.055,vec3(2.4)),step(vec3(.04045),ui));
        substrate*=mix(.18,1.,rack);
        bg=mix(bg,substrate,develop*(1.-valid));
        bg+=gloss*frameLight;
        if(valid>.5){
            vec2 side=vec2(min(doc.x-858.,1144.-doc.x),doc.y-43.);
            float a=max(abs(side.x-7.),abs(side.y-7.));
            if(a<5.2)bg=mix(bg,vec3(.048),develop);
            if(side.y>4.5+abs(side.x-7.)*1.17&&side.y<9.)bg=mix(bg,vec3(.012),develop);
        }
    }
    color=vec4(bg+value*valid*opacity,1.);
}
