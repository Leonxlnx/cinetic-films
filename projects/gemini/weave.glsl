in vec2 uv;
in vec3 local;
in vec4 travel;
uniform sampler2D letters;
uniform float clock;
uniform int act;
uniform int style;
uniform int mode;
uniform float white;
uniform float fold;
uniform sampler2D prior;
uniform vec4 fmSource[2];
uniform vec4 printFrame[9];
uniform vec4 uiFrame[9];
uniform vec2 whiteLimits;
out vec4 fragColor;
const vec3 ivory=vec3(.997,.99,.915);
const vec3 midnight=vec3(.029,.039,.096);
const vec3 orange=vec3(1.,.304,.119);
const vec3 yellow=vec3(1.,.839,.438);
const vec3 blue=vec3(.037,.286,1.);
const vec3 lime=vec3(.826,1.,.563);
const vec3 dark=vec3(.017,.168,.099);
float exposedRule(float pos,float extent){
    float overlap=min(pos+extent,2.21)-max(pos-extent,-2.21);
    return max(.0,overlap)/(2.*extent);
}
void main(){
 vec2 p=uv;
 float t=clock;
 vec3 n=normalize(cross(dFdx(local),dFdy(local)));
 vec2 poster=p;
 vec2 interfaceAt=p;
 float window=1.;
 if(mode>0&&white>.0){
    // One field at a time comes to the same edge on both sides of
    // the passing seam, even when the two fonts have different widths.
    int id=3*act+(p.x< -410.?0:p.x<410.?1:2);
    vec4 A=printFrame[id],B=uiFrame[id];
    float centre=.5*(A.x+B.x);
    float radius=.5*max(A.z,B.z)+81.;
    float amount=smoothstep(-radius,radius,(1.27*white-.63)*1920.-centre);
    vec4 fit=mix(A,B,amount);
    vec2 origin=(p-fit.xy)/fit.zw;
    poster=A.xy+A.zw*origin;
    interfaceAt=B.xy+B.zw*origin;
    window=1.-step(.559,abs(origin.x));
 }
 vec2 tex=.5+poster/vec2(1920.,288.);
 vec3 type=texture(letters,tex).rgb*window;
 float hit=abs(travel.y);
 float wave=travel.x;
 float z=local.z;
 float lineHeight=51.;
 float margin=abs(p.x);
 float gaps=1.-smoothstep(38.,41.,abs(margin-420.));
 float bleed=smoothstep(854.,885.,margin);
 float ink=lines(p.y+12.,5.,24.)*(1.-smoothstep(41.,51.,abs(p.y)));
 float staff=ink*max(gaps,bleed);
 vec3 base=act==0?yellow:act==1?dark:blue;
 vec3 fg=act==0?midnight:act==1?lime:ivory;
 vec3 rail=act==0?orange:act==1?lime:vec3(.521,.924,1.);
 vec3 col=base;
 if(act==2){
    vec2 echo=poster+vec2(-21.,16.)*(1.+wave);
    float contour=texture(letters,.5+echo/vec2(1920.,288.)).b;
    col=mix(col,midnight,.41*contour*window);
 }else if(act==0){
    float angle=atan(p.y+14.,p.x-112.);
    float fan=cos(17.*angle+.87*t);
    float rays=smoothstep(-.08,.08,fan);
    col=mix(col,orange,rays*(.19+.44*hit));
 }else{
    float fold=sin(.009*p.x+.007*p.y-2.27*t);
    float frequency=lines(p.y+31.*fold,2.7,14.);
    col=mix(col,vec3(.199,.887,.565),frequency*(.173+.227*hit));
 }
 float rules=lines(abs(p.y)-108.,2.41,9.)*smoothstep(99.,107.,abs(p.y))*(1.-smoothstep(136.,141.,abs(p.y)));
 col=mix(col,rail,rules*.913);
 col=mix(col,fg,staff*.991);
 col=mix(col,fg,type.r);
 float shade=1.-.49*smoothstep(26.,234.,-z);
 float steep=1.-sat(abs(n.z));
 shade*=1.-.416*steep;
 col*=shade;
 col+=max(.0,n.x)*.084*vec3(.76,.89,1.);
 col+=max(.0,wave)*.047*vec3(1.,1.,.91);
 float trim=1.-smoothstep(1.,3.,144.-abs(p.y));
 col=mix(col,rail,trim*.85);
 if(mode==1&&act==1&&fold<.999){
    // Physically reduce the same mark. Its showtime and stage move up
    // through the widening gaps, arriving at their positions on the grid.
    float k=smoothstep(.0,.681,fold);
    float keys=smoothstep(.39,.786,fold);

    float age=2.193+fold*1.023;
    vec2 g=turn(p*vec2(1.,3.75),.015*sin(1.71*age)*(1.-k));
    float phase=.0052*g.x+1.3*age;
    float billow=.053*(sin(phase)*29.+12.*sin(.002*g.x-age*3.917));
    float row=g.y+42.+billow*(.95+.13*sin(.015*g.y));
    float flow=.111*row/13.07+phase;
    float tone=row+.189*(53.*sin(flow+1.63*age)+21.*cos(.171*row/13.07-.77*age));
    float pulse=sat(.5+.5*cos(.081*row/13.07+2.479*age-.002*g.x));
    vec3 fill=mix(vec3(.012,.148,.098),vec3(.071,.327,.218),smoothstep(-590.,390.,row));
    float ribs=lines(tone,3.2,15.711);
    fill=mix(fill,vec3(.359,1.,.703),ribs*(.311+.17*pulse)*(1.-.84*exp(-sq((g.y-278.)/101.))));
    vec2 title=vec2((g.x+2.*k)*1708./mix(1708.,714.,k),
              (row-42.*k)*301./mix(301.,136.*3.75,k));
    vec3 letter=mix(vec3(.869,1.,.571),ivory,.21+.16*pulse);
    float text=texture(prior,.5+title/FRAME).r;
    float shadow=texture(prior,.5+(title-vec2(-7.,21.))/FRAME).r;
    fill=mix(fill,dark,shadow*(1.-k));
    fill=mix(fill,letter,text);
    // The concert clock and room must land on the ink in the row.
    // Their sizes and optical centers differ from each other as well
    // as from the later Gemini text. Keep the four rules continuous.
    int idx=p.x<.0?0:1;
    vec4 initial=fmSource[idx],landing=printFrame[3+2*idx];
    float scaleY=mix(3.75,.84,smoothstep(.249,.817,fold));
    vec2 shift=vec2(initial.x,73.6);
    vec2 size=initial.zw/vec2(1.,scaleY);
    vec2 here=mix(shift,landing.xy,keys);
    vec2 span=mix(size,landing.zw,smoothstep(.483,.817,fold));
    vec2 coords=initial.xy+(p-here)*initial.zw/span;
    vec2 info=vec2(mix(p.x,coords.x,smoothstep(127.,446.,abs(p.x))),coords.y);
    float tag=texture(prior,.5+info/FRAME).g;
    // The four printed rules travel behind the condensed name.
    float inside=(1.-smoothstep(836.,911.,abs(title.x)))*(1.-smoothstep(148.,183.,abs(title.y)));
    float staffOnly=smoothstep(6.,33.,abs(info.x-initial.x)-.5*initial.z);
    tag*=1.-inside*staffOnly;
    tag*=1.-keys*(1.-smoothstep(335.,432.,abs(p.x)));
    fill=mix(fill,ivory,tag);
    float curtain=lines(p.y,2.1,14.8);
    fill=mix(fill,rail,curtain*smoothstep(.22,.86,fold)*.43);
    float gate=.5+.5*cos(PI*sat((fold-.83)*5.97));
    float registered=smoothstep(.0,.785,(1.-gate)-.072*sin(.008*p.x)*sin(PI*gate));
    col=mix(fill,col,registered);
 }
 if(mode>0&&white>.0){
    float wave=sin(.0104*p.y-.679*clock);
    float edge=1920.*(1.27*white-.63+.043*sin(white*PI)*wave)-p.x;
    float derivative=1.27+.043*PI*cos(white*PI)*wave;
    float aperture=.5*abs(whiteLimits.x-whiteLimits.y)*1920.*derivative;
    float extent=max(.031,max(.67*fwidth(edge),aperture));
    float traveling=smoothstep(-7.68-.5*extent,7.68+.5*extent,edge);
    // The white glyphs hand off at their exact UI height. The texture
    // includes seven units of bleed above and below the physical band.
    vec2 registerUV=.5+vec2(interfaceAt.x,interfaceAt.y*137./144.)/vec2(1920.,288.);
    float registeredType=texture(letters,registerUV).g*window;
    vec3 target=mix(vec3(.043,.051,.075),vec3(.89),registeredType);
    col=mix(col,target,traveling);
    // Measure coverage of the four physical rules over this time slice.
    float marker=exposedRule(edge-21.6,extent)+exposedRule(edge-7.2,extent)
                +exposedRule(edge+7.2,extent)+exposedRule(edge+21.6,extent);
    col=mix(col,rail,marker);
 }
 fragColor=vec4(col,1.);
}

