#version 430
uniform vec3 leaf0,leaf1,leaf2,leaf3,iris0,iris1,iris2,iris3;
uniform mat3 turn;
uniform int study;
uniform float time,light,amount,depth,slit,stamp;
uniform vec2 spread;
in vec3 where;
in vec4 local,details,mark;
in vec2 stencilUV;
in float turnOver;
uniform vec4 dieTime;
uniform vec4 converge;
uniform vec3 dieColor;
uniform sampler2D letters;
in vec4 verso;
uniform sampler2D reversePage;
uniform vec4 turnPages;
uniform float tension;
flat in int kind;
flat in float side;
flat in float margin;
out vec4 color;

float sat(float v){return clamp(v,0.,1.);}
float ramp(float v){return smoothstep(0.,1.,v);}
float bell(float x){return exp(-x*x);}
float strip(float x,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(x));}
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
    n+=dot(n,n.yzx+19.19);
    return fract((n.x+n.y)*n.z);
}
float rect(vec2 p,vec2 size){vec2 h=abs(p)-size; return length(max(h,0.))+min(max(h.x,h.y),0.);}
float imprint(vec2 p){
    float a=rect(p+vec2(.115,0.),vec2(.34,.056));
    float b=rect(p-vec2(.47,0.),vec2(.048,.36));
    vec2 q=vec2(p.x-.09,abs(p.y)-.15);
    float c=rect(vec2(q.x-q.y,q.x+q.y)*.7071,vec2(.248,.056));
    return min(a,min(b,c));
}
vec3 gradient(float x,float score){
    vec3 dark=side<0.?leaf0:iris0;
    vec3 body=side<0.?leaf1:iris1;
    vec3 hi=side<0.?leaf2:iris2;
    vec3 spec=side<0.?leaf3:iris3;
    vec3 g=mix(body,dark,sat(x/.26));
    g=mix(g,body,sat((x-.26)/.37));
    g=mix(g,hi,sat((x-.63)/.29));
    g=mix(g,spec,sat((x-.92)/.08));
    vec3 h=mix(dark,body,sat((x-.27)/.58));
    h=mix(h,hi,sat((x-.85)/.15));
    return mix(g,h,score);
}
#include "groove_light.glsl"
#include "overtone.glsl"
#include "endfold.glsl"
#include "hold.glsl"
void main() {
    float x=local.x,y=local.y,e=local.z,score=local.w;
    float tone=details.x,wall=details.y,k=details.z,cut=details.w;
    float aa=max(.00001,fwidth(mark.z));
    float vv=max(.00001,fwidth(y));
    bool marginWall=kind==2&&margin<.5 || kind==1&&margin>.5;
    if(marginWall)discard;
    if(kind==5&&amount<.001)discard;
    float os=mix((floor(k*6.)+.5)/6.,k,cut);
    vec3 p=gradient(tone,score);
    vec3 n=normalize(cross(dFdx(where),dFdy(where)));
    vec3 norm=normalize(turn*n);
    norm*=sign(norm.z);
    vec3 faced=vec3(norm.x,norm.y,abs(norm.z));
    float key=dot(faced,normalize(vec3(.48,-.64,.72)));
    float angle=(os-.50)*.7+light*.85;
    float lit=dot(faced,normalize(vec3(sin(angle),-.15,cos(angle))));
    // A soft key on the fibres, plus a much smaller glancing strip light.
    float p1=os-light+.12*sin(2.9*y)-.08*(mark.z-.5);
    float along=.48+.68*(os-.5)+.78*(light-.5);
    float ribbon=bell((y-along)*9.);
    float travel=y-side*.22*(mark.z-.5)-.68+1.6*(os-light);
    float gleam=bell(travel*21.)*bell((os-light)*2.6);
    float hot=bell(p1*6.);
    float seam=strip(y,.005,vv);
    float scoreMark=mix(mark.x,1.,cut);
    float ridge=strip(mark.z-.74872,.007,aa)*scoreMark;
    float exposed=mix(strip(mark.y-.74872,.008,aa),ridge,cut);
    float edge=strip(mark.z,.009,aa)*mix(1.-mark.x,1.,cut)
              +strip(1.-mark.z,.009,aa)*mix(mark.x,1.,cut);
    float end=strip(1.-y,.003,vv);
    vec3 ink=p;
    float incidence=.801+.197*key+.042*sin(os*8.01-y*2.7);
    incidence+=.056*pow(max(lit,0.),9.);
    vec3 silk=mix(vec3(.85,1.,.92),vec3(.99,.88,1.),float(side>0.));
    float depthAt=.83+.17*sat(y*5.);
    ink*=incidence*depthAt;
    ink+=silk*(.055*pow(abs(key),7.)+.07*hot+.06*ribbon*hot+.125*gleam);
    ink+=silk*(.16+.31*hot)*min(1.,exposed+.85*edge+.7*end);
    if(kind==0) {
        ink+=silk*(.16+.39*hot)*seam;
        // A pressed Tab stop lives in the folded return, at the end of the run.
        if(study>0){
            ink=leading(ink,silk,y,mark.z,os,norm.z);
            if(score>.95)ink=microgeometry(ink,silk,x,y,os,norm.z);
        }else{
            vec2 glyph=vec2((x-.46)*1.33,(y-.805)*21.5*side);
            float d=imprint(glyph);
            float dx=max(.001,fwidth(d));
            float stampFace=(1.-smoothstep(-dx,dx,d))*stamp*score*
                           (1.-smoothstep(.15,.55,dx))*smoothstep(.58,.88,abs(norm.z));
            ink=mix(ink,ink*.53+silk*.04,stampFace);
            ink+=.18*silk*stamp*score*max(0.,dFdy(d)/dx)*strip(d,.05,dx)
                           *(1.-smoothstep(.15,.55,dx));
        }
    }else if(kind==5){
        ink=mix(ink.bgr,p,.55)*.63;
    }else{
        float z=sat(wall);
        vec3 core=p*.62+silk*.15;
        if(kind==3)core=ink*.75+silk*.22;
        float lam=strip(z-.28,.045,max(.04,fwidth(wall)));
        ink=mix(.53*core,core,1.-z)+silk*(.13*lam+.20*strip(z,.1,.06));
        ink*=.95+.14*hot;
    }
    if(ctrl.z>.0){
        float tm=leadingEdge(ctrl.x,k*12.-.5,y,side);
        float hot=bell(tm*.29);
        float thin=bell(tm*1.18);
        float flare=ctrl.z*(.21*hot+.44*thin);
        ink+=silk*flare*max(.42*score,ridge);
        ink+=silk*hot*.040*(.25+.75*mark.z);
    }
    float grain=noise(gl_FragCoord.xy)-.5;
    ink+=grain*.008;
    vec3 srgb=mix(p,ink,amount);
    float alpha=1.;
    if(dieTime.x>=0.&&dieTime.y>1.){
        if(kind!=0&&turnOver<.01)discard;
        float stepid=mix(floor(k*6.)/6.,floor(k*12.)/12.,cut);
        float delay=stepid+.095*float(side<0.);
        float t=dieTime.x;
        float emerge=t-.28*delay-.112;

        if(dieTime.y>1.5)emerge=t-.232-.327*delay;
        if(emerge<=0.&&delay>.002)discard;
        vec3 foil=mix(dieColor,vec3(.923,.997,.858),dieTime.z);
        srgb=mix(foil,srgb,smoothstep(.015,.38,t));
        if(delay>.002) {
            alpha=smoothstep(.0,.09,emerge);
            if(side<0.)alpha*=smoothstep(.0,.045,emerge-y*.176);
            if(alpha<.005)discard;
        }
    }else if(dieTime.x>=0.){
        float coverage=texture(letters,stencilUV,-.45).a;
        float silver=smoothstep(.35,1.,dieTime.z);
        vec3 foil=mix(dieColor,vec3(.91,.995,.86),silver);
        float reveal=dieTime.w-abs(stencilUV.x-.5)*.49;
        float show=smoothstep(.0,.48,reveal);
        if(kind!=0&&show<=.01)discard;
        vec3 surface=mix(mix(foil,srgb*.67+foil*.33,silver),srgb,show);
        srgb=mix(srgb*mix(.18,1.,show),surface,coverage);
        alpha=mix(coverage,smoothstep(.0,.24,reveal),1.-coverage);
        if(alpha<.006)discard;
    }
    if(converge.x>.0)srgb=mix(srgb,vec3(1.),smoothstep(.72,1.08,converge.x-.09*k));
    if(turnPages.x>.0){
        vec3 back=texture(reversePage,verso.xy,-.31).rgb;
        float t=verso.z;
        vec3 matte=back*(.99+.01*abs(norm.z)-.24*verso.w);
        float band=sin(verso.x*75.3982237+1.25);
        float edge=min(fract(verso.x*12.),1.-fract(verso.x*12.));
        float flex=clamp(verso.w+tension,0.,1.);
        float score=1.-smoothstep(.0,max(.009,14.*fwidth(verso.x)),edge);
        if(seamStyle==0){
            matte*=1.-flex*(.085*(.5+.5*band)+.22*score+.04*seam);
            matte+=vec3(.11)*gleam*flex;
        }else{
            float f=time*60.;
            float at=floor(verso.x*12.+.5)/12.;
            float read=smoothstep(2326.,2367.,f);
            float hold=settleRoll(at,f);
            float splash=flashRoll(at,f);
            float relief=mix(flex,hold,read);
            float paper=clamp((back.g-.16)/.72,.0,1.);
            float creased=pow(max(.0,1.-edge*2.),1.84);
            float access=abs(verso.y-.5);
            float clear=mix(.63,1.,smoothstep(.071,.23,access));
            float zone=.5+.5*cos(verso.x*37.699111843);
            float tone=.082*zone+.16*score+.041*creased;
            if(seamStyle==2)tone=.138*zone+.246*score+.05*creased;
            matte*=1.-relief*tone*clear;
            float fire=smoothstep(.02,.31,access);
            float bright=splash*(.065+.224*score)*(.035+.965*fire);
            vec3 tint=side<0.?vec3(.83,.69,1.):vec3(.72,1.,.51);
            matte+=tint*bright*(.33+.67*paper);
            matte+=vec3(.11)*gleam*flex*(1.-read);
        }

        if(seamStyle>=3){
            float f=time*60.;
            float hi=max(back.r,max(back.g,back.b));
            float lo=min(back.r,min(back.g,back.b));
            float inkArea=smoothstep(.08,.38,hi-lo);
            float angle=tensionWave(verso.x,side,f);
            float catching=toneWave(verso.x,side,f);
            vec3 tint=side<0.?vec3(.69,.66,1.):vec3(.81,1.,.51);
            float cap=smoothstep(.44,.94,abs(2.*verso.y-1.));
            float key=clamp(dot(faced,normalize(vec3(-.41,-.63,.66))),-.1,.95);
            float shift=seamStyle==3 ? .75 : 1.;
            float flutter=.956+.069*key+.066*catching;
            vec3 gilt=matte*flutter+tint*(.162*catching+.034*angle);
            matte=mix(matte,gilt,shift*cap*inkArea*smoothstep(2275.,2353.,f));
        }
        // Once the last page is closed there is no exposed cut wall.
        // Shared subpixels take the printed stock of their two neighbors.
        if(kind>0&&kind!=5 && time*60.<2364.5)matte*=.45;
        srgb=mix(srgb,matte,smoothstep(.37,.59,t));
    }
    color=vec4(pow(clamp(srgb,0.,1.),vec3(2.2)),alpha*converge.w);
}
