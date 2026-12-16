#include "pigment.glsl"
in vec3 place;
in vec3 surfaceNormal;
in vec3 at;
out vec4 result;
uniform float t;
uniform int look;
uniform float em;
uniform vec3 eye;
uniform float lens;
void main(){
    vec3 n=normalize(surfaceNormal);
    vec3 v=normalize(eye+vec3(0.,0.,lens)-place);
    n*=sign(dot(n,v));
    vec3 r=reflect(-v,n);
    // At less than one pixel of relief an MSAA fragment is occasionally
    // shaded just outside its triangle. Travel has a finite physical range.
    float d=clamp(at.z,0.,1.);
    float h=(r.x*.62+r.y*.66-r.z*.14);
    float incidence=.75*abs(dot(n,v))+.25;
    float band=sin(2.7*h+1.4*d-.12*place.y/em+t*1.1);
    float source=.47+place.x*.00064+place.y*.00025+.13*d+.12*band;
    vec3 c=spectrum(source);
    float lit=dot(n,normalize(vec3(-.2,-1.,-.28)));
    vec3 body=c*(.63+.26*lit+.18*band+.47*incidence)+.064;
    vec3 glaive=.88*c+.16;
    body=mix(body,glaive,exp(-8.*d));
    body+=vec3(.98,.937,.97)*(.18*bell((band+.81)/.18)+.40*bell((band-.74)/.25));
    float layer=d*5.;
    float delta=abs(fract(layer+.5)-.5);
    float pen=max(fwidth(layer),.009);
    float lace=(1.-smoothstep(.021,.021+pen,delta))*min(1.,.04/pen);
    if(look==3 || look==7 || look==9){
       body*=.6+.70*fract(layer+.02);
       body=mix(body,vec3(.996,.97,.99),lace*.85);
    }
    body+=vec3(1.,.9,.94)*.26*bell((d-.04)/.034);
    body*=.72+.35*ease(.08,.27,d);
    if(look==6)body=pow(max(body,vec3(.0)),vec3(1.33))*.528+.159*c*bell((d-.81)/.18);
    result=vec4(body,1.);
}
