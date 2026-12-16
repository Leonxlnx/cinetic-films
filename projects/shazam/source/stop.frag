in vec2 q;
uniform sampler2D word;
uniform sampler2D signature;
uniform vec4 droplet;
out vec4 color;

float up(float x,float y){return smoothstep(x,y,progress);}
float bump(float mean,float sigma){return exp(-sq((progress-mean)/sigma));}
float aa(float d,float w){return 1.-smoothstep(-w,w,d);}
float rimWidth(){return 1.26/size.y;}
vec3 pigment(vec2 p){
    vec3 surface=filmWave(vec2(.482,.641)+p*vec2(.511,-.723));
    float grey=lum(surface);
    vec3 warm=vec3(2.31,1.976,1.311);
    vec3 lightPaper=mix(vec3(.984,.681,.454),warm,smoothstep(.22,.91,grey));
    float edge=.03*sin(p.x*7.63-progress*2.35)+.036*cos(p.x*12.47+3.69*progress);
    float h=(p.y+edge)*1.13;
    float dip=smoothstep(.11,.47,-h);
    vec3 film=silkWave(vec2(.476,.621)+p*vec2(.417,-.536));
    vec3 accent=mix(vec3(.745,.034,.013),vec3(1.61,.186,.036),smoothstep(.17,.821,lum(film)));
    vec3 paper=mix(lightPaper,accent,dip*(.178+.831*smoothstep(.33,.628,grey)));
    paper*=.983+.039*texture(fields,p*3.771).x;
    return mix(paper,vec3(2.41,2.4,2.49),up(74.816,76.52));
}
vec3 sky(vec2 p){
    vec3 r=norm(stage*vec3(p*1.125,-lens));
    return sunrise(r);
}
vec3 field(vec2 p){
    float angle=.042*sin(p.y*9.31-progress*3.12)+.059*cos(p.y*5.39+progress*4.);
    float x=marks.y*2.26-1.071;
    float line=x+angle-p.x+p.y*.23;
    float field=smoothstep(-.171,.016,line)*up(71.11,71.69);
    vec3 src=sky(p);
    vec3 stock=pigment(p);
    float flare=exp(-sq(line*13.15))*up(71.2,71.71);
    return mix(src,stock,field)+flare*vec3(.713,.223,.071);
}
vec3 streakLamp(vec3 r){
    float label=exp(-sq((r.x*.81+r.y*.413-.61)*14.9));
    float lens=exp(-sq((r.z*.611+r.y*.813+.348)*19.2));
    float lamp=exp(-sq((r.x*.312-r.y*.687-.551)*13.2));
    vec3 reflection=bath(r,1.87);
    reflection+=vec3(1.31,1.72,2.03)*label;
    reflection+=vec3(2.17,.981,.378)*lens;
    reflection+=vec3(.443,.881,1.391)*lamp;
    return reflection;
}
float script(vec2 p){
    float u=progress-71.17;
    float reach=marks.y*2.26-1.074-p.x;
    float wake=exp(-sq((reach-.196)*2.277));
    float age=progress-75.026;
    float plunge=up(74.975+p.x*.47,75.978+p.x*.47);
    vec2 shift=vec2(-.063,.017)+plunge*vec2(.536,.237);
    shift.y+=.037*wake+.009*sin(p.x*7.772+progress*3.18);
    float turn=.049+.189*wake-.316*plunge;
    float scale=chorus.x*(1.-.86*plunge);
    vec2 local=rotated((p-shift)/scale,-turn);
    vec2 l=local;
    l.y*=1.+.321*wake+.267*plunge;
    l.x+=.003*sin(l.y*18.31+progress*1.56);
    vec2 uv=vec2(.5,.5)+l*vec2(.5625,-1.);
    float d=textureLod(word,uv,.0).r;
    d-=.087*(1.-smoothstep(-.113,.191,reach));
    d-=.126*up(75.335+.29*p.x,75.967+.29*p.x);
    return d*scale;
}
vec3 printedWord(vec2 p,vec3 c){
    float d=script(p);
    float under=script(p-vec2(.00726,-.013));
    float castInk=smoothstep(-.013,.018,under);
    float tight=exp(-sq((under+.01)*73.));
    float early=up(71.462,71.821)*(1.-up(75.53,76.074));
    c*=1.-(castInk*.261+tight*.249)*early;
    float eps=rimWidth();
    if(d < -eps)return c;
    vec2 dx=vec2(.0024,.0);
    vec2 g=vec2(script(p+dx.xy)-script(p-dx.xy),script(p+dx.yx)-script(p-dx.yx))/(2.*dx.x);
    float hydro=1.-exp(-max(.0,d)*71.2);
    float ridge=1.-hydro;
    vec3 micro=textureLod(fields,p*1.941,1.84).rgb-.5;
    vec3 n=norm(vec3(-g*ridge+micro.xy*.021,sqrt(max(.0,1.-sq(ridge)))+.031));
    vec3 r=norm(vec3(p*.324,-1.));
    vec3 R=reflect(r,n);
    float fresnel=.026+.951*pow(1.-sat(-dot(n,r)),3.66);
    vec3 gloss=streakLamp(R);
    vec3 red=mix(vec3(.681,.021,.011),vec3(1.29,.047,.006),sat(.71+.38*n.y));
    vec3 blue=mix(vec3(.004,.016,.298),vec3(.005,.126,1.366),sat(.754+.53*n.y));
    float shore=up(72.869+.506*p.x,73.101+.506*p.x);
    vec3 ink=mix(red,blue,shore)*(.774+.226*sq(2.*shore-1.));
    ink*=.834+.26*micro.r+.141*dot(n,light);
    ink+=gloss*(.033+.172*ridge);
    ink=mix(ink,gloss,fresnel*.71);
    return mix(c,ink,smoothstep(-eps,eps,d));
}
vec3 lensStop(vec2 p,vec3 c){
    float time=progress-70.576;
    float radius=droplet.z;
    vec2 center=droplet.xy;
    vec2 uv=(p-center)*vec2(sqrt(droplet.w),1./droplet.w);
    float d=length(uv)-radius;
    float live=1.-up(76.273,76.491);
    float eps=rimWidth();
    c*=1.-.213*exp(-sq((length(uv-vec2(.007,-.021))-radius)*69.))*live*up(70.57,70.99);
    if(d>eps||radius<.0001)return c;
    vec2 xy=uv/radius;
    float h=sqrt(max(.0,1.-dot(xy,xy)));
    vec3 N=norm(vec3(xy,h+.003));
    vec3 r=norm(vec3(p*.191,-1.));
    vec3 R=reflect(r,N);
    vec3 through=refract(r,N,.739);
    vec3 farSide=N-2.*dot(through,N)*through;
    vec3 exit=refract(through,-farSide,1.35);
    vec2 point=center+radius*(farSide.xy-exit.xy*(farSide.z+2.581)/min(-.28,exit.z));
    float edge=pow(1.-h,2.81);
    vec3 exterior=streakLamp(R);
    vec3 interior=field(point*.864+center*.136);
    float hold=up(71.91,72.51);
    float heat=marks.w;
    float shine=pow(sat(dot(R,light)),154.);
    vec3 warm=vec3(1.237,.091,.012);
    vec3 cold=vec3(.005,.084,1.092);
    vec3 material=mix(warm,cold,heat);
    vec3 draught=mix(interior*vec3(1.83,.749,.36),material,.36+hold*.59);
    draught*=.802+.41*N.y+.19*dot(N,light);
    draught=mix(draught,interior*(.671+.63*h),.37*(1.-hold));
    vec3 view=mix(draught,exterior,edge*.77+.041);
    view+=exterior*(.147-.093*hold)+vec3(1.71,1.31,.861)*shine;
    float pool=exp(-sq((R.y+.41)*6.13));
    view+=vec3(.843,.138,.047)*pool*(1.-.837*heat);
    return mix(c,view,aa(d,eps)*live);
}
float markLine(vec2 p,float t){
    // Arc-length flight. Only the two rounded ends and the semicircle carry ink.
    vec2 a=p*108.+vec2(17.442,-7.2);
    vec2 h=vec2(a.x+a.y,a.y-a.x)*.707106781187;
    const float r=34.697;
    const float start=35.206;
    const float finalEnd=14.167;
    const float mid=start+PI*r;
    float cursor=(mid+finalEnd)*t;
    float d=length(h-vec2(clamp(h.x,max(.0,start-cursor),start),r));
    if(cursor>start){
        float raw=h.x<.0?atan(-h.x,h.y):h.y<.0?PI:.0;
        float theta=clamp(raw,.0,min(PI,(cursor-start)/r));
        d=min(d,length(h-r*vec2(-sin(theta),cos(theta))));
    }
    if(cursor>mid)d=min(d,length(h-vec2(clamp(h.x,.0,cursor-mid),-r)));
    float distanceTip=(d-11.254*smoothstep(.0,.108,t))/108.;
    return t>.9999?hook(p):distanceTip;
}
vec3 signatureEnd(vec2 p,vec3 c){
    float t=progress;
    float shrink=surge.z;
    float lock=surge.w;
    float roll=exp(-sq((t-78.57)*4.711));
    float guitar=bump(82.027,.149);
    float diameter=mix(.543,.2003,shrink)-.019*roll+.0039*guitar;
    float rise=.105*lock;
    vec2 local=(p-vec2(.0,.022+rise))/diameter;
    float width=rimWidth()/diameter;
    float radius=length(local);
    float a=markLine(-local,max(.093,surge.x));
    float b=markLine(local,surge.y);
    float d=min(a,b);
    float band=aa(d,width)*up(76.231,76.394);
    float curve=local.y*.59+.37;
    vec3 ocean=mix(vec3(.003,.084,1.41),vec3(.006,.251,1.73),sat(curve));
    float turned=smoothstep(-.576,.362,up(77.39,78.353)*2.12-1.42+.361*local.x+.18*local.y);
    float shell=up(77.327,78.416);
    float w=radius-shell*1.024-.06*sin(3.43*shell)*sq(1.-shell);
    float disc=aa(w,width);
    float outside=exp(-sq((length(local-vec2(.013,-.079))-1.)*7.71));
    vec3 paper=vec3(2.41,2.4,2.49);
    c*=1.-.179*lock*outside;
    vec3 disk=ocean*(1.+.034*local.y);
    disk+=vec3(.117,.246,.471)*exp(-sq((radius-.981)*86.))*lock;
    float highlight=exp(-sq((local.y+.031)*6.21))*exp(-sq((local.x-.014)*2.12));
    disk+=highlight*vec3(.004,.061,.14)*lock;
    disk+=vec3(.018,.19,.16)*guitar*exp(-sq((local.y-.33)*4.47));
    c=mix(c,disk,disc);
    float bevel=exp(-sq((d+.027)*42.81));
    vec3 ink=vec3(.005,.083,1.036)*(1.+local.y*.23);
    ink+=vec3(.12,.263,.61)*bevel;
    ink=mix(ink,paper,clamp(disc+turned*.033,.0,1.));
    c=mix(c,ink,band);
    // Last line appears bottom to top under the contracting blue disc.
    float lit=up(78.092+.341*p.x,78.893+.341*p.x);
    vec2 uv=vec2(.5,.5)+(p-vec2(.0,-.213+.043*lit))*vec2(.5625,-1.);
    float word=smoothstep(.163,.732,texture(signature,uv).r);
    c=mix(c,vec3(.0077,.014,.028),1.-pow(1.-word*lit,2.361));
    return c;
}
void main(){
    vec2 p=(gl_FragCoord.xy+shift*size*.5-.5*size)/size.y;
    vec3 c=vec3(2.41,2.4,2.49);
    if(progress<76.528){
        c=field(p);
        if(progress>71.291&&progress<76.147)c=printedWord(p,c);
        c=lensStop(p,c);
    }
    if(progress>76.169)c=signatureEnd(p,c);
    color=vec4(c,1.);
}
