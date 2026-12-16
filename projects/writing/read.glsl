#include "pigment.glsl"
in vec2 ui;
in vec3 world;
in vec3 aim;
out vec4 result;
uniform sampler2D letters;
uniform sampler2D marked;
uniform float mark;
uniform vec3 eye;
uniform float lens;
uniform int look;
uniform float clock;
uniform float force;
uniform float phase;
uniform float lead;
uniform float selected;
void main(){
   float a=mix(texture(letters,ui).r,texture(marked,ui).r,mark);
   float x=world.x;
   float y=world.y;
   float z=world.z;
   float wavelength=.5-.48*cos(6.28318*(.37*(.5+x/2000.)-.0001*y-.00021*z+.03+.28*clock));
   vec3 tint=spectrum(wavelength);
   float dark=smoothstep(-1060.,-220.,z);
   float shadow=bell((y+.14*x)/216.)*bell(x/577.);
   vec3 paper=vec3(.982,.985,.99);
   float q=force*(.164+.535*dark)*(1.-shadow*.73)+(1.-force);
   vec3 base=power(vec3(.139,.15,.166));
   vec3 color=mix(paper,base,q);
   float band=bell((aim.y-.34)/.5)*force;
   vec3 dye=mix(tint,vec3(.934,.947,.976),.61+.28*dark);
   vec3 wash=mix(paper,dye,(.18+band*.71)*(.57+.36*dark)*force);
   wash=mix(wash,mix(vec3(.84,.848,.863),tint,.21),selected);
   vec2 gate=min(ui,vec2(1.)-ui)*vec2(textureSize(letters,0))/294.;
   wash=mix(paper,wash,ease(.0,.036,min(gate.x,gate.y)));
   vec3 rgb=mix(wash,mix(color,tint,.24*band),a);
   float lift=bell((clock-3.225)/.232)+bell((clock-5.354)/.293);
   float hand=mix(3.215,5.364,step(4.2,clock));
   float loc=(clock-hand)*1097.;
   float pass=lift*bell((y+.048*x-loc)/227.);
   // Pulse stays in the ink. Its head points toward the next printed line.
   rgb=mix(rgb,tint,.73*pass*a);
   result=vec4(rgb,1.);
}
