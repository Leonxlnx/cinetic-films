#version 430
#include "tide.glsl"
uniform mat4 VP,view;
uniform float now,night,radius,color,shape,front,pulse,body,read,vanish,sink;
uniform float crest,water,audioLow;
uniform sampler2D song;
in vec3 vert,norm;
in vec4 plot,info,block;
out vec3 pos;
out float depth;
out vec3 uvw;
flat out vec3 N;
flat out vec4 dimensions;
flat out vec4 state;
out vec3 shift;
out vec3 wetN;
float sat(float v){return clamp(v,0.,1.);}
void main(){
    float dist=length(plot.xy*vec2(1.,.72));
    float l=smoothstep(radius-3.5,radius+1.6,dist);
    float wave=1.-smoothstep(front-2.1,front+2.1,dist);
    float ice=color*wave;
    float morph=shape*wave;
    float extra=1.-block.w;
    float trim=1.-extra*smoothstep(.22,.91,morph);
    vec2 cell=block.xy;
    vec2 meter=vec2(sign(cell.x)*(.32+.417*abs(cell.x)),cell.y*.386);
    vec2 center=mix(plot.xy,meter,morph);
    vec2 extent=mix(plot.zw,vec2(.304,.285),morph)*trim;
    float melt=.0;
    wetN=vec3(.0,1.,.0);
    if(crest>.0){
        float distanceToCenter=length(center-vec2(.0,-2.46));
        float radial=4.34*crest-distanceToCenter;
        melt=max(smoothstep(-1.29,.88,radial),smoothstep(.95,1.24,crest))*smoothstep(.0,.24,crest);
        float median=1.-step(.51,abs(cell.x));
        float widen=smoothstep(.04,.64,melt);
        center.x-=.16*median*sign(cell.x)*widen;
        extent=mix(extent,vec2(.4171+.32*median,.3861),widen);
    }
    float index=.51+.4*sin((cell.y+.27*abs(cell.x))*.123)-.08*cos(cell.x*.76);
    vec2 timing=vec2(index,read-(.7*abs(cell.x)+abs(cell.y)*.13)*.00072);
    vec2 stereo=textureLod(song,timing,0.).rg;
    float level=cell.x<0.?stereo.r:stereo.g;
    float shapeA=pow(.5+.5*cos(.74*cell.x+.41*cell.y-now*2.35),1.16);
    float lift=mix(1.,.68+.54*level+.26*pulse,ice);
    float skyline=.19+level*(1.9+1.7*shapeA)+.13*shapeA+.32*pulse;
    float scaleY=mix(lift,skyline/max(block.z,.1),morph)*max(.000001,l);
    float cutoff=1.-smoothstep(.0,1.,vanish*1.67-.67*sat(dist/12.));
    float base=info.x*scaleY*cutoff;
    float h=info.y*scaleY*trim*cutoff;
    vec3 local=vert*vec3(extent.x,h,extent.y);
    vec3 world=vec3(center.x,base+.5*h-.012*(1.-l),center.y)+local;
    float fall=1.-smoothstep(sink-1.42,sink+1.42,distance(center,vec2(.0,-2.46)));
    world.y-=4.83*fall;
    if(crest>.0){
        vec2 district=world.xz-vec2(.0,-2.46);
        float radial=4.34*crest-length(district);
        melt=max(smoothstep(-1.29,.88,radial),smoothstep(.95,1.24,crest))*smoothstep(.0,.24,crest);
        vec2 shift2=normalize(district+vec2(.0001))*.13*sin(3.14159265*melt);
        district+=shift2;
        world.xz+=shift2;
        vec4 src=vec4(.13,.14,-1.34,.0);
        float relief=1.07*pressure(district,crest,src,audioLow,pulse);
        float top=1.89+water+relief;
        float target=top-.022-.88*(.5-vert.y);
        float keep=max(world.y,top+.17-.88*(.5-vert.y));
        world.y=mix(keep,target,melt);
        if(norm.y>.5)wetN=pressureNormal(district,crest,src,audioLow,pulse,1.07);
    }
    depth=-(view*vec4(world,1)).z;
    pos=world; N=norm;
    uvw=vert+.5;
    dimensions=vec4(extent,h,base);
    state=vec4(info.z,info.w,l*trim*cutoff,level);
    shift=vec3(ice,morph,melt);
    gl_Position=VP*vec4(world,1.);
}
