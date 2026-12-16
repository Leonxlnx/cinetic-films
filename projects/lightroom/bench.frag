#version 430
#include "loupe.glsl"
in vec2 uv;
out vec4 color;
uniform sampler2D ui,photo,depth,profile,values,cursor,scenery;
uniform vec3 field;
uniform vec2 res;
uniform vec4 pointer;
uniform vec3 click;
uniform vec3 old;
uniform vec4 pulse;
uniform int state,ev,transit;
uniform float mark,maskAmount,hand,hover,macro;
const vec2 DOT=vec2(1173.,288.);
const vec2 OPTION=vec2(1001.,132.);
const float tau=6.28318530718;
vec3 linearLight(vec3 c){
    return mix(c/12.92,pow(max((c+.055)/1.055,vec3(0.)),vec3(2.4)),step(vec3(.04045),c));
}
float inside(float d,float px){return 1.-smoothstep(-.56*px,.56*px,d);}
float box(vec2 p,vec2 span){return max(abs(p.x)-span.x,abs(p.y)-span.y);}
float tinyMask(vec2 p,float m,float px){
    // Identical 32-point rim and centered 2.02-unit lattice as the UI art.
    float unit=tau/32.;
    float a=atan(p.y,p.x)/unit;
    float q=floor(a+.5)*unit;
    float rim=length(p-10.*vec2(cos(q),sin(q)))-.73;
    vec2 g=round(p/2.02);
    float d=100.;
    if(dot(g,g)<18.)d=length(p-2.02*g)-.52;
    float shape=min(rim,d);
    float r=length(p);
    float release=1.-smoothstep(.0,1.18,m*1.6-.038*r);
    float cut=max(shape-release*5.,r-10.24-.49*m);
    return inside(mix(r-10.2,cut,smoothstep(.0,.37,m)),px);
}
vec3 desktop(vec2 doc,float px){
    vec2 loc=doc/vec2(1200.,775.);
    vec3 screen=artwork(ui,loc,-.43);
    if(min(loc.x,loc.y)<0.||max(loc.x,loc.y)>1.)screen=vec3(.118);
    if(state==1){
        vec2 shift=doc-OPTION;
        float hit=inside(box(shift,vec2(31.7)),px);
        vec2 look=OPTION+shift*(1.+.117*hand);
        vec3 button=artwork(ui,look/vec2(1200.,775.),-.46);
        if(max(abs(shift.x),abs(shift.y))<28.)screen=button;
        float rim=inside(abs(box(shift,vec2(31.7)))-.61,px);
        screen+=hit*(.063*hover-.038*hand)+vec3(.11,.18,.26)*rim*hover;
    }
    vec2 view=(doc-vec2(143.,98.))/vec2(704.,396.);
    float d=box(view-.5,vec2(.5));
    float warm=state>=2&&doc.x>763.4&&doc.x<847.57&&doc.y>43.2&&doc.y<280.4?1.:0.;
    vec3 bg=linearLight(screen);
    if(state!=1){
        vec2 pos=(doc-vec2(858.,43.))/vec2(286.,120.);
        if(box(pos-.5,vec2(.5))<.0){
            vec3 count=textureLod(profile,vec2(pos.x,(.5+float(ev))/104.),.0).rgb;
            vec3 delta=(1.-pos.y)-count;
            vec3 w=instrumentWidth(delta,res.x);
            vec3 stroke=1.-smoothstep(vec3(.0),w*1.22,abs(delta));
            vec3 border=stroke.r*vec3(.776,.067,.042)+stroke.g*vec3(.025,.61,.087)+stroke.b*vec3(.025,.188,.89);
            vec3 fill=(1.-smoothstep(-.003,.003,delta))*.125;
            bg+=border+fill*vec3(.54,.65,1.);
            vec2 side=vec2(min(doc.x-858.,1144.-doc.x),doc.y-43.);
            float a=max(abs(side.x-7.),abs(side.y-7.));
            if(a<5.2)bg=vec3(.048);
            if(a<5.2&&side.y>4.5+abs(side.x-7.)*1.17&&side.y<9.)bg=vec3(.012);
        }
    }
    if(d<=.0&&warm<.5){
        vec3 im=texture(photo,view,-.12).rgb;
        float sky=smoothstep(9.58,10.65,texture(depth,view).r);
        vec3 base=linearLight(im);
        float gain=exp2((1.03-.01*float(ev))*sky);
        vec3 edited=base*gain/(1.+base*(gain-1.));
        bg=min(edited,vec3(1.));
        vec3 red=vec3(1.,.017,.02);
        vec2 pin=(view-vec2(.351,.412))*vec2(704.,396.);
        float radial=length(pin);
        float mask=sky*smoothstep(0.,.20,maskAmount-.52*radial/560.)*smoothstep(.0,.26,maskAmount);
        vec3 over=mix(sqrt(bg),red,.52*mask);
        bg=over*over;
        if(mark>.0){
            vec2 a=abs(pin);
            float square=inside(max(a.x-10.,a.y-8.),px);
            vec3 ink=vec3(1.);
            float skyPanel=inside(max(a.x-7.3,a.y-5.73),px);
            float peak=max(-abs(pin.x+3.1)+pin.y+2.91,-abs(pin.x-3.1)+pin.y+1.);
            skyPanel*=inside(peak,px)*(1.-inside(length(pin-vec2(3.9,-3.3))-1.14,px));
            ink=mix(ink,vec3(.037,.278,.882),skyPanel);
            bg=mix(bg,ink,square*mark);
        }
    }
    if(state>=2){
        vec2 p=doc-vec2(1001.5,471.);
        float amount=119.5*float(ev)*.002;
        vec2 knob=p+vec2(amount,.0);
        float ring=length(knob);
        float rail=inside(max(abs(p.x)-119.5,abs(p.y)-.7),px);
        vec3 tint=vec3(.117);
        if(p.x<.0&&p.x>-amount)tint=vec3(.61);
        bg=mix(bg,tint,rail);
        bg=mix(bg,vec3(.026),inside(ring-9.3,px));
        bg=mix(bg,mix(vec3(.47),vec3(.98),hover),inside(ring-6.47,px));
        bg=mix(bg,vec3(.022),inside(ring-4.81+.4*hand,px));
        vec2 q=doc-vec2(1061.5,441.75);
        vec2 a=q/vec2(62.5,18.5);
        if(box(a-.5,vec2(.5))<.0){
            vec2 index=vec2(ev%13,ev/13);
            vec2 tex=(index+a)/vec2(13.,8.);
            vec2 footprint=vec2(px)/vec2(62.5*13.,18.5*8.)*exp2(-.45);
            vec3 digits=linearLight(textureGrad(values,tex,vec2(footprint.x,0.),vec2(0.,footprint.y)).rgb);
            float blend=smoothstep(.0,.68,-box((a-.5)*vec2(62.5,18.5),vec2(31.25,9.25)));
            bg=mix(bg,digits,blend);
        }
    }
    if(macro>.0){
        vec2 inch=(doc-vec2(806.,148.))/vec2(40.,22.5);
        float edge=max(abs(inch.x)-.5,abs(inch.y)-.5);
        vec2 at=inch+.5;
        float z=texture(depth,at).x;
        float sky=smoothstep(9.54,10.43,z);
        vec3 rock=texture(photo,at).rgb;
        float l=dot(rock*rock,vec3(.2126,.7152,.0722));
        vec3 ink=vec3(.001,.002,.006)+vec3(.0012,.0027,.0068)*l;
        vec3 air=vec3(.86,.939,1.031);
        vec3 copy=mix(ink,air,sky);
        bg*=mix(1.,.51,macro);
        bg=mix(bg,copy,inside(edge,px/31.)*smoothstep(.0,.32,macro));
    }
    return bg;
}
void main(){
    vec2 screen=(uv-.5)*vec2(1.,.5625);
    vec2 doc=field.xy+screen*field.z;
    float px=field.z/res.x;
    vec3 bg=desktop(doc,px);
    vec2 p=doc-DOT;
    float dis=length(p);
    // A black dot of ink lifts into the desktop masking symbol. Its center
    // and scale come from the same document-space coordinates as the click.
    if(dis<12.5&&state<2)bg=state==0?vec3(.026):vec3(.0528);
    if(pulse.x<1.){
        vec2 start=old.xy+p*old.z*vec2(1.,1.7777778)/10.2;
        vec3 sky=textureLod(scenery,start,pulse.z).rgb;
        if(pulse.z>.04){
            float spread=exp2(pulse.z)*.773-0.736;
            vec3 aperture=sky;
            for(int j=0;j<12;j++){
                float theta=float(j)*2.39996323;
                vec2 unit=vec2(cos(theta),sin(theta));
                vec2 at=start+unit*spread*sqrt((float(j)+.5)/12.)/res;
                aperture+=textureLod(scenery,at,max(.0,pulse.z-.91)).rgb;
            }
            sky=aperture/13.;
        }
        float weight=smoothstep(-.04,.23,pulse.x-.36*dis/26.);
        if(transit==1)weight=smoothstep(-.135,.529,pulse.x-min(.403,.269*dis/26.));
        if(transit==2){
            float stop=min(.474,.42*dis/26.);
            weight=smoothstep(-.152,.486,pulse.x-stop);
            weight=pow(weight,.742);
        }
        if(transit==3)weight=smoothstep(-.217,.467,pulse.x-min(.378,.207*dis/26.));
        bg=mix(sky,bg,weight);
    }
    if(state<2&&dis<13.){
        float shape=tinyMask(p,pulse.y,px);
        vec3 print=mix(vec3(.00098,.0062,.031),vec3(.924),smoothstep(.0,.72,pulse.y));
        print=mix(print,vec3(.319),pulse.w);
        print=mix(print,vec3(.976),state==1?1.:hover);
        bg=mix(bg,print,shape);
    }
    if(pointer.w>.0){
        vec2 local=(doc-pointer.xy)/pointer.z;
        vec2 hit=(local+vec2(31.,29.))/vec2(176.,216.);
        vec4 pointerImage=texture(cursor,hit,-.22);
        float margin=smoothstep(.0,.034,-box(hit-.5,vec2(.5)));
        bg=mix(bg,linearLight(pointerImage.rgb),pointerImage.a*pointer.w*margin);
    }
    color=vec4(bg,1.);
}
