// Optical switch, in units of track half-height. Solid fillets on the rail and moving actuator.
vec3 local(vec3 p){
 p.xy=rot(pose.z*rad)*p.xy;
 p.xz=rot(pose.y*rad)*p.xz;
 p.yz=rot(pose.x*rad)*p.yz;
 return p;
}
float rail(vec2 p){
 p.x-=clamp(p.x,-.89,.89);
 return length(p)-1.;
}
float roundedJoin(float a,float b,float fillet){
 vec2 v=vec2(a,b)+fillet;
 return min(max(v.x,v.y),0.)+length(max(v,0.))-fillet;
}
float railShape(vec3 p){
 return roundedJoin(rail(p.xy),abs(p.z)-.135,.069);
}
float coinShape(vec3 p){
 return roundedJoin(length(p.xy)-.811,abs(p.z-.214)-.090,.078);
}
vec2 distances(vec3 p,float x){
 return vec2(railShape(p),coinShape(p-vec3(x,0.,0.)));
}
float sceneDist(vec3 p,float x){vec2 d=distances(p,x);return min(d.x,d.y);}
vec3 opticalEnv(vec3 r){
 float top=smoothstep(.15,.83,r.y);
 float bot=1.-smoothstep(-.89,-.44,r.y);
 float w=exp(-sq((r.y-.51*r.x-.79)/.116))*smoothstep(-.4,.21,r.z);
 float w2=exp(-sq((r.x-.16*r.y+.64)/.073))*smoothstep(.0,.45,r.y);
 float w3=exp(-sq((r.x-.8)/.13))*smoothstep(-.6,.47,-r.y);
 return vec3(.046,.074,.144)+top*vec3(.49,.65,.92)+bot*vec3(.57,.74,.98)
       +vec3(1.,.992,.98)*(w*2.7+w2*1.6)+w3*vec3(1.7,1.92,2.4);
}
vec3 hardware(vec2 p,vec3 bg){
 float z=knob.z;
 vec2 v=(p-knob.xy)*vec2(1.,-1.)/z;
 float x=mix(-.850,.850,knob.w);
 vec3 ro=local(vec3(.0,.0,7.8));
 vec3 rd=local(normalize(vec3(v,-7.8)));
 vec3 plane=ro-rd*((ro.z+.162)/rd.z);
 float fade=pose.w;
 float r=rail(plane.xy);
 float q=rail(plane.xy-vec2(.064,-.16));
 vec3 wall=bg;
 // A single short direct contact and a broader reflected pool on the white cyclorama.
 wall-=vec3(.064,.061,.056)*exp(-3.2*max(q,0.));
 wall-=vec3(.148,.138,.115)*exp(-12.*max(r,0.));
 wall-=vec3(.068,.056,.031)*exp(-sq(max(0.,q)/.215));
 wall+=vec3(.0,.005,.028)*exp(-sq((q-.13)/.24));
 if(length(v)>3.2)return mix(bg,wall,fade);
 float t=5.28,dist=2.;
 for(int i=0;i<45;i++){
   vec3 pp=ro+t*rd;
   dist=sceneDist(pp,x);
   t+=dist;
   if(dist<.00016||t>10.9)break;
 }
 if(t>10.9||dist>.00024)return mix(bg,wall,fade);
 vec3 a=ro+t*rd;
 vec2 eps=vec2(.00018,0.);
 vec3 n=normalize(vec3(sceneDist(a+eps.xyy,x)-sceneDist(a-eps.xyy,x),
                        sceneDist(a+eps.yxy,x)-sceneDist(a-eps.yxy,x),
                        sceneDist(a+eps.yyx,x)-sceneDist(a-eps.yyx,x)));
 float f=pow(1.-clamp(dot(n,-rd),0.,1.),3.);
 vec3 reflected=opticalEnv(reflect(rd,n));
 vec3 bent=refract(rd,n,.684);
 vec3 light=local(normalize(vec3(-.6,.85,1.2)));
 float diff=dot(light,n);
 float lobe=pow(max(0.,dot(normalize(light-rd),n)),86.);
 vec3 color=vec3(0.);
 vec2 part=distances(a,x);
 if(part.x<part.y){
    float h=rail(a.xy);
    float h2=rail(a.xy+bent.xy*.165);
    float band=exp(-sq((h+.135)/.084));
    float inner=exp(-abs(h2+.101)*27.);
    float edgeLight=exp(-abs(h+.064)*145.);
    float motion=(time-8.42)*2.34;
    float hot=exp(-sq((a.x-.35*a.y-motion)/.41));
    float line=exp(-sq((a.x-.35*a.y-motion+.17)/.067));
    vec3 clear=mix(vec3(.021,.283,.975),vec3(.072,.446,1.),clamp(.5+.51*a.y+.10*a.x,0.,1.));
    clear+=vec3(.017,.041,.018)*cos(1.63*a.x+time*2.1);
    clear=mix(vec3(.755,.768,.797),clear,smoothstep(.03,.84,knob.w));
    color=clear*(.65+.35*(1.-smoothstep(-.193,-.061,h)));
    color+=vec3(.025,.069,.046)*band;
    color+=vec3(.016,.14,.12)*inner;
    color+=vec3(.144,.28,.48)*edgeLight;
    color+=vec3(.3,.348,.40)*hot*(.06+.215*band+.25*edgeLight);
    color=mix(color,reflected,.037+.29*f);
    color+=lobe*vec3(.18,.37,.548);
    // The thin glass wall has two real boundaries and a polished silver lower edge.
    float lit=clamp(.28+.56*n.y-.19*n.x+.34*n.z,0.,1.);
    vec3 edge=mix(vec3(.045,.13,.42),vec3(.46,.79,1.),lit);
    edge=mix(edge,reflected,.24+.26*f);
    edge+=vec3(.118,.23,.248)*exp(-sq((h+.031)/.015));
    edge+=.42*exp(-sq((h+.048)/.0048))+.28*line;
    edge*=.79+.21*smoothstep(-.018,.068,a.z);
    color=mix(color,edge,smoothstep(-.061,-.053,h));
    color+=.26*exp(-sq((h+.056)/.0045));
    float d1=length(a.xy-vec2(x,0.))-.794;
    float d2=length(a.xy-vec2(x+.047,-.082))-.800;
    float ao=.26*exp(-abs(d1)*25.)+.33*exp(-max(d2,0.)*12.);
    color*=1.-ao;
    color+=vec3(.09,.17,.22)*exp(-sq((d1-.034)/.11))*max(0.,a.y);
 }else{
    vec2 k=a.xy-vec2(x,0.);
    float h=length(k);
    float sky=clamp(.55+.46*k.y-.24*k.x,0.,1.);
    vec3 porcelain=mix(vec3(.799,.833,.898),vec3(.962,.971,.985),sky);
    float sweep=exp(-sq((k.x-.37*k.y-.92*sin(time*3.1))/.53));
    porcelain+=vec3(.029,.031,.023)*sweep;
    porcelain+=vec3(.016,.018,.021)*sin(2.26*k.y+1.23*k.x+.51);
    // Pigmented ceramic catches the edge of the inlay on its underside.
    vec3 rim=mix(vec3(.363,.453,.673),vec3(.945,.963,.986),smoothstep(.102,.293,a.z));
    rim*=.85+.17*diff;
    rim+=vec3(.088,.13,.243)*exp(-sq((a.z-.156)/.014));
    rim+=.19*exp(-sq((a.z-.264)/.020));
    rim=mix(rim,reflected,.28+.26*f);
    color=mix(porcelain,rim,smoothstep(.733,.810,h));
    color+=.047*exp(-sq((h-.718)/.021))+.028*lobe;
    color+=vec3(.14,.155,.19)*exp(-sq((h-.761)/.013));
    color-=vec3(.066,.051,.030)*exp(-sq((h-.795)/.009));
    // The infinity sign is debossed into the ceramic, only legible in the macro.
    vec2 g=k*vec2(2.51,2.1);
    float h2=dot(g,g);
    float loop=h2*h2-(g.x*g.x-g.y*g.y);
    vec2 grad=g*(4.*h2)+vec2(-2.*g.x,2.*g.y);
    float mag=max(.00001,length(grad));
    float l=abs(loop)/mag;
    float bevel=dot(grad/mag,vec2(-.52,.855))*sign(loop);
    float visible=smoothstep(106.,290.,z);
    float aa=1.6*1920./res.x/z;
    vec3 inlay=porcelain*vec3(.775,.806,.848);
    inlay+=vec3(.185,.174,.149)*bevel*exp(-sq((l-.064)/.027));
    inlay-=.075*exp(-sq((l-.042)/.014));
    inlay+=vec3(.17)*sweep*.34;
    color=mix(color,inlay,visible*(1.-smoothstep(.078-aa,.078+aa,l)));
    color+=visible*.082*exp(-sq((l-.086)/.012))*(-bevel);
 }
 return mix(bg,clamp(color,vec3(0.),vec3(1.7)),fade);
}
