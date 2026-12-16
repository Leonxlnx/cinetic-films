#include "pigment.glsl"
in vec2 tex;
in vec2 world;
in float compression;
out vec4 result;
uniform sampler2D shape;
uniform vec3 paint;
uniform float alpha;
uniform float clock;
uniform float glow;
uniform float inkLimit;
uniform int mode;
uniform vec2 sweep;
uniform vec2 extent;
uniform vec2 stop;
uniform vec2 shade;
uniform float zoom;
void main(){
   vec3 base=power(paint);
   float cover;
   float x=world.x;
   float y=world.y;
   float phase=.5-.48*cos(6.28318*(.37*(x/1920.)-.0001*y+.03+.31*clock));
   vec3 tint=spectrum(phase);
   if(mode==4){
       vec2 p=(tex-.5)*4.;
       float r=length(p);
       float body=1.-smoothstep(1.-.6*fwidth(r),1.+.6*fwidth(r),r);
       float edge=smoothstep(.14,1.,r+.16*p.x+.16*p.y);
       vec3 core=mix(base,power(vec3(.028,.057,.118)),glow);
       vec3 rim=spectrum(sat(shade.x+.27*p.x+.38*p.y));
       float gleam=bell((r-.78)/.093)*bell((p.x+p.y+.8)/.43);
       core+=glow*(rim*(.051+.53*edge+.27*p.y)+.72*gleam);
       float shine=exp(-5.*max(.0,r-1.))*glow*(1.-body)*.33;
       result=vec4((core*body+rim*shine)*alpha,(body+shine)*alpha);
       return;
   }
   vec4 layer=texture(shape,tex);
   cover=layer.r;
   if(mode==1){
       float focus=smoothstep(.0,.61,compression);
       vec3 flare=mix(tint,spectrum(shade.x),focus);
       base=mix(base,flare,focus);
       base+=.44*focus*focus;
       cover*=1.-smoothstep(.72,.977,compression);
   }else if(mode==2){
       base=mix(base,tint,compression*.77);
       vec2 delta=(world-stop)/extent.y;
       float kick=sweep.y*exp(-dot(delta,delta)*39.);
       vec3 cue=spectrum(sat(shade.x+.246*delta.x+.23*delta.y));
       base=mix(base,cue,kick*.93)+vec3(.30)*kick*kick;
   }else if(mode==5){
       base=mix(base,spectrum(sat(tex.x*1.04-.08+.09*sin(clock*1.19)+.13*(tex.y-.41))),glow);
   }else if(mode==8){
       base=vec3(.982,.985,.99);
   }else if(mode==7){
       // A letter’s stem grows at its dot. Local type weight and hue settle as
       // the travelling front arrives at the other end of the run.
       float extentX=max(sweep.y,1.-sweep.y);
       float dist=abs(tex.x-sweep.y)/extentX;
       float u=ease(.0,.59,sweep.x-.398*dist);
       float edge=bell((tex.x-sweep.y)*3.2);
       float baseline=shade.y;
       float launch=sin(u*3.14159265);
       vec2 q=tex;
       q.y=baseline+(tex.y-baseline)/max(.001,u+.087*launch*shade.x);
       q.x+=.052*launch*shade.x*sin(4.56*q.y)*(sweep.y-tex.x);
       cover=texture(shape,q).r*ease(.026,.216,u);
       float pulse=bell((u-.67)/.19)*(1.-ease(.831,1.,u));
       float tone=sat(.028+1.018*tex.x+.106*(tex.y-.53)+.133*launch);
       vec3 spectralInk=spectrum(tone);
       // Slightly deeper orange in settled type keeps the last strokes
       // as legible as the first blue ones when reduced to phone size.
       vec3 earth=power(vec3(.896,.369,.086));
       float warm=smoothstep(.745,1.,tone)*inkLimit;
       spectralInk=mix(spectralInk,earth,warm);
       base=mix(base,spectralInk,sat(glow+.73*pulse));
   }else if(mode==6){
       base=mix(base,spectrum(sat(.12+.86*tex.x+.11*(tex.y-.6))),sweep.x);
       cover*=smoothstep(shade.x,shade.x+.026,tex.x)*(1.-smoothstep(shade.y-.026,shade.y,tex.x));
   }
   cover*=alpha;
   result=vec4(base*cover,cover);
}
