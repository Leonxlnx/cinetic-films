// Three sound signatures. The parallel rules carry both a position in the
// poster and a future row in the exported sheet.
in vec2 st;
out vec4 fragColor;
uniform vec2 jitter;
uniform vec2 outputSize;
uniform float phase;
uniform float clock;
uniform int act;
uniform int variant;
uniform int live;
uniform sampler2D ink;
const vec3 porcelain=vec3(.993,.994,.953);
const vec3 navy=vec3(.025,.051,.172);
const vec3 deep=vec3(.021,.071,.213);
const vec3 vermilion=vec3(1.,.232,.101);
const vec3 lemon=vec3(1.,.898,.402);
const vec3 forest=vec3(.012,.148,.098);
const vec3 jade=vec3(.359,1.,.703);
const vec3 azure=vec3(.051,.247,1.);
const vec3 ice=vec3(.613,.917,1.);
float impulse(float x,float decay,float w){
 return smoothstep(-.097,.0,x)*exp(-max(.0,x)*decay)*cos(w*max(.0,x));
}
vec4 read(vec2 p){return texture(ink,.5+p/FRAME);}
vec4 sharp(vec2 p){return textureLod(ink,.5+p/FRAME,clamp(log2(1920./outputSize.x)-.27,.0,1.46));}
float note(vec2 p,float t,float amp){
 float enabled=smoothstep(-1.,1.,t);
 return amp*cos(p.x*.008-t*6.28)*sin(p.y*.008+t*3.59)*enabled;
}
float sprung(float t,float t0,float t1){
 return 1.-pow(1.-smoothstep(t0,t1,t),2.);
}
// An angular discontinuity behind the left side of every O is not an
// ink edge. Evaluate the projected width of a spiral turn analytically.
float spiralInk(vec2 hit,float angle,float radius,float direction,float at){
    float interval=.11938;
    float pitch=interval/TAU;
    float thickness=.024;
    vec2 tangent=vec2(-hit.y,hit.x);
    vec2 grad=hit/max(radius,.0003)-tangent*(pitch*direction/max(sq(radius),.00003));
    float change=abs(dot(grad,dFdx(hit)))+abs(dot(grad,dFdy(hit)));
    float w=max(.0128,.66*change);
    float d=radius-pitch*angle*direction+.163*at;
    float ink=abs(fract(d/interval+.5)-.5)*interval;
    float coverage=1.-smoothstep(.5*thickness-w,.5*thickness+w,ink);
    return mix(coverage,thickness/interval,smoothstep(.31,.836,w/interval));
}
vec3 loopfox(vec2 p){
 float t=phase;
 float impact=impulse(t-.871,4.87,17.4)+.42*impulse(t-1.664,6.418,21.5);
 float start=1.-sprung(t,.18,1.04);
 float close=smoothstep(2.562,3.094,t);
 float first=1.-smoothstep(.187,1.041,t);
 if(live==0){first=0.;close=0.;}else start=.0;
 float center=mix(-396.,-376.,smoothstep(.0,.45,t));
 float dilation=exp(first*1.182+close*close*2.868);
 p=turn(p,-first*.197+close*.267)/dilation;
 float pitch=.098+.032*cos(t*2.7)+.143*impact;
 vec2 q=turn(p,pitch);
 q.y+=76.;
 q/=1.-.076*impact;
 float edge=sat(abs(q.y)*.00169);
 float swing=.00413*q.x-2.861*t-.196;
 float displacement=(42.+173.*start+48.*impact)*sin(swing+.00071*q.y);
 q.y+=displacement*(.917+.427*edge);
 q.x-=18.*sin(.00462*q.y+2.18*t);
 q.x+=start*273.*cos(.01342*q.y+.007*q.x+4.*t);
 q=mix(q,p+vec2(center,.0),first); q=mix(q,p+vec2(461.,.0),close);
 vec4 logo=read(q);
 vec3 base=mix(navy,azure,.18+.73*smoothstep(-616.,575.,q.y));
 // Multiple projections through a continuous traveling wave.
 vec3 shade=base;
 float strength=.0;
 for(int k=16;k>0;--k){
    float h=float(k);
    float v=h*30.42;
    float x=(.063+.17*sin(.182*h+t*1.67))*v;
    float w=1.+h*.022;
    vec2 samplePoint=(q+vec2(x,v))/w;
    samplePoint.y+=h*(3.25+3.46*sin(swing+.169*h));
    vec4 projected=sharp(samplePoint);
    float strength=1.-smoothstep(.0,16.6,h);
    vec3 fill=mix(vec3(.019,.059,.244),azure,.37+.31*strength);
    vec3 wire=mix(vec3(.297,.482,1.),ice,.47*strength);
    shade=mix(shade,fill,projected.r);
    shade=mix(shade,wire,projected.b*(.61+.28*strength));
 }
 vec2 e=q-vec2(.0,4.);
 vec3 color=shade;
 float speed=smoothstep(-.8,1.1,sin(.003*q.x-1.41*t));
 float outline=sharp(e).a;
 color=mix(color,navy,outline*.76);
 color=mix(color,porcelain,logo.r);
 // Tracer ink rolls inside the actual outline of each O. The third
 // counter becomes the next act's aperture. Its negative stays centered.
 if(live==1){
    for(int k=0;k<3;k++){
       float cx=k==0?-520.948:k==1?-269.813:461.588;
       vec2 fillet=q-vec2(cx,.0);
       fillet.x+=fillet.y*.076;
       vec2 hit=fillet/vec2(124.,179.);
       float angle=atan(hit.y,hit.x);
       float r=length(hit);
       float phase=(k==2?t-.202:t)+.43*float(k);
       float dir=k==0?1.:-1.;
       float seek=angle*dir-7.03*phase;
       float carry=pow(.5+.5*cos(seek),6.);
       float grip=(1.-smoothstep(.518,1.387,t))+smoothstep(2.142,2.733,t);
       float motion=spiralInk(hit,angle,r,dir,t);
       float ripple=motion*(1.-smoothstep(.59,.8,r));
       float rush=logo.r*exp(-sq((r-.739)*3.1))*carry;
       color=mix(color,ice,.83*grip*ripple*(1.-logo.r));
       color=mix(color,azure,.78*rush*grip);
       color+=vec3(.11,.12,.17)*carry*grip*exp(-sq((r-.426)*18.));
    }
 }
 // The blue below the silhouette is the first of the three data surfaces.
 vec2 r=turn(p,pitch*.536);
 r.y+=51.+16.*sin(swing);
 vec4 info=read(r);
 float data=live==1?smoothstep(.417,.816,t)*(1.-smoothstep(2.416,2.816,t)):1.;
 color=mix(color,ice,info.g*data);
 return color;
}
vec3 kicksun(vec2 p){
 float t=phase;
 float strike=impulse(t-.387,6.42,19.94)+impulse(t-1.214,6.19,21.76)*.576;
 if(live==1)strike+=.711*impulse(t-1.902,8.17,25.51);
 float start=1.-sprung(t,.17,.871);
 vec2 center=vec2(247.+128.*sin(1.32*t+.457),-76.+61.*cos(1.94*t));
 center*=live==1?smoothstep(.0,.581,t):1.;
 vec2 s=p-center;
 float r=length(s);
 float theta=atan(s.y,s.x);
 float tone=theta*11./PI+t*.281+.081*strike+(.369-.369*sprung(t,.0,.77));
 float blade=aa(abs(fract(tone)-.5)-.286);
 float turning=live==1?1.-smoothstep(.0,.724,t):.0;
 float fade=.098+.902*smoothstep(526.,713.,r);
 fade=mix(fade,1.,turning);
 vec2 labels=turn(p,.031*sin(t*3.4));
 float protect=smoothstep(222.,343.,labels.y)*smoothstep(291.,509.,abs(labels.x));
 fade*=1.-.927*protect*(1.-turning);
 vec3 back=mix(lemon,vermilion,blade);
 vec3 ground=mix(vec3(1.,.792,.247),vec3(1.,.875,.399),smoothstep(.0,690.,r));
 vec3 color=mix(ground,back,fade);
 vec2 q=turn(p,.031*sin(t*3.4));
 q.y+=71.;
 float splitGroup=step(58.,q.x);
 float crease=(floor((q.y+336.)/96.)-2.5);
 q.x+=crease*21.*strike*smoothstep(57.,233.,abs(q.x-58.));
 if(live==0)q.y+=start*211.*sign(sin(.01121*q.x));
 else{
    float split=splitGroup;
    float kick=1.-sprung(t,-.129,.452);
    float sun=1.-sprung(t,.028,.643);
    float strength=mix(kick,-sun,split);
    q.y+=1182.*strength;
    q.x+=84.*strength*sin(.013*q.y)*smoothstep(71.,276.,abs(q.x-58.));
    q.x+=51.*exp(-sq((q.y+42.)*.0037))*strike*sat((-q.x+21.)*.003);
 }
 float fan=.066*q.x;
 q.y+=fan;
 q*=1.-.067*strike;
 vec4 mask=read(q);
 vec2 shadowDir=normalize(q-vec2(476.,-128.));
 for(int k=21;k>0;--k){
    float z=float(k)/21.;
    vec2 x=q+vec2(61.,-42.)*z+shadowDir*(26.*z);
    float m=sharp(x).r*float(splitGroup==step(58.,x.x));
    vec3 swatch=mix(vermilion,vec3(.641,.013,.095),.61*(1.-z));
    color=mix(color,swatch,m);
 }
 color=mix(color,vec3(.042,.051,.085),mask.r);
 vec2 d=turn(p,.031*sin(t*3.4));
 vec4 info=read(d);
 color=mix(color,navy,info.g*(live==1?smoothstep(.359,.697,t):1.));
 return color;
}
vec3 hush(vec2 p){
 float t=phase;
 float hit=impulse(t-.418,4.42,18.35)+.63*impulse(t-1.116,7.,24.12);
 float lift=live==1?1.-smoothstep(.0,.647,t):0.;
 float hush=live==1?smoothstep(1.088,1.973,t):0.;
 vec2 q=turn(p,.015*sin(1.71*t));
 float phase=.0052*q.x+1.3*t;
 float billow=(sin(phase)*29.+12.*sin(.002*q.x-t*3.917))*(1.-.947*hush+lift*1.45);
 float distance=(q.y+42.)/(1.+.138*sin(phase+.172*t)*(1.-hush)+.126*hit);
 float row=distance+billow*(.95+.13*sin(.015*q.y));
 float pitch=13.07;
 float id=row/pitch;
 float flow=.111*id+phase;
 float v=row+(53.*sin(flow+1.63*t)+21.*cos(.171*id-.77*t))*(1.-.811*hush+.217*lift);
 float pulse=sat(.5+.5*cos(.081*id+2.479*t-.002*q.x));
 vec3 color=mix(forest,vec3(.071,.327,.218),smoothstep(-590.,390.,distance));
 float ribs=lines(v,3.2,15.711);
 color=mix(color,jade,ribs*(.311+.17*pulse)*(1.-.84*exp(-sq((p.y-278.)/101.))));
 vec2 text=vec2(q.x,row);
 text.x+=6.42*sin(.364*id+t*2.)*hit;
 text.y+=sin(.013*q.x-4.*t)*lift*67.;
 vec4 stamp=read(text);
 vec3 letter=mix(vec3(.869,1.,.571),porcelain,.21+.16*pulse);
 color=mix(color,forest,sharp(text-vec2(-7.,21.)).r*(1.-lift));
 float carrier=lines(v,3.8+9.*(1.-lift),15.711);
 float paper=smoothstep(.03,.46,1.-lift);
 color=mix(color,letter,stamp.r*paper*mix(carrier,1.,1.-lift));
 vec4 data=read(p);
 color=mix(color,porcelain,data.g*(1.-lift));
 return color;
}
void main(){
 vec2 p=(st-.5-jitter)*FRAME;
 vec3 c=act==2?loopfox(p):act==0?kicksun(p):hush(p);
 fragColor=vec4(c,1.);
}
