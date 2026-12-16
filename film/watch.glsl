// A single cut steel bezel with fired blue timing marks and a sapphire end on the sweep.
float sat(float v){return clamp(v,0.,1.);}
uniform vec4 dial;
uniform vec3 wheel;
float solid(float x,float edge,float aa){return 1.-smoothstep(edge-aa,edge+aa,x);}
float stroke(float x,float line,float w,float aa){return solid(abs(x-line),w*.5,aa);}
vec3 clockface(vec2 p,vec3 under){
 float scale=dial.x;
 float age=dial.y;
 float spin=dial.z;
 float aperture=dial.w;
 float opacity=wheel.x;
 float tilt=wheel.y;
 vec2 m=(p-vec2(960,540))/scale;
 vec2 z=rot(.12*tilt)*m;
 z.y/=1.-tilt*.077;
 z/=max(.4,1.-.031*z.x*tilt);
 float r=length(z),angle=atan(z.x,-z.y);
 float arc=fract(angle/(2.*pi)+1.);
 float px=1920./res.x/scale;
 float nearEdge=exp(-abs(r-1.08)*11.);
 float face=smoothstep(.03,.70,age);
 vec2 L=vec2(-.42,-.906);
 vec2 w=z/(r+.00001);
 float light=dot(w,L);
 // A rotating rectangular softbox and a dark flag make the narrow bevel readable.
 float phi=angle-.17*spin;
 float key=pow(sat(.5+.5*cos(phi+.41)),21.);
 float box=pow(sat(.5+.5*cos(2.*phi-.73)),26.);
 float flag=pow(sat(.5+.5*cos(phi*2.+1.72)),6.);
 float reveal=smoothstep(-.095,.035,age*1.58+.04-arc);
 reveal=mix(reveal,1.,smoothstep(.59,.87,age));
 float show=opacity*reveal;
 vec3 cobalt=vec3(.023,.299,.934);
 vec3 col=under;
 // Ground contact stays outside the dial.
 float a=max(0.,length(z-vec2(.016,.052))-1.063);
 float shade=.105*exp(-a*10.)+.175*exp(-a*42.);
 col-=vec3(1.,.945,.84)*shade*show*(1.-aperture)*smoothstep(.907,.997,r);
 if(r>1.081)return col;
 float aa=max(.0006,px*.62);
 vec3 steel=vec3(.762,.781,.819)+.118*light+.21*box+.11*key-.167*flag;
 float h=(r-1.003)*49.;
 vec3 satin=mix(vec3(.922,.938,.966),vec3(.99,.994,1.),.55+.45*light);
 satin+=.012*sin(phi*6.)+.012*box;
 vec3 cut=mix(steel,satin,smoothstep(1.002,1.016,r));
 cut=mix(cut,steel,smoothstep(1.035,1.057,r));
 cut+=.15*exp(-sq((r-1.054)/.004));
 cut-=.11*exp(-sq((r-1.064)/.0035));
 cut+=vec3(.064,.077,.081)*cos(h*2.7+.33*light);
 cut=mix(cut,vec3(.16,.18,.23),.65*stroke(r,1.071,.0027,aa));
 // White enamel center, a slight recession and the hairline of the retaining ring.
 float enamel=1.-.107*exp(-abs(r-.987)*54.)-.014*pow(sat(r),2.);
 vec3 paper=vec3(enamel)+vec3(.009,.011,.014)*light*r;
 cut=mix(cut,paper,solid(r,.989,aa));
 cut+=.17*stroke(r,.996,.0035,aa);
 cut-=vec3(.15,.128,.097)*stroke(r,.986,.0022,aa);
 float center=(1.-solid(r,.779,aa))*smoothstep(.0,.45,age);
 center*=smoothstep(.7,.91,r);
 cut=mix(under,cut,center);
 col=mix(col,cut,show*solid(r,1.073,aa));
 // Sixty precise strokes. The long indices have a second reflective edge.
 float tr=arc*60.,nr=floor(tr+.5),du=abs(tr-nr)*.10471975*r;
 float strong=1.-step(.5,mod(nr,5.));
 float major=1.-step(.5,mod(nr,15.));
 float lineWidth=.0043+strong*.0055+major*.0021;
 float bottom=.897-.042*strong-.014*major;
 float ticks=solid(du,lineWidth*.5,aa)*solid(abs(r-(.938+bottom)*.5),(.938-bottom)*.5,aa);
 vec3 tickColor=mix(vec3(.565,.62,.712),vec3(.094,.128,.195),strong);
 tickColor=mix(tickColor,cobalt,major*.71);
 col=mix(col,tickColor,show*ticks*face);
 // The sweep is one continuous polished blue arc on the inside of the rim.
 float beamPos=spin*.146+.006;
 float trail=fract(beamPos-arc);
 float start=smoothstep(.04,.40,age);
 float hoop=stroke(r,.782,.007,aa);
 col=mix(col,vec3(.903,.914,.934),hoop*show);
 float tblue=exp(-3.15*trail);
 vec3 tip=mix(vec3(.023,.22,.85),vec3(.056,.514,1.),sat(light*.5+.5));
 float path=stroke(r,.782,.017,aa)*tblue*start;
 col=mix(col,tip,path*show);
 vec2 hand=vec2(sin(beamPos*2.*pi),-cos(beamPos*2.*pi));
 float d=length(z-hand*.782);
 col=mix(col,vec3(.062,.226,.62),.13*exp(-sq(d/.053))*show*start);
 col=mix(col,vec3(1.),solid(d,.033,aa)*show*start);
 col=mix(col,tip,solid(d,.021,aa)*show*start);
 float pointer=solid(abs(dot(z,vec2(hand.y,-hand.x))),.0074,aa)*solid(abs(dot(z,hand)-.872),.061,aa);
 col=mix(col,tip,pointer*show*start);
 // Spin through the crystal to the modeling view.
 col=mix(col,under,aperture*aperture);
 return col;
}
