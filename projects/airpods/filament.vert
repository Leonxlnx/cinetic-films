#version 430
uniform mat4 P,MV;
uniform mat4 ringMV;
uniform float wrap,ringTime;
uniform float tether;
uniform mat4 fromGlass;
uniform vec2 size;
uniform int mode;
uniform float now,phase,energy,pulse,harm,count,steps,width,spread,head,focus,hue,bass;
out vec3 flux;
out float edge;
out float radius;
const float tau=6.28318530718;
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
#include "membrane.glsl"
vec3 path(float u,float v){
    float angle=tau*u;
    float lane=2.*v-1.;
    if(mode==0){
        // The circular acoustic seal emits a toroidal fan of pressure fronts.
        float arc=.32*sin(angle*3.+now*.82)+.11*sin(angle*7.-now*1.41);
        float envelope=.82+.17*cos(3.*angle+2.*now)+.085*sin(7.*angle-.73*now);
        float rad=(1.74+.45*lane+.038*sin(12.*lane+now)
              +spread*(arc+.02*sin(17.*angle-now*2.7+lane*1.7)+.31*cos(angle*2.-now*1.7+lane*1.53)))*(1.+pulse*.075);
        float z=lane*.69-.67*cos(angle*2.-now*.77+lane/harm)+.2*sin(3.*angle+now*1.4+lane);
        return vec3(cos(angle)*rad,sin(angle)*rad,z);
    }else if(mode==1||mode==7){
        // Filaments stretch from one side of the sound field to the other.
        float x=(u-.5)*16.;
        float wave=(.981+.17*bass)*sin(x*.83+now*2.09+lane*1.25)
              +.51*sin(x*1.34-now*1.57-lane*.71)+.11*harm*sin(x*2.82+lane*3.1+now);
        float y=spread*(wave+.16*lane+.055*sin(lane*13.+now*2.6+x*.8));
        float z=lane*1.67+1.49*cos(x*.62+now*.77+lane*1.16);
        return vec3(x,y,z);
    }else if(mode==2){
        // Sound radiates from a sliver of light against the acoustic port.
        float travel=pow(v,1.55);
        float rad=.241+spread*travel*6.;
        rad+=travel*.093*harm*sin(angle*7.+v*9.+now*2.);
        float z=1.84*travel+.17*travel*sin(angle*3.-v*11.-now*2.);
        return vec3(cos(angle)*rad,sin(angle)*rad,z);
    }else if(mode==3){
        // A rolling displacement across a dark stage, with two interfering sources.
        float x=(u-.5)*15.;
        float z=lane*8.;
        float left=distance(vec2(x,z),vec2(-1.6,.18));
        float right=distance(vec2(x,z),vec2(1.6,-.18));
        float a=left-2.36*now,b=right-2.36*now;
        float y=spread*(.43*sin(a*2.11)+.4*sin(b*2.11)+.13*sin(z*.9+now*1.1+x*1.15));
        y+=.041*sin(left*5.56+now*3.26)*harm+.06*sin(right*5.61+now*3.26);
        return vec3(x,y,z);
    }else if(mode==4){
        // A lens-sized wave traverses the boulevard. Radius is set by the ANC cue.
        float rad=spread*(1.+.21*v*v);
        float z=.18*lane+.01*cos(4.*angle+now*4.);
        return vec3(cos(angle)*rad,sin(angle)*rad,z);
    }else if(mode==5){
        // Wrap the note around an axis to produce a single, twisting helix.
        float w=angle*1.24+now*.82+phase+lane*.42;
        float mag=(1.89+.31*lane)*spread+.155*sin(now*2.7+lane*2.7+angle*3.67);
        return vec3(mag*cos(w),4.97*(u-.5)+.72*lane+.36*sin(angle*1.5+now-lane*1.7),mag*sin(w));
    }
    // A pressure tunnel, looking along local -z.
    float z=(v-.5)*19.;
    float rad=1.82+spread*(.44*cos(5.*angle+now*.88+z*.52)+.129*sin(11.*angle-1.11*now+z*.91));
    rad+=.19*sin(z*1.21+now*3.14)+pulse*.17;
    return vec3(rad*cos(angle),rad*sin(angle),z);
}
vec4 cameraPoint(float u,float v){
    vec4 initial=MV*vec4(path(u,v),1.);
    if(mode==7&&tether>.0001){
        float strand=v*2.-1.;
        float side=sqrt(max(.0,1.-strand*strand));
        vec4 sheet=fromGlass*vec4(membrane(u,strand,side),1.);
        sheet.z+=.012;
        initial=mix(sheet,initial,actualSplit(u,strand));
    }
    if(mode!=7||wrap<.00001)return initial;
    float angle=tau*(u+.25);
    float lane=2.*v-1.;
    float a=angle*3.+ringTime*.82;
    float arc=.32*sin(a)+.11*sin(angle*7.-ringTime*1.41);
    float rad=(1.74+.45*lane+.038*sin(12.*lane+ringTime)+arc+
        .02*sin(17.*angle-ringTime*2.7+lane*1.7)+.31*cos(angle*2.-ringTime*1.7+lane*1.53))*(1.+pulse*.075);
    float z=lane*.69-.67*cos(angle*2.-ringTime*.77+lane/harm)+.2*sin(3.*angle+ringTime*1.4+lane);
    vec4 ring=ringMV*vec4(cos(angle)*rad,sin(angle)*rad,z,1.);
    // Both ends rise in depth while the center stays below the text. The
    // unbroken band is the same geometry before and after the case appears.
    float lift=sin(3.14159265*wrap);
    initial.y+=lift*(3.25*sq(2.*u-1.)-.31);
    initial.z-=lift*.41;
    return mix(initial,ring,wrap);
}

