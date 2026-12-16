in vec2 st;
out vec4 fragColor;
uniform mat3 turn;
uniform vec3 camera;
uniform vec4 eye;
uniform vec2 jitter;
uniform vec4 optics;
uniform float clock;
uniform sampler2D plate;
uniform sampler2D message;
// A bank of chōchin over the lane. Distances are in millimetres. Grids
// are pegged to cables, but shades swing individually on their hooks.
float shadeBank(vec3 ray,inout vec3 rgb){
 float t=clock;
 vec2 p=camera.xy-ray.xy*(camera.z/ray.z);
 vec2 grid=p/vec2(679.,897.);
 float sag=.087*sin(.31*grid.x-.28*t)+.079*cos(.157*grid.x+.43*t);
 grid.y-=sag;
 float row=floor(grid.y+.5);
 bool hero=row==0.;
 float drift=sin(row*2.7)*.247;
 grid.x+=drift;
 vec2 key=floor(grid+vec2(.0,.5));
 if(hero&&abs(grid.x)<3.27)return .0;
 // Ribbed paper, rolled lacquered ends and a single wire round the peg.
 vec2 local=grid-key-vec2(.5,.0);
 vec2 tag=rand2(key-vec2(74.34,1.22));
 float gust=.051*sin(.46*grid.y+3.1*t);
 float wobble=sin(t*(1.72+tag.x)+tag.y*6.28);
 vec2 q=spin(local-vec2(.022*wobble,.049*(tag.y-.5)),gust+.057*wobble);
 float y=q.y/.387;
 float width=.43*(.943+.071*tag.x);
 float edge=pow(max(.0001,1.-.93*pow(abs(y),6.)),.36);
 float x=q.x/width/edge;
 float aa=clamp(eye.x/360000.+.012,.013,.149);
 float hook=(1.-smoothstep(.005,.024+aa*.73,abs(q.x)))*step(.395,abs(q.y));
 float wire=1.-smoothstep(.0,.016+aa*.6,abs(local.y+.468));
 float ring=(1.-smoothstep(.0,.035+aa*.4,abs(abs(y)-1.0)))*(1.-smoothstep(.142,.203,abs(q.x)));
 float rig=sat(.53*hook+.76*wire+.92*ring);
 rgb=mix(rgb,vec3(.002,.003,.006)+vec3(.096,.049,.008)*ring*tag.x,rig);
 float body=1.-smoothstep(1.-aa,1.+aa,max(abs(x),abs(y)));
 // A compressive upward pulse, then a different circuit on each letter.
 vec2 at=(key+vec2(.5-drift,.0))*vec2(679.,897.);
 vec2 lookup=(at-vec2(18.,-12150.))/vec2(52470.,19831.)+.5;
 float m=textureLod(message,lookup,4.538).r;
 float glyph=smoothstep(.22,.74,m);
 float radius=length((at-vec2(0.,-315.))*vec2(.77,1.));
 float disturbance=t-6.64-radius/32600.+tag.x*.013;
 float surge=exp2(-sq(disturbance/.062));
 float spent=smoothstep(-.02,.16,disturbance);
 float age=t-7.045-lookup.x*.569-tag.y*.041-.096*abs(lookup.y-.64);
 float live=smoothstep(-.035,.04,age)*glyph;
 float onset=exp2(-sq((age-.028)*16.))*glyph;
 vec3 crimson=vec3(.173,.009,.0023)*(.63+.62*tag.x);
 float switchOn=smoothstep(5.58,6.76,t);
 crimson*=mix(.67,1.,switchOn);
 crimson*=1.-.634*spent;
 vec3 light=vec3(3.12,1.82,.474)*(.81+.33*tag.x+.072*wobble);
 light+=vec3(.123,.33,.741)*(.53+.81*tag.y);
 vec3 base=mix(crimson,light,live);
 base+=vec3(.738,.063,.003)*surge*(1.-live)*(.63+.48*tag.y);
 base+=vec3(3.15,1.201,.15)*onset;
 float glint=pow(.5+.5*sin(.271*key.x-.184*key.y+2.6*t),8.);
 base+=vec3(.016,.047,.09)*glint*(.27+.73*tag.x);
 base*=1.-.102*sat(-grid.y*.013)*tag.y;
 float cloth=.85+.19*noise(local*vec2(16.6,42.4)+key);
 float rib=cos(148.*y+.13*noise(key+q*7.));
 float fold=.88+.094*rib*(1.-smoothstep(.04,.08,aa));
 float shape=sat(1.-x*x);
 float shade=(.48+.85*pow(shape,.57))*(.36+.66*sat(1.-y*y));
 vec3 red=base*cloth*fold*shade;
 red+=vec3(.003,.011,.032)*pow(1.-shape,2.);
 red*=1.-.4*exp2(-sq((abs(y)-.81)*44.))*(1.-smoothstep(.036,.066,aa));
 rgb=mix(rgb,red,body);
 rgb+=base*max(0.,1.-body)*.026*exp(-dot(q,q)*.8);
 return sat(body+rig);
}
void main(){
 vec3 ray=transpose(turn)*vec3((st-.5-.5*jitter)*vec2(1920.,1080.),-eye.y);
 vec3 dir=normalize(ray+camera*vec3(.11,.12,.0));
 vec2 uv=vec2(.51,.52)+vec2(atan(dir.x,-dir.z)*.474,asin(clamp(dir.y,-1.,1.))*.73);
 uv=1.-abs(mod(uv,2.)-1.);
 vec3 sky=textureLod(plate,uv,3.7).rgb;
 sky=pow(sky,vec3(2.38,2.02,1.87));
 vec3 rgb=sky*vec3(.12,.54,1.58);
 rgb+=pow(dot(sky,vec3(.31,.56,.13)),4.)*vec3(2.1,.16,.022);
 rgb+=vec3(.002,.006,.02);
 float reveal=smoothstep(5.433,6.425,clock);
 rgb*=1.-.963*reveal;
 rgb+=vec3(.0015,.004,.012)*reveal;
 vec3 before=rgb;
 if(clock>5.132){
    float cell=shadeBank(ray,rgb);
    float gate=smoothstep(5.132,5.984,clock);
    rgb=mix(before,rgb,gate);
    float lens=mix(31.,.12,gate*cell);
    fragColor=vec4(rgb,lens*(1.-.94*reveal));
 }else{
    fragColor=vec4(rgb,31.);
 }
}
