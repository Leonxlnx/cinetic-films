#include "pigment.glsl"
in vec2 ui;
in vec3 world;
in vec3 aim;
out vec4 result;
uniform sampler2D letters;
uniform vec3 eye;
uniform float lens;
uniform int look;
uniform float clock;
void main(){
   float a=texture(letters,ui).r;
   float x=world.x;
   float y=world.y;
   float z=world.z;
   float phase=.5-.48*cos(6.28318*(.37*(.5+x/2000.)-.0001*y-.00021*z+.03+.25*clock));
   vec3 tint=spectrum(phase);
   float dark=smoothstep(-910.,-280.,z);
   float contour=bell((y+.14*x)/220.)*bell(x/651.);
   vec3 paper=vec3(.982,.985,.99);
   float q=(.18+.65*dark)*(1.-contour*.65);
   vec3 color=mix(paper,power(vec3(.139,.15,.166)),q);
   float band=bell((aim.y-.34)/.5);
   vec3 dye=mix(tint,vec3(.934,.947,.976),.61+.28*dark);
   vec3 wash=mix(paper,dye,(.18+band*.71)*(.57+.36*dark));
   vec3 rgb=mix(wash,mix(color,tint,.24*band),a);
   result=vec4(rgb,1.);
}
