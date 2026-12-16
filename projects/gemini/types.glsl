uniform float clock;
uniform vec2 jitter;
uniform sampler2D words;
uniform sampler2D mark;
out vec4 fragColor;
const vec3 ink=vec3(.0667,.0784,.1412);
const vec3 sheet=vec3(.977,.982,.997);
const vec3 orange=vec3(.929,.193,.054);
const vec3 green=vec3(.0078,.562,.331);
const vec3 blue=vec3(.056,.241,.966);
float quint(float x){
 x=sat(x);return x*x*x*(x*(x*6.-15.)+10.);
}
float phase(float a,float b){return quint((clock-a)/(b-a));}
vec4 atlas(vec2 xy){
 vec4 stamp=texture(words,.5+xy/vec2(1920.,512.));
 return stamp*step(max(abs(xy.x)-952.,abs(xy.y)-239.),.0);
}
float contour(float u,float w){
 float d=abs(58.*(u-.5))-.5*w;
 float a=clamp(.669*fwidth(d),.001,2.4);
 return 1.-smoothstep(-a,a,d);
}
vec3 pigment(int k){
 return k==0?orange:k==1?green:blue;
}
vec3 stocks(vec2 p){
 // Three original concert surfaces as type, in real running order.
 float line=p.y+.0;
 float first=aa(line+55.5);
 float concert=aa(line-55.5)-first;
 float a=atan(p.y+96.6,p.x-112.)+(clock-38.2)*.278;
 float ray=cos(a*22.);
 vec3 kick=mix(orange,vec3(1.,.361,.039),smoothstep(-.072,.072,ray));
 float h=.009*p.x+clock*2.7;
 float wire=lines(p.y+19.*sin(.057*p.y+h)+12.*sin(.0094*p.x-.74*clock),2.6,13.);
 vec3 hush=mix(vec3(.026,.404,.228),vec3(.239,.761,.414),wire);
 float loop=.0;
 for(int k=1;k<=5;k++){
    vec2 shift=vec2(14.1,-13.6)*float(k)*(1.+.157*sin((clock-38.1)*3.912));
    loop=max(loop,contour(atlas(p-shift).b,2.4));
 }
 vec3 fox=mix(blue,vec3(.246,.658,1.),loop);
 return mix(fox,kick,first)+concert*(hush-fox);
}
vec3 title(vec3 page,vec2 p,float shut){
 float lift=phase(39.19,40.252);
 float arc=sin(PI*lift);
 float width=mix(1671.,1548.,lift)+18.7*arc;
 float height=mix(362.,221.,lift);
 float kick=exp(-sq((clock-38.819)*4.37));
 height+=6.23*kick;
 float x=mix(.0,-11.,lift)+11.4*arc;
 float y=mix(-4.,-176.,lift)-17.3*arc;
 float r=phase(39.023,39.929);
 float grow=(1.-shut);
 vec2 center=vec2(x,mix(y,-11.,shut));
 vec2 scale=vec2(width/1668.,max(.0046,height*grow/333.));
 vec2 q=(p-center)/scale;
 vec3 background=page;
 // Shadows separate only during the upward movement. The wider final
 // spaces between words stay clear even through the third impression.
 float release=(1.-phase(41.567,42.071));
 for(int i=2;i>=0;i--){
    float d=float(i+1);
    vec2 offset=vec2(10.73,15.3)*d*release;
    offset+=arc*vec2(7.43*d,19.37*d);
    offset*=r;
    offset.y*=grow;
    vec4 old=atlas(q-offset/scale);
    float edge=contour(old.b,5.4);
    float rim=mix(old.r,edge,.816*arc);
    background=mix(background,pigment(i),rim*r*(1.-shut));
 }
 float body=atlas(q).r;
 float wipe=mix(-1227.,1190.,phase(39.132,39.889));
 float black=smoothstep(-18.,13.,wipe-q.x-23.*sin(.011*q.y+3.46*clock));
 vec3 face=mix(stocks(q),ink,black);
 background=mix(background,face,body*(1.-smoothstep(.908,1.,shut)));
 return background;
}
vec3 sentence(vec3 page,vec2 p,float shut){
 // The entire lower line opens from a single crease. Three independent
 // colored contours meet at each glyph before the solid black arrives.
 float sheetX=sat(.5+p.x/1571.);
 float fold=quint((clock-39.544-.507*sheetX)/.611);
 float lens=sin(PI*fold);
 float growth=sin(fold*PI*.5);
 growth+=.063*sin(fold*1.67*PI)*lens;
 float neck=1.-shut;
 // Under the leading O leave room for the blue impression above it.
 // As all three impressions rise, lift the fold that opens each next letter.
 float crease=mix(189.,40.,phase(39.72,40.078));
 float y=mix(crease,156.,growth)+36.*lens;
 vec2 center=vec2(.0,mix(y,11.,shut));
 vec2 scale=vec2(1572./1668.,.671*max(.0047,growth*neck));
 vec2 q=(p-center)/scale;
 float optical=smoothstep(.037,.184,fold)*(1.-smoothstep(.904,1.,shut));
 for(int i=2;i>=0;i--){
    float d=float(i+1);
    vec2 delta=vec2(9.4,11.44)*d*lens;
    float rim=contour(atlas(q-delta).a,5.917);
    page=mix(page,pigment(i),rim*optical*(1.-smoothstep(.731,.946,fold)));
 }
 vec4 glyph=atlas(q);
 float close=smoothstep(.312,.847,fold);
 float paper=mix(contour(glyph.a,4.87),glyph.g,close);
 return mix(page,vec3(.067,.071,.082),paper*optical);
}
vec3 signoff(vec3 page,vec2 p,float shut){
 float width=843.+17.*phase(42.234,43.214)+17.5*phase(42.811,45.339);
 float r=32.5*width/288.;
 float x0=width*(32.5/288.-.5);
 vec2 q=p-vec2(x0,.0);
 float fold=phase(42.213,42.55);
 float opening=fold*(r+5.);
 float reveal=phase(42.41,42.883);
 float left=abs(q.x);
 float h=abs(q.y);
 vec2 uv=.5+p/vec2(width,width*65./288.);
 vec3 realLogo=texture(mark,uv).rgb;
 float box=aa((max(abs(uv.x-.5),abs(uv.y-.5))-.499)*width);
 float lock=step(q.x,r+6.);
 float aperture=aa(max(h-opening,left-opening));
 float tip=mix(x0+opening,width*.5+116.,reveal);
 float uncover=aa(p.x-tip);
 float show=box*mix(uncover,aperture,lock)*smoothstep(42.197,42.314,clock);
 page=mix(page,realLogo,show);
 if(clock>=42.837)return page;
 float exposure=smoothstep(.624,.994,shut);
 // Negative space around the official spark is shaped by the four
 // original rules. Its visible colors and every path stay unmodified.
 float gate=mix(.0,1453.,phase(42.453,42.837));
 float tail=aa(abs(p.x)-mix(847.,1121.,reveal));
 for(int i=0;i<4;i++){
    float up=i<2?1.:-1.;
    float rib=(i==0||i==3)?14.3:4.71;
    float org=rib;
    float straight=p.y*up+org;
    vec2 v=vec2(opening-left,opening+org+up*p.y);
    float arc=length(max(v,.0))-opening;
    float d=left<opening?arc:straight;
    float a=aa(abs(d)-2.34)*aa(-v.y-1.7);
    float outside=smoothstep(-14.,3.,left-opening);
    float wipe=smoothstep(-3.,12.,left-gate);
    if(q.x>.0)wipe*=smoothstep(-17.,4.,p.x-tip+10.);
    float k=mix(1.-smoothstep(42.54,42.762,clock),wipe,outside);
    vec3 pen=i==0?orange:i==1?vec3(.938,.697,.017):i==2?blue:green;
    page=mix(page,pen,a*exposure*tail*k);
 }
 return page;
}
vec3 typeImage(vec2 p){
 vec3 color=mix(sheet,vec3(1.),phase(41.814,42.378));
 float compress=quint((clock-41.847-.163*(.5+p.x/1668.))/.461);
 if(compress<.99999){
    vec2 print=p/(1.+.021*phase(40.083,41.945));
    color=title(color,print,compress);
    if(clock>39.517)color=sentence(color,print,compress);
 }
 if(clock>42.)color=signoff(color,p,compress);
 return color;
}
#ifndef LOUVER
in vec2 st;
void main(){
 fragColor=vec4(typeImage((st-.5-jitter)*FRAME),1.);
}
#endif