uniform vec4 causticLane;
uniform float causticPower;
vec3 junctionFlux(float u,float v,float weight){
    float t=ringTime*60.-2216.;
    float d=u-causticLane.x+causticLane.z*t;
    float swept=v-causticLane.y+.051*d;
    float ramp=smoothstep(-24.,-13.,t)*(1.-smoothstep(-2.,6.,t));
    float sweep=d/(d<.0?.011:.032);
    float band=swept/causticLane.w;
    float bright=exp(-.5*(sweep*sweep+band*band));
    float broad=exp(-.19*(sweep*sweep+band*band));
    vec3 cyan=mix(vec3(.042,.55,1.),vec3(.39,.90,1.),exp(-1.3*sweep*sweep));
    return causticPower*ramp*(.67+.33*weight)*
        (cyan*bright*6.9+vec3(.027,.32,1.)*.61*broad);
}

void main(){
    float u=float(gl_VertexID/2)/steps;
    float v=(float(gl_InstanceID)+.5)/count;
    float side=float(gl_VertexID%2)*2.-1.;
    vec3 loc=path(u,v);
    vec4 camera=cameraPoint(u,v);
    vec4 screen=P*camera;
    vec4 a=P*cameraPoint(u-.00021,v);
    vec4 b=P*cameraPoint(u+.00021,v);
    vec2 tangent=normalize((b.xy/max(.02,b.w)-a.xy/max(.02,a.w))*size+vec2(.0000001));
    float n=float(gl_InstanceID);
    float stripe=.11+.89*pow(.5+.5*cos(n*.257+now*1.33),4.);
    float weight=.27+.73*stripe;
    float d=abs(camera.z+focus);
    float blur=focus>.0?min(7.,pow(d*.67,1.41)):0.;
    float actual=width*(.43+.58*weight+1.16*pow(.5+.5*cos(n*.52),11.))*size.x/1920.;
    float thick=sqrt(sq(actual)+sq(blur*size.x/1920.));
    radius=max(.65,thick);
    float pixels=radius*2.6;
    vec2 offset=vec2(-tangent.y,tangent.x)*pixels*side*2./size;
    gl_Position=screen+vec4(offset*screen.w,0.,0.);
    edge=side;
    float a1=now*1.4+u*6.283+phase;
    float caustic=.26+.74*pow(.5+.5*cos(22.*v-tau*u+now*2.7),1.4);
    float tint=.5+.5*cos(a1+v*3.2);
    vec3 color=mix(vec3(.026,.11,.986),vec3(.11,.88,1.),tint);
    color=mix(color,vec3(.4,.1,1.),(.37+.17*cos(now*.82+4.*v))*sat(hue));
    if(hue<0.)color=mix(color,vec3(1.,.345,.071),-hue);
    color=mix(color,vec3(.77,.94,1.),.43*pow(weight,4.));
    float alpha=weight*caustic;
    if(mode==1||mode==3||mode==5)alpha*=smoothstep(0.,.094,u)*(1.-smoothstep(.89,1.,u));
    if(mode==7)alpha*=mix(smoothstep(0.,.094,u)*(1.-smoothstep(.89,1.,u)),1.,wrap);
    if(mode!=4)alpha*=smoothstep(0.,.047,v)*(1.-smoothstep(.9,1.,v));
    if(mode==2||mode==4)alpha*=1.-smoothstep(.06,.91,v);
    if(mode==4)alpha=.265*exp(-v*5.);
    if(mode==7&&tether>.0001){
        float strand=v*2.-1.;
        float theta=asin(strand);
        float side=cos(theta);
        float spring=actualSplit(u,strand);
        vec3 p=membrane(u,strand,side);
        vec3 across=membrane(u,sin(theta+.002),cos(theta+.002))-p;
        vec3 along=membrane(u+.0003,strand,side)-p;
        vec3 n=normalize(cross(across,along));
        vec3 caustic=prismatic((fromGlass*vec4(p,1.)).xyz,mat3(fromGlass)*n,u,strand);
        float beat=max(caustic.b,max(caustic.g,caustic.r));
        color=mix(caustic*1.67+color*.19,color,spring);
        alpha=mix((.17+.71*beat)*(.43+.57*weight),alpha,spring);
    }
    if(mode==3)alpha*=.4+pow(.5+.5*sin(loc.y*1.36+1.),1.81);
    if(mode==6)alpha*=smoothstep(.7,3.8,-camera.z);
    float reveal=(mode==1||mode==5||mode==7)?u:v;
    alpha*=1.-smoothstep(head-.106,head+.015,reveal);
    flux=color*(actual/radius)*alpha*energy*(.84+.53*pulse);
    if(mode==7 && causticPower>0.){
        flux+=junctionFlux(u,v,weight)*(actual/radius)*energy;
    }
}
