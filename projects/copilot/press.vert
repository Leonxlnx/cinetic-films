#version 430
#include "lens.glsl"
uniform sampler2D atlas;
uniform vec2 split,spread;
uniform float time,stagger,splitDelay,depth,curl,lift,slit,release,wind,amount;
uniform int trial;
uniform int study;
in vec4 tile;
out vec3 where;
out vec4 local;
out vec4 details;
out vec4 mark;
out vec2 stencilUV;
out float turnOver;
out vec4 verso;
uniform vec4 turnPages;
uniform vec2 pressSheet;
uniform vec4 die;
uniform vec4 dieTime;
uniform vec4 converge;
uniform vec2 at;
flat out int kind;
flat out float side;
flat out float margin;
float ramp(float v){return smoothstep(0.,1.,v);}
float bell(float x){return exp(-x*x);}
vec2 control(int i,float opening){
    vec4 c=texelFetch(atlas,ivec2(i,gl_InstanceID),0);
    return mix(c.xy,c.zw,opening);
}
vec2 cubic(int base,float y,float opening){
    float k=1.-y;
    return control(base,opening)*k*k*k
           +3.*control(base+1,opening)*y*k*k
           +3.*control(base+2,opening)*k*y*y
           +control(base+3,opening)*y*y*y;
}
vec2 sheet(int base,float u,float v,float opened,bool cut){
    // x follows a strip across the face and the folded return.
    if(cut){
        return mix(cubic(base,v,opened),cubic(base+4,v,opened),u);
    }
    return mix(cubic(base+4,v,opened),cubic(base+8,v,opened),u);
}
float progress(vec2 p,vec2 a,vec2 b){
    return dot(p-a,b-a)/dot(b-a,b-a);
}
#include "overtone.glsl"
#include "endfold.glsl"
#include "hold.glsl"
void main() {
    int id=gl_InstanceID%12,i=gl_InstanceID/12;
    bool odd=(id%2)==1;
    float serial=float(id),k=(serial+.5)/12.;
    side=float(i)*2.-1.;
    kind=int(tile.z+.1);
    margin=tile.w;
    float f=split[i]-serial*splitDelay;
    float cut=ramp(f);
    float opened=ramp(spread[i]-serial*stagger);
    if(ctrl.y>.0){
        float phase=(ctrl.x-arrivalOf(serial))/102.+.25;
        opened=mix(opened,ramp(phase),ctrl.y);
    }
    float x=tile.x,y=tile.y,wall=0.;
    if(kind==1){x=0.;wall=1.-tile.x;}
    if(kind==2){x=1.;wall=tile.x;}
    if(kind==3){y=0.;wall=1.-tile.y;}
    if(kind==4){y=1.;wall=tile.y;}
    if(kind==5){wall=1.;}
    float e=mix(0.,.74872,margin)+x*mix(.74872,.25128,margin);
    float ep=odd?(margin>.5?mix(.74872,1.,x):mix(.5,.74872,x)):e*.5;
    float xp=odd?mix(.5/.74872,1.,x):ep/.74872;
    bool band=margin>.5;
    vec2 source=sheet(0,odd&&band?x:xp,y,opened,!odd||!band);
    vec2 target=sheet(12,x,y,opened,!band);
    vec2 xy=mix(source,target,cut);
    int which=(band&&odd?4:0);
    float paperA=progress(source,control(which,opened),control(which+7,opened));
    float paperB=progress(target,control(band?16:12,opened),control(band?23:19,opened));
    float tone=mix(paperA,paperB,cut);
    float score=band?(odd?1.:cut):0.;
    float width=mix(ep,e,cut);
    float phase=6.283185*mix((floor(serial*.5)+.5)/6.,k,cut);
    float wave=-cos(phase-.73);
    // The saddle has the same 3D seam from either side. Its projected top
    // faces match the exact SVG on the front camera.
    float fold=mix(max(0.,(ep-.74872)/.25128),max(0.,(e-.74872)/.25128),cut);
    float height=(44.*wave+103.*y*(1.-y)+12.*cos(y*4.3)-fold*14.+
                 4.7*sin(x*3.14159)*(.91-score*.72)*cut*y)*amount;
    height+=depth*(80.*sin(phase+2.6*y)*y*opened + 12.*sin(y*4.4)*curl);
    float widthZ=7.6*max(0.,amount);
    float waveY=sin(phase+wind*3.)*y*y;
    float pry=sin(3.14159265*cut);
    vec3 q=vec3(xy,height);
    q.y+=side*(slit+lift+curl*46.*waveY+pry*8.);
    q.x+=curl*47.*waveY+release*55.*(mix((floor(serial*.5)+.5)/6.,k,cut)-.5);
    q.z+=curl*182.*waveY+(odd?-1.:1.)*pry*34.*y+release*32.*y;
    if(trial==1)q.z+=100.*pry;
#include "groove_bend.glsl"
    if(ctrl.z>.0){
        float tm=leadingEdge(ctrl.x,serial,y,side);
        float contact=exp(-pow(abs(tm/4.5),2.));
        float after=exp(-pow(abs((tm-9.8)/6.7),2.));
        float lift=ctrl.z*(contact-.32*after);
        float bound=max(.0,width-.74872);
        q.z+=lift*(28.*bound+9.*y);
        q.y-=lift*side*1.9*y*bound;
        // Keep the full out-of-plane arc. Relax only its lateral component
        // where the upper center pair would touch during the earlier turns.
        float relax=side<0. ? .72 : .5;
        q.x-=curl*47.*waveY*relax;
        q.y-=side*curl*46.*waveY*relax;
    }
    // Distortion-free projection on a square camera.
    q.xy=vec2(960.,540.)+(q.xy-vec2(960.,540.))*(1.-q.z/extent.x);
    q.z-=wall*widthZ;
    if(kind==2&&!band || kind==1&&band)q.z-=2.*widthZ;
    float lateral=mix((floor(serial*.5)+ep)/6.,(serial+e)/12.,cut);
    stencilUV=vec2(lateral,.5+.5*side*y);
    turnOver=1.;
    if(dieTime.x>=0.){
        bool spine=dieTime.y>1.;
        float progress=dieTime.x-k*dieTime.y;
        if(spine)progress=dieTime.x;
        turnOver=ramp(progress);
        float rise=sin(3.14159265*turnOver);
        vec3 face=vec3(die.xy+(stencilUV-.5)*die.zw,0.);
        if(spine){
            float vi=side*y;
            face.xy=die.xy+(vec2(mix(ep,e,cut),vi)-.5)*die.zw;
            face.x+=rise*(97.*sin(vi*3.14159265)-48.*vi);
            face.y-=rise*28.*vi;
            float hinge=(1.-turnOver)*die.w;
            face.y+=hinge*.48*sin(3.14159265*turnOver);
        }
        // The two subpanels share their centerline until a cut is made.
        // Driving their depth with separate serial numbers would open a slit.
        float inkIndex=spine ? mix((floor(serial*.5)+.5)/6.,k,cut) : k;
        face.z+=rise*(38.*sin(inkIndex*5.)+19.*side+89.*y);
        face.z-=wall*widthZ*turnOver;
        q=mix(face,q,turnOver);
        if(spine){
            float pos=mix(floor(serial*.5)/6.,serial/12.,cut);
            float rise=sin(3.14159265*min(1.,1.16*progress));
            q.z-=rise*(85.*pos+20.*float(i==0));
        }

        if(dieTime.y>1.5){
            float group=mix(floor(k*6.)/6.,floor(k*12.)/12.,cut);
            float delay=group+.095*float(i==0);
            float first=min(1.,step(.002,delay));
            float life=progress-.232-.327*delay;
            float phase=smoothstep(.0,.187,life);
            if(first>.5){
                float hang=1.-phase;
                q.x-=hang*turnOver*1050.*group;
                q.z-=hang*(116.+84.*group);
                q.y+=hang*side*(26.+41.*sin(phase*3.14159265))*y;
                q.z+=68.*sin(phase*3.14159265)*y;
            }
        }
    }
    where=q;
    local=vec4(x,y,e,score);
    details=vec4(tone,wall,k,cut);
    mark=vec4(odd?1.:0.,ep,width,opened);
    if(converge.x>.0){
        float closeness=smoothstep(.0,1.,converge.x-.18*k);
        float phi=converge.z;
#include "direction.glsl"
        vec2 p=mat2(cos(phi),sin(phi),-sin(phi),cos(phi))*dir;
        q.xy=mix(q.xy,at+p*converge.y,closeness);
        q.z=mix(q.z,.09-k*.6-wall*.02,closeness);
        where=q;
    }
    verso=vec4((serial+1.-e)/12.,.5+.5*side*y,0.,0.);
    if(turnPages.x>.0){
        float drop=turnPages.x-serial*turnPages.y-float(i)*turnPages.z;
        float progress=smoothstep(.0,1.,drop);
        float phi=progress*3.14159265;
        // The midpoint of the actual cubic ruling is each leaf's axle.
        // Turn all twelve over, keeping the right-hand face physically
        // attached to the left at their common crease.
        vec2 axis=sheet(12,.5/.74872,y,opened,true);
        float centerHeight=(44.*wave+103.*y*(1.-y)+12.*cos(y*4.3))*amount;
        centerHeight+=depth*80.*sin(phase+2.6*y)*y*opened;
        vec2 center=vec2(960.,540.);
        vec3 start=vec3(center+(axis-center)*(1.-centerHeight/extent.x),centerHeight);
        vec3 end=vec3(center+vec2(k-.5,verso.y-.5)*pressSheet,0.);
        float unit=pressSheet.x/12.;
        vec3 dir=mix(q-start,vec3((e-.5)*unit,0.,-wall*7.6),progress);
        float c=cos(phi),s=sin(phi);
        vec3 swivel=vec3(c*dir.x+s*dir.z,dir.y,c*dir.z-s*dir.x);
        vec3 axle=mix(start,end,progress);
        axle.y+=side*47.*s*(1.-.4*y);
        axle.z+=s*(81.+114.*y);
        q=axle+swivel;
        // The same point can belong to two neighboring prints. At rest
        // take both from the shared texture grid so the last fraction of
        // a pixel agrees on both sides, independent of the rotation.
        if(progress>=1. && seamStyle>=3){
            q=vec3(center+(verso.xy-.5)*pressSheet,wall*7.6);
            // A guard of one hundredth of a unit keeps the quarter-
            // resolution reverse mesh against its adjoining surface.
            if(e==0.) q.x+=.01;
            if(e==1.) q.x-=.01;
        }
        float boundary=mix(k,verso.x,smoothstep(.72,.997,progress));
        q.z+=turnPages.w*(23.*sin(4.44*boundary)+9.*cos(6.28*y));
        if(seamStyle>0){
            float z=time*60.;
            float t=settleRoll(k,z);
            float roll=sin(3.14159265*e);
            float compressed=smoothstep(.72,1.,progress);
            float bow=sin(3.14159265*verso.y);
            q.z+=(odd?-1.:1.)*roll*compressed*t*(4.4+4.4*bow);
        }

        if(seamStyle>=3){
            float f=time*60.;
            float t=tensionWave(verso.x,side,f);
            float cap=smoothstep(.43,.98,abs(2.*verso.y-1.));
            float arc=cap*t*smoothstep(.64,1.,progress);
            float strength=seamStyle==3 ? .83 : 1.16;
            // Keep the entire name on its undisturbed center backing.
            q.z+=189.*arc*strength;
            q.y-=side*12.8*arc*arc*strength;
            q.x+=side*15.*arc*strength;
        }
        where=q;
        verso.zw=vec2(progress,s);
    }
    gl_Position=project(q);
}
