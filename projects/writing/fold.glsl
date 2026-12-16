#include "pigment.glsl"
in vec2 ui;
in vec3 world;
in vec3 aim;
out vec4 result;
uniform sampler2D letters;
uniform vec3 eye;
uniform float lens;
uniform int member;
uniform int pressureLayer;
uniform int look;
uniform float t;
void main(){
  vec3 albedo=vec3(.97,.977,.992);
  vec3 v=normalize(eye+vec3(0.,0.,lens)-world);
  vec3 n=normalize(aim);
  float noV=dot(n,v);
  float lum=dot(n,normalize(vec3(-.2,-.85,.45)));
  float haze=smoothstep(.0,1320.,-world.z);
  float x=ui.x, y=ui.y;
  float xworld=.5+world.x/2120.;
  float phase=.5-.5*cos(6.28318*(.49*xworld-.074*y-.00016*world.z+.008+.25*t));
  vec3 chroma=spectrum(phase);
  float a=texture(letters,ui).r;
  vec3 ink=power(vec3(.10,.106,.114));
  if(member==1){
    float gloss=smoothstep(.02,.45,.5+ui.x-.31*ui.y);
    ink=mix(ink,power(vec3(.22,.216,.233)),.24*(1.-gloss));
    if(look==1)ink=spectrum(.06+.86*x+.1*(1.-y));
      if(look==5)ink=vec3(1.);
    if(pressureLayer==1){
      // A word changes its mesh exactly where it passes back into the note.
      // Let the ink wash cross both meshes without a one-frame color jump.
      float hinge=t<4.2?3.19:5.3555;
      float share=1.-smoothstep(.046,.193,abs(t-hinge));
      share=max(share,1.-smoothstep(.0,.188,t));
      share=max(share,smoothstep(8.76,9.,t));
      if(share>0.){
        float wavelength=.5-.48*cos(6.28318*(.37*(.5+world.x/2000.)-.0001*world.y-.00021*world.z+.03+.28*t));
        float lift=bell((t-3.225)/.232)+bell((t-5.354)/.293);
        float hand=mix(3.215,5.364,step(4.2,t));
        float loc=(t-hand)*1097.;
        float pass=lift*bell((world.y+.048*world.x-loc)/227.);
        vec3 paperInk=power(vec3(.139,.15,.166));
        ink=mix(ink,mix(paperInk,spectrum(wavelength),.73*pass),share);
      }
    }
    result=vec4(ink*a,a); return;
  }
  float edge=min(y,1.-y);
  float danger=abs(noV);
  float light=pow(abs(lum)*.82+.18,2.);
  float back=1.-ease(-.4,.15,noV);
  vec3 fill=vec3(.915,.93,.966)*(.815+.18*light);
  float hue=.5-.39*lum-.14*noV;
  fill=mix(fill,chroma,.47+.51*hue);
  float caustic=.45*(-.5+y)+.12*sin(5.*x)-.36*lum;
  fill*=.72+.43*ease(.24,-.24,caustic);
  fill=mix(fill,chroma,.8*bell((caustic-.02)/.19));
  fill+=chroma*(.35*bell((caustic+.10)/.06)+.35*bell((caustic+.12)/.12));
  fill+=vec3(.86,.95,1.)*.56*bell((caustic+.14)/.07);
  float glint=bell((.24-min(danger,1.))/.105);
  float arc=bell((.38-lum+.36*(y-.5))/.29);
  fill=mix(fill,vec3(1.),.24*arc+.32*glint+.06*lum);
  float fringe=exp(-edge*24.)+.35*exp(-edge*6.);
  fill=mix(fill,chroma,sat(.60*fringe));
  fill+=vec3(.80,.825,.9)*exp(-edge*89.)*(.73+.25*glint);
  fill*=1.-.33*bell((world.y-.0)/280.)*bell((world.x-.0)/640.)*ease(-100.,-250.,world.z);
  ink=mix(ink,chroma,.165+.085*lum);
  ink=mix(ink,fill,.86*back);
  vec3 rgb=mix(fill,ink,a);
  if(look==8 || look==9){vec3 tint=vec3(.20,.29,.45); vec3 white=vec3(.98,.985,.99);vec3 c=mix(white,mix(tint,chroma,.38),.06+.20*light);c=mix(c,power(vec3(.35,.38,.43)),a*(1.-haze*.7));rgb=mix(white,c,(.68+.54*(1.-haze))*ease(.0,.08,edge));result=vec4(rgb,1.);return;}
  if(look==7){rgb=mix(ink,chroma,.3+.44*back);a*=ease(1.,.945,x);result=vec4(rgb*a,a);return;}rgb=mix(rgb,albedo,.42*haze);
rgb=mix(rgb,albedo,.085+.24*back);float stop=ease(1.,.945,x);result=vec4(rgb*stop,stop);
}
