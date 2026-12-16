// Exterior after rain. The sign and its surrounding reflections are separate.
in vec2 st;
out vec4 fragColor;
uniform mat3 turn;
uniform vec3 camera;
uniform vec4 eye;
uniform vec2 jitter;
uniform vec2 gate;
uniform vec4 optics;
uniform float clock;
uniform sampler2D door;
uniform float spillShift;
void main(){
 vec3 ray=transpose(turn)*vec3((st-.5-.5*jitter)*gate*2.,-eye.y);
 vec3 dir=normalize(ray);
 vec2 p=camera.xy+(.0-camera.z-2580.)/ray.z*ray.xy;
 vec2 center=vec2(.555,.419);
 vec2 lookup=center+(p-vec2(-55.,0.))/vec2(8700.,6525.);
 // Only the facade is used in the camera plate.
 lookup=clamp(lookup,vec2(.024,.022),vec2(.899,.92));
 float focus=gate.x<700.?4.44:1.18;
 vec3 raw=textureLod(door,lookup,focus).rgb;
 vec3 lift=pow(raw,vec3(2.27,2.08,1.82));
 vec3 ambient=lift*vec3(.081,.36,.594)+vec3(.001,.013,.028);
 float y=dot(lift,vec3(.21,.72,.07));
 vec3 warm=lift*vec3(.81,.359,.173);
 warm+=vec3(.27,.107,.04)*pow(smoothstep(.57,1.,y),3.);
 vec3 tone=mix(ambient,warm,.16+.83*smoothstep(.095,.68,y));
 float awning=1.-smoothstep(.15,.43,lookup.y);
 tone*=1.-.52*awning;
 vec2 h=(lookup-center)*vec2(1.,.93);
 float spill=exp2(-dot(h,h)*13.);
 tone+=vec3(.13,.01,.002)*spill*.25;
 tone+=vec3(.001,.021,.036)*(1.-spill);
 float echo=exp(-sq((lookup.y-.416)*13.2)-sq((lookup.x-.421)*18.84));
 tone=mix(tone,tone*vec3(.039,.194,.319)+vec3(.003,.043,.073)*echo,spillShift);
 fragColor=vec4(tone,19.7);
}

