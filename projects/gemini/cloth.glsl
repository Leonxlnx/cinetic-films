flat in vec3 openings;
in vec3 local;
in vec4 surface;
in vec4 motion;
in vec4 chart;
in vec4 crest;
uniform sampler2D letters;
uniform vec3 across;
uniform vec2 body;
uniform vec2 head;
uniform float origin;
uniform vec3 starts;
uniform int thread;
uniform float clock;
uniform int variant;
out vec4 fragColor;
const vec3 ink=vec3(.059,.086,.173);
const vec3 paper=vec3(.882,.925,1.);
const vec3 header=vec3(.141,.282,.565);
vec3 ground(int i){
    return i==0?vec3(1.,.816,.286):i==1?vec3(.0235,.2,.114):vec3(.047,.282,.984);
}
vec3 reverse(int i){
    return i==0?vec3(.086,.075,.157):i==1?vec3(.788,1.,.569):vec3(1.,.98,.89);
}
vec3 threadColor(int i){
    if(i==0)return vec3(1.,.262,.027);
    if(i==1)return vec3(.339,.979,.383);
    return vec3(.037,.278,1.);
}
vec3 fringe(int i){
    if(i==0)return vec3(1.,.896,.418);
    if(i==1)return vec3(.858,1.,.601);
    return vec3(.35,.871,1.);
}
void main(){
 bool warp=thread>=3;
 int j=thread%3;
 vec3 n=normalize(cross(dFdx(local),dFdy(local)));
 float v=surface.x,h=surface.y,k=surface.z,over=surface.w;
 float lift=motion.x,spread=motion.y,enter=motion.z,square=motion.w;
 if(lift>.271&&gl_FrontFacing==warp)discard;
 float lead=chart.y;
 float normal=sat(h);
 float start=starts[j];
 float age=clock-start;
 vec3 base=warp?paper:threadColor(j);
 vec3 light=warp?vec3(.378,.611,1.):fringe(j);
 vec3 shade=warp?header:ground(j);
 vec3 deep=warp?vec3(.072,.138,.371):mix(base,ink,.656);
 vec3 color=mix(base,light,.041+.23*(1.-abs(k-1.5)*.51));
 float curved=pow(normal,.44);
 float diffuse=.544+.37*curved+.086*v;
 float eye=pow(sat(dot(normalize(vec2(-.61,.71)),vec2(v,h))),6.);
 float edge=smoothstep(.467,.511,abs(v+.111));
 float rim=.463*pow(1.-normal,2.);
 color=mix(color,base,.421*edge);
 color=mix(color,light,.726*eye);
 color=mix(color,deep,rim);
 color*=diffuse;
 float binding=lines((v+.161)*crest.x,1.31,3.8)*aa(abs(v-.438)-.371);
 float selvage=stripe((v+.694)*crest.x,1.78)+stripe((v+.417)*crest.x,.69);
 color=mix(color,light,.299*binding+.736*selvage);
 color=mix(color,light,aa(abs(k-2.)-.49)*.067);
 float transverse=warp?(local.y-across.z)/across.y:local.x/across.x+1.;
 float partner=round(transverse);
 float dist=abs(transverse-partner)*(warp?across.y:across.x);
 float depth=1.-smoothstep(-.93,.017,over);
 float partnerArrival=1.;
 if(!warp){
    int i=int(clamp(partner,.0,2.));
    float onset=starts[i];
    partnerArrival=smoothstep(onset-.083-.069*float(j),onset+.079-.069*float(j),clock);
    // Integrate the open interval across the penumbra of the strip above.
    // The blurred edges move apart with the real aperture. At full width
    // the whole cell is clear and the contact shadow is gone.
    float part=openings[i];
    float ext=(.5*body.y+12.)*part;
    float pen=mix(34.,11.,part);
    float y=local.y-across.z-float(j)*across.y;
    float lit=smoothstep(-pen,pen,y+ext)-smoothstep(-pen,pen,y-ext);
    partnerArrival*=1.-lit;
 }
 float occ=depth*(1.-smoothstep(43.,181.,dist))*aa(abs(partner-1.)-1.4)*partnerArrival;
 color*=1.-.55*occ;
 color=mix(color,deep,.24*(1.-sat((over+1.)*.57)));
 color+=.067*max(.0,n.x)*light;
 float phase=clock+.086*k+.131*float(j);
 float trigger=warp?lead-355.*(age+.336):local.x+1259.-1911.*(phase-27.244);
 float spark=lines(trigger,4.1,13.)*aa(abs(trigger)-46.);
 color=mix(color,light,.829*spark);
 if(variant>0){
    vec3 channel=mix(base,light,.138+abs(1.5-k)*.115);
    float band=surface.x*crest.x;
    float edge=aa(abs(band-4.)-3.1);
    float rail=aa(abs(band+6.11)-1.4);
    float tick=lines(lead+31.*k-clock*361.,1.14,11.)*aa(abs(v-.551)-.21);
    vec3 tint=mix(channel,light,.721*edge+.41*rail+.328*tick);
    color=mix(tint,deep,.571*pow(1.-normal,1.71));
    color*=.831+.176*normal+.027*v;
    color=mix(color,light,.672*lines(band,1.3,9.)*spark);
    color*=1.-.629*occ;
    color*=.967+.058*over;
    color+=.029*max(.0,n.x)*light;
 }
 // The letter belongs to the end of the actual vertical band. It grows
 // across all four strands without sliding when the loom opens.
 float cap=smoothstep(chart.w*2.+3.,chart.w*2.+13.,lead);
 float width=crest.z;
 float scale=mix(variant>0?.921:.714,1.,spread);
 vec2 p=vec2(chart.z+chart.x*width/scale,head.x+chart.w+(lead-chart.w)/scale);
 float glyph=texture(letters,.5+p/FRAME).r;
 vec3 plaque=mix(paper,header,glyph);
 if(warp){
    float edgeLight=aa(abs(lead-chart.w)-chart.w);
    vec3 surfaceInk=mix(color,variant>0?vec3(.014,.093,.316):header,glyph);
    color=mix(color,surfaceInk,edgeLight);
 }
 // Print color meets at each intersection before either surface takes
 // over. This makes the overpass continuous as both crossings flatten.
 float column=clamp(round(local.x/across.x),-1.,1.);
 int row=int(clamp(round((local.y-across.z)/across.y),.0,2.));
 float dx=abs(local.x-column*across.x)-body.x*.5;
 float dy=abs(local.y-across.z-float(row)*across.y)-body.y*.5;
 float cell=aa(max(dx,dy));
 float type=texture(letters,.5+local.xy/FRAME,-.57*smoothstep(29.611,29.953,clock)).r;
 vec3 print=mix(ground(row),reverse(row),type);
 vec3 page=mix(ink,print,cell);
 if(warp){
    float cut=aa(max(dx,abs(local.y-head.x-chart.w)-chart.w));
    page=mix(page,mix(paper,header,type),cut);
 }
 float distance=smoothstep(-.19,.018,(clock-29.254)-.000177*local.x);
 float transfer=smoothstep(.14,.981,spread+.13*distance);
 if(variant==0)color=mix(color,page,transfer);
 else if(warp){
    // The column index holds on the blue end band as the gap beneath
    // becomes the permanent dark rule between neighboring cells.
    float aperture=openings[j];
    if(lead>2.*chart.w&&dy<-(body.y*.5)*(1.-aperture)+12.*aperture)discard;
    float top=aa(abs(local.y-head.x-chart.w)-chart.w);
    vec3 fill=mix(ink,mix(paper,header,type),top);
    if(lead<2.*chart.w+2.)fill=mix(paper,header,glyph);
    color=mix(color,fill,smoothstep(.331,.938,spread));
 }else{
    float boundary=(clock-28.912-.051*float(j)-.271)/.376;
    float marker=(local.x+894.)/1788.;
    float delta=1788.*(boundary-marker);
    float rule=lines(delta,6.,17.)*aa(abs(delta)-42.);
    float received=smoothstep(-21.,18.,delta);
    vec3 before=mix(color,ground(j),.731*spread);
    color=mix(before,page,received);
    color=mix(color,reverse(j),rule*.813);
 }
 float initial=smoothstep(origin,origin+.092,clock);
 color=mix(vec3(.0431,.3412,.8157),color,initial);
 fragColor=vec4(color,1.);
}
