in vec4 curve;
uniform float clock;
uniform mat3 turning;
uniform vec4 glass;
uniform vec2 jitter;
uniform vec3 across;
uniform vec2 interval;
uniform vec2 head;
uniform vec2 body;
uniform vec3 starts;
uniform float rise;
uniform float origin;
uniform int thread;
uniform int variant;
flat out vec3 openings;
out vec3 local;
out vec4 surface;
out vec4 motion;
out vec4 chart;
out vec4 crest;
float ease(float x){
 x=sat(x);return x*x*x*(x*(x*6.-15.)+10.);
}
float damp(float x){
 return sin(14.41*x)*exp(-6.7*x)*smoothstep(.0,.069,x);
}
void main(){
 float u=curve.x,v=curve.y,h=curve.z,k=curve.w;
 bool warp=thread>=3;
 int j=thread%3;
 float key=float(j);
 float center=(key-1.)*across.x;
 float start=starts[j];
 float turn=(clock-start);
 float reverse=warp?-1.:1.;
 float direction=(j==1)?-1.:1.;
 float heading=.5*(head.y-head.x);
 float enter=ease((turn+.381-.027*(k-1.5))/.821);
 float rebound=turn-.419;
 float end=clock-29.18;
 float align=ease((end-.051*key+.072)/.667);
 float broaden=ease((end+.091-.057*key)/.724);
 float lift=warp?smoothstep(28.71+.102*key,29.656+.079*key,clock):smoothstep(28.978+.09*key,29.682+.063*key,clock);
 float edgeA=mix(-1650.,-across.x-.5*body.x,ease((clock-28.926)/.227));
 float edgeB=mix(1650.,across.x+.5*body.x,ease((clock-29.327)/.223));
 float follow=warp?center:mix(edgeA,edgeB,u);
 float guide=warp?(center+894.)/1788.:sat((follow+894.)/1788.);
 openings=vec3(.0);
 if(variant>0){
    // A passing fold opens each of the four wires into the band.
    // The width at the crossing belongs to both surfaces.
    float delay=warp?.135*key:.376*guide+.051*key;
    float localAge=clock-28.912-delay;
    lift=ease((localAge+.097)/.337);
    // Give each crossing one clock. Its aperture cuts the vertical band
    // and lets light onto all the horizontal strips directly beneath it.
    vec3 widths;
    for(int col=0;col<3;col++)
        widths[col]=ease((clock-28.912-.135*float(col)+.031)/.324);
    openings=smoothstep(.073,.476,widths);
    broaden=warp?widths[j]:ease((localAge+.031)/.324);
 }
 float gauge=warp&&variant>0?42.:32.;
 float size=mix(gauge,(warp?body.x:body.y)*.25,broaden);
 float halfWidth=mix(14.31,.5*size,min(1.,1.16*broaden));
 if(variant>0)halfWidth=.5*size-(warp?.33:1.027)*(1.-broaden);
 float radius=mix(variant>0?4.7:11.57,.0001,lift);
 if(variant>0)h=sign(h)*pow(abs(h),.337);
 float finish=ease((clock-29.14)/.647);
 if(variant>0)finish=ease((clock-28.701)/.471);
 float left=mix(-1650.,-across.x-.5*body.x,finish);
 float tip=mix(986.,head.x,enter)-41.21*damp(rebound);
 float right=mix(2213.,across.z+2.*across.y+body.y*.5,finish);
 float distance=warp?mix(tip,right,u):mix(left,-left,u);
 if(variant>0&&!warp)distance=follow;
 float transverse=(k-1.5)*size+v*halfWidth;
 float lateral=warp?center:across.z+key*across.y;
 float along=warp?(distance-across.z)/across.y:distance/across.x+1.;
 float lead=warp?distance-tip:distance-left;
 float tension=(1.-lift)*smoothstep(origin,origin+.77,clock);
 // Adjacent plies have a common, tensioned wave. The phase intervals
 // preserve their physical gap, including at the most oblique crossing.
 float ripple=warp?sin(11.74*turn-.0059*distance+.012*k):sin(5.41*clock-.0068*distance+.101*k);
 float flex=warp?24.71*exp(-abs(turn-.014)*2.71):11.73;
 lateral+=tension*flex*ripple;
 float over=direction*reverse*cos(PI*along);
 float pulse=warp?1.:1.+.167*exp(-sq((clock-27.958-.214*key)*5.31));
 float z=rise*over*(1.-lift)*pulse;
 z+=h*radius*(warp?smoothstep(.0,7.,lead):1.);
 z+=7.1*reverse*lift;
 if(warp){
    z+=103.*(1.-enter)*exp(-lead*.0031);
    // Fold the underlay away from the aperture, never through the type.
    if(variant>0)z-=163.*smoothstep(.31,.731,broaden)
                      *smoothstep(heading*2.-9.,heading*2.+41.,lead)
                      *(1.-smoothstep(29.71,29.907,clock));
    z+=23.83*tension*sin(7.43*turn+k*.7+.0078*distance);
 }else{
    z+=25.*tension*sin(.0062*distance+clock*3.4+key);
 }
 vec2 xy=warp?vec2(lateral+transverse,distance):vec2(distance,lateral+transverse);
 // Let the rows and headers meet the same plane before handing the
 // glyphs to the flat sheet. The underpasses have already opened.
 z*=1.-smoothstep(29.756,29.962,clock);
 local=vec3(xy,z);
 surface=vec4(v,h,k,over);
 motion=vec4(lift,broaden,enter,align);
 chart=vec4(transverse/size,lead,center,heading);
 crest=vec4(halfWidth,tip,size,direction);
 vec3 q=turning*(local-vec3(glass.xy,.0));
 float d=glass.z-q.z;
 gl_Position=vec4(q.xy*glass.w/(FRAME*.5)+2.*jitter*d,d*1.0001-6.,d);
}
