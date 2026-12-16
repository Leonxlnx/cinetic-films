#version 330
// SURFACES
uniform mat3 rot;
uniform float lamp, s, focal, shutter, spin, printKey, extend, feed, turn, curl;
uniform float aperture, flash, exposure, tint, matte, markLight, reveal;
uniform sampler2D faceMap;
uniform sampler2D keyMap;
uniform sampler2D ringMap;
uniform sampler2D dialMap;
uniform sampler2D stockMap;
uniform sampler2D finder;
centroid in vec3 vNorm;
centroid in vec3 vPos;
centroid in vec3 vView;
centroid in vec3 vLocal;
flat in float vCode;
flat in float vExtra;
out vec4 outColor;
#define PI 3.1415926536
#define TAU 6.2831853072
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float gauss(float x){return exp(-x*x);}
float slope(float a,float b,float x){return sat((x-a)/(b-a));}
float noise(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float smoothNoise(vec2 p){
    vec2 f=fract(p);
    vec2 i=floor(p);
    f=f*f*(3.-2.*f);
    return mix(mix(noise(i),noise(i+vec2(1.,0.)),f.x),mix(noise(i+vec2(0.,1.)),noise(i+1.),f.x),f.y);
}
float sbox(vec2 p,vec2 b,float r){
    vec2 q=abs(p)-(b-r);
    return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
float soft(float edge,float w,float v){
    return 1.-smoothstep(edge-w,edge+w,v);
}
float contour(float dist,float width){
    float px=max(.002,fwidth(dist)*.61);
    return soft(width,px,abs(dist));
}
float wave(float x){
    float band=smoothstep(.041,.61,fwidth(x));
    return cos(TAU*x)*(1.-band);
}
float lobe(float v,float center,float width,float feather){
    return 1.-smoothstep(width,width+feather,abs(v-center));
}
// LAMP
float occlusion(vec2 p,vec2 c,float r,float h){
    float d=length(p-c)-r;
    float contact=exp(-max(0.,d)*4.);
    float softShadow=exp(-max(0.,d)*.6);
    float shift=length(p-c-vec2(.72+.24*lamp,-.92)*h)-r;
    float castShadow=soft(.18,.37+h*.26,shift);
    return 1.-.39*contact-.19*softShadow-.23*castShadow;
}
float aoRect(vec2 p,vec2 box,float r,float h){
    float d=sbox(p,box,r);
    float touch=exp(-max(0.,d)*3.3);
    float ds=sbox(p-vec2(.49+.25*lamp,-.53)*h,box,r);
    return 1.-.34*touch-.21*exp(-max(.0,d)*.58)-.23*soft(.14,.28+h*.35,ds);
}
float alphaFrom(sampler2D t,vec2 p,vec2 dimension){
    vec2 uv=p*vec2(1.,-1.)/dimension+.5;
    return texture(t,uv).r;
}
vec3 glass(vec2 p,vec3 ray,vec3 N,vec3 V){
    // Visible iris, optical tunnel and coated surfaces appear at different
    // depths. A rotating blade band remains attached to the spherical front.
    vec2 v=ray.xy/max(.39,ray.z);
    vec2 q=p/16.48;
    vec2 u=q-.30*v;
    float r=length(q);
    float w=length(u);
    float ph=atan(u.y,u.x);
    float view=sat(dot(N,V));
    vec3 rv=reflect(-V,N);
    vec3 layer=environment(rv,.018);
    vec3 c=vec3(.009,.013,.029);
    float close=.10+.456*aperture;
    float a=ph+.51*aperture;
    float l=mod(a,TAU/9.)-PI/9.;
    float d=cos(l)*w;
    float edge=d-close;
    float aa=max(.001,fwidth(edge)*.65);
    float mask=smoothstep(-aa,aa,edge);
    float sh=sin(9.*(a+.42*w));
    float strips=cos((ph+.46*w)*9.)*(1.-smoothstep(.041,.61,length(fwidth(u))*1.433/max(w,.001)));
    float pin=gauss((edge-.016)*59.);
    float facet=.38+.21*sh+.28*strips+.18*dot(normalize(u+.0001),vec2(.71,.61));
    vec3 iris=mix(vec3(.018,.021,.036),vec3(.083,.115,.140),sat(facet));
    // The parting lines start at the vertices of the iris. Each leaf slides
    // under its neighbor, with a bright chamfer on one side of the cut.
    float reach=max(.0,w-close);
    float leaf=9.*(a+.543*reach+.162*reach*reach);
    float edgeDist=atan(sin(leaf),cos(leaf))*w/9.;
    float px=max(fwidth(q.x),fwidth(q.y));
    float cutWeight=(1.-smoothstep(.0027,.012,px))*(1.-smoothstep(.59,.76,w));
    float score=gauss(edgeDist/max(.0025,.67*px));
    float lip=gauss((edgeDist-.0046)/max(.0017,.59*px));
    float finish=wave(w*128.73+.83*sin(leaf)*w);
    iris*=1.-cutWeight*(.52*score-.052*finish);
    iris+=vec3(.035,.047,.063)*cutWeight*lip;
    iris+=vec3(.092,.123,.155)*pin;
    c=mix(c,iris,mask);
    float R=length(u+.11*v);
    float grooves=wave(R*29.31);
    float steps=.41*gauss((R-.77)*31.)+.74*gauss((R-.83)*91.)+.63*gauss((R-.914)*54.);
    vec3 barrel=vec3(.022,.031,.049)+vec3(.089,.138,.187)*(.5+.5*grooves)+vec3(.21,.24,.31)*steps;
    c=mix(c,barrel,smoothstep(.71,.75,R));
    c*=1.-.77*smoothstep(.795,1.,r);
    // Each faint internal glint answers a real front reflection.
    vec2 shift=vec2(.33*lamp,0.);
    vec2 qa=q+.69*v;
    vec2 qb=q-.56*v;
    float b=gauss(length((qa-vec2(-.22,.11)-shift)*vec2(.9,1.35))*2.2);
    float t=gauss(length((qb-vec2(.32,-.36)+shift*.3)*vec2(1.2,.94))*2.73);
    c+=vec3(.022,.116,.265)*b+vec3(.111,.039,.249)*t;
    float outer=gauss((length(q+.33*v)-.80)*47.)*(.44+.31*q.x-.29*q.y);
    float inner=gauss((length(q-.53*v)-.535)*54.)*(.39-.35*q.x+.15*q.y);
    float ghost=gauss((length(.76*qa+.33*shift)-.23)*45.);
    c+=vec3(.13,.21,.33)*outer+vec3(.12,.078,.213)*inner+vec3(.021,.119,.156)*ghost;
    vec2 softbox=(q+vec2(.48,-.38)-.57*v-.49*shift);
    softbox=mat2(.76,.65,-.65,.76)*softbox;
    float tr=soft(0.,.019,sbox(softbox,vec2(.24,.065),.016));
    float strip=soft(0.,.009,sbox(softbox-vec2(.015,.102),vec2(.183,.016),.009));
    // At full stop-down, the two tiny round lights have the same location
    // and diameter as the ones in the kingfisher eye. The flag opens with
    // the blades. They travel up the glass while the softbox takes over.
    float openIris=smoothstep(.03,.714,aperture);
    vec2 lobeOffset=mix(vec2(.052,.074),vec2(.226,.289)+.8*shift-.071*v,openIris);
    float lampDistance=length(q-lobeOffset);
    float oval=soft(mix(.0164,.079,openIris),mix(.0018,.012,openIris),lampDistance);
    float small=soft(.0083,.0018,length(q-lobeOffset-vec2(-.0363,.0059)));
    float halo=gauss(lampDistance*mix(19.2,6.11,openIris));
    c+=vec3(.32,.68,.96)*(tr*.66+strip*.70)*mix(.19,1.,openIris);
    c+=vec3(.51,.89,1.)*halo*mix(.031,.24,openIris)+vec3(.45,.477,.499)*(1.-openIris)*small;
    c+=mix(vec3(.957,.973,.988),vec3(.51,.89,1.)*.333,openIris)*oval;
    c+=vec3(.67,.89,1.)*layer*(.048+.073*sq(1.-view)+.059*slope(.96,.1,r));
    c=mix(c,vec3(.011,.013,.019),smoothstep(.941,1.0,r)*.84);
    return c;
}

uniform float review;
vec3 projected(vec2 uv,float view);
vec3 lcd(vec2 xy,vec3 N,vec3 V,vec3 r){
    vec2 uv=xy/vec2(70.14,43.56)+.5;
    vec3 image=texture(finder,uv).rgb;
    if(review>=0.){
        vec2 q=(xy-vec2(.0,3.32))/vec2(65.93,65.93*42.96/69.6)+.5;
        image=projected(q,review/11.);
        float a=smoothstep(-14.97,-14.77,xy.y);
        float idx=clamp(floor(xy.x/3.29+6.),0.,11.);
        float selected=1.-smoothstep(.0,.93,abs(review-idx));
        float d=sbox(xy-vec2((idx-5.5)*3.29,-18.04),vec2(.227+.137*selected,1.04+.392*selected),.225);
        float coverage=soft(.0,max(.005,.57*fwidth(d)),d);
        vec3 col=mix(vec3(.051,.106,.236),vec3(1.,.276,.023),selected);
        vec3 field=mix(vec3(.991,.988,.959),col,coverage);
        image=mix(field,image,a);
    }
    float sub=wave(uv.x*925.)*.033+wave(uv.y*566.)*.017;
    image=(image+sub)*(.94+.05*sat(dot(N,V)));
    float a=pow(1.-sat(dot(N,V)),3.);
    vec3 reflected=environment(r,.056);
    image=mix(image,vec3(.029,.033,.044),.08+a*.26);
    image+=reflected*(.035+.22*a);
    return image;
}
// The print shader is expanded at this insertion point.
// PRINT_FUNCTION

void main(){
    int code=int(vCode+.49);
    vec3 p=vPos;
    vec3 loc=vLocal;
    vec3 n=normalize(vNorm);
    vec3 N=normalize(rot*n);
    vec3 V=normalize(vView);
    vec3 ray=transpose(rot)*V;
    vec3 L=normalize(vec3(-.69+.38*lamp,.72,.84));
    vec3 B=normalize(vec3(.76,.51,-.42));
    vec3 H=normalize(V+L);
    float key=sat(dot(N,L));
    float fill=sat(dot(N,normalize(vec3(.69,-.38,.67))));
    float rim=sat(dot(N,B));
    float front=sat(dot(N,V));
    float fresnel=pow(1.-front,2.7);
    vec3 reflected=reflect(-V,N);
    float rough=.10;
    if(code==CHROME||code==CUT||code==RIM)rough=.021;
    if(code==BLUE||code==BASE)rough=.17;
    vec3 env=environment(reflected,rough);
    vec3 c=vec3(.56);
    float light=.49+.46*key+.15*fill+.15*rim;
    float lineNoise=noise(gl_FragCoord.xy)-.5;
    float grain=smoothNoise(p.xy*41.+p.z*vec2(18.,7.14))-.50;
    float grit=.43*grain+.57*lineNoise;
    float ao=1.;
    vec2 f=p.xy;
    vec2 back=vec2(-p.x,p.y);
    vec2 top=vec2(p.x,-p.z);
    vec2 axis=f-vec2(19.51,1.08);
    vec2 dial=back-vec2(39.12,8.35);
    vec2 switchKey=back-vec2(39.12,-15.60);
    vec2 sh=top-vec2(-35.25,-4.18);
    vec2 slot=top-vec2(-7.50,5.67);
    vec2 grip=f-vec2(-45.28,1.44);
    vec3 cobalt=vec3(.062,.204,.801);
    vec3 oxide=vec3(.019,.059,.148);
    vec3 steel=vec3(.821,.853,.875);
    vec3 ember=vec3(1.,.318,.042);
    float r=length(loc.xy);
    if(code==BLUE||code==BASE||code==BOND){
        if(p.y>32.52&&sbox(slot,vec2(38.56,1.84),1.81)<.0)discard;
    }
    if(code==BLUE||code==BASE||code==DEEP){
        vec2 groove=p.xy+p.z*vec2(.59,1.02);
        float grain0=wave(groove.y*17.81+groove.x*.031);
        vec3 anodic=cobalt;
        float flank=smoothstep(.14,.91,n.y);
        float edge=pow(1.-front,1.6);
        float glint=smoothstep(.91,.995,dot(H,N));
        if(code==DEEP)anodic=vec3(.024,.080,.261);
        vec3 metal=(anodic*light+vec3(.049,.112,.192)*rim);
        c=metal+env*mix(vec3(.049,.096,.142),vec3(.25,.36,.51),edge);
        c+=vec3(.13,.20,.31)*glint+.014*grain0+.036*grit;
        if(code!=DEEP){
            if(p.z>9.6){
                ao*=occlusion(f,vec2(19.51,1.08),29.47,6.8+extend*.39);
                ao*=aoRect(grip,vec2(7.85,25.64),7.61,3.8);
                ao*=aoRect(f-vec2(-24.67,19.74),vec2(8.52,3.33),3.29,.72);
                ao*=occlusion(f,vec2(-11.15,19.74),2.21,.36);
                if(n.z>.88){
                    float ink=alphaFrom(faceMap,f-vec2(-23.56,-6.49),vec2(37.,27.));
                    c=mix(c,vec3(.98,.98,.98)*(.89+.14*key),ink);
                }
            }else if(p.z<-9.61){
                ao*=occlusion(back,vec2(39.12,8.35),11.32,2.83);
                ao*=aoRect(switchKey,vec2(9.30,5.81),5.78,1.89);
                vec2 page=back-vec2(-12.56,.96);
                float radius=page.x>0.?4.91:(page.y>.0?15.23:17.4);
                ao*=aoRect(page,vec2(38.42,24.83),radius,1.11);
            }
            if(p.y>31.8){
                ao*=aoRect(sh,vec2(11.13,7.29),7.18,2.52-shutter*1.41);
                ao*=aoRect(slot,vec2(38.80,2.02),2.01,.22);
                float shadow=smoothstep(1.81,2.85,slot.y)*gauss((slot.y-2.)/(1.+.42*feed));
                ao*=1.-.32*shadow*soft(37.,1.12,abs(slot.x))*smoothstep(.19,8.,feed);
            }
        }
        if(code==DEEP)ao*=.87+.13*key;
    }else if(code==CUT||code==CHROME||code==STEEL||code==PIN){
        float brush=.031*wave(r*21.49)+.023*wave(loc.z*14.77);
        if(code==STEEL)brush*=1.6;
        c=vec3(.132,.141,.174)*light+steel*env*.714;
        c+=.079*key+.051*grit+brush;
        if(code==STEEL)c=mix(c,vec3(.734,.781,.889)*light,.31);
        if(code==PIN)c=vec3(.88,.897,.817)*light;
    }else if(code==BOND||code==BLACK||code==REAR||code==SPRING){
        c=(code==BOND?vec3(.011,.016,.028):vec3(.043,.047,.061))*light;
        c+=env*(.064+.101*fresnel)+grit*.019;
        if(code==SPRING)c+=vec3(.172,.017,.002)*light;
    }else if(code==RUBBER){
        float theta=atan(n.x,n.z);
        vec2 q=vec2(grip.x+2.7*theta,grip.y);
        float k=.5+.5*wave(q.x*.63+q.y*1.47);
        float h=.5+.5*wave(-q.x*.63+q.y*1.47);
        float nub=(k*h-.25);
        float speck=pow(sat(dot(normalize(N+vec3(.05*nub,.14*nub,.04)),H)),19.);
        c=vec3(.035,.058,.114)*light+vec3(.072,.093,.122)*nub;
        c+=env*(.032+.066*fresnel)+.091*speck+.049*grit;
    }else if(code==TREAD||code==GEAR){
        c=(.146*light+env*.68)*vec3(.88,.914,.98)+grit*.047;
        if(code==TREAD)c=mix(c,vec3(.029,.071,.188)*light,.43);
        float theta=atan(loc.y,loc.x);
        float cycles=(code==TREAD?152.:69.);
        float fp=fwidth(theta*(cycles/TAU));
        // Preserve the silhouette but fade unresolved milling to a mean value.
        if(fp>.104){
            vec3 pile=normalize(rot*normalize(vec3(loc.xy,0.)));
            if(code==GEAR)pile=normalize(rot*normalize(vec3(-dial.x,dial.y,0.)));
            vec3 avg=environment(reflect(-V,pile),.161);
            vec3 a=(.144*light+avg*.665)*vec3(.90,.945,.98);
            if(code==TREAD)a=mix(a,vec3(.045,.094,.202)*light,.40);
            c=mix(c,a,smoothstep(.105,.61,fp));
        }
    }else if(code==RING){
        float turnLine=wave(r*15.3);
        float highlight=pow(sat(dot(reflected,normalize(vec3(-.7,.1,.76)))),2.);
        c=vec3(.063,.07,.092)*light+env*(.061+.091*fresnel)+.018*turnLine+.035*grit+.035*highlight;
        float ink=alphaFrom(ringMap,loc.xy,vec2(52.));
        c=mix(c,vec3(.816,.832,.878)*(.82+.21*light),ink);
        ao=.78+.22*smoothstep(17.88,19.1,r);
    }else if(code==RIM){
        float stepLine=.5+.5*wave(loc.z*4.6);
        c=vec3(.033,.039,.048)*light+env*(.074+.128*stepLine)+grit*.018;
        ao=.58+.42*smoothstep(20.3,23.91,loc.z);
    }else if(code==GLASS){
        c=glass(loc.xy,ray,N,V);
    }else if(code==FLASH){
        vec2 q=loc.xy;
        float prism=wave(q.x*3.48)+.39*wave(q.y*4.28);
        float edge=soft(.0,.63,sbox(q,vec2(7.4,2.38),2.3));
        float tile=gauss(length((q-vec2(3.9,.0))*vec2(.41,.44)))+
                   gauss(length((q+vec2(3.9,.0))*vec2(.41,.44)));
        c=mix(vec3(.48,.493,.61),vec3(.816,.846,.887),light);
        c+=vec3(.174,.132,.066)*tile+.067*prism+.072*env+.017*grit;
        c*=.81+.19*edge;
        c+=vec3(.42,.43,.46)*flash;
    }else if(code==AFGLASS){
        float rr=length(loc.xy);
        c=vec3(.015,.023,.043)+.061*env+gauss((rr-.91)*12.)*vec3(.071,.061,.17);
        c+=.48*soft(.171,.086,length(loc.xy-vec2(-.5,.51)));
    }else if(code==HOLE){
        c=vec3(.007,.009,.014);
        c+=.045*wave(loc.x*6.02)*wave(loc.y*6.19);
    }else if(code==SHUTTER||code==RUBY){
        float contact=(1.-shutter)*.28+.17;
        vec3 spec=env*(.084+.26*fresnel);
        c=ember*(.77+.23*key+.08*fill)+spec+.019*grit;
        c+=vec3(.18,.029,.0)*rim;
        if(code==SHUTTER){
            ao=.87+.13*smoothstep(34.56,35.28,p.y);
            float dotmark=length(loc.xy);
            c+=vec3(.067,.041,.018)*contour(dotmark-2.95,.07);
        }
    }else if(code==SLOT){
        c=mix(vec3(.029,.046,.09)*light+env*.107,steel*env*.73,smoothstep(34.14,34.24,p.y));
        c+=.018*grit;
    }else if(code==LCD){
        c=vec3(.011,.014,.025)+env*(.041+.36*fresnel)+.008*grit;
    }else if(code==SCREEN){
        c=lcd(loc.xy,N,V,reflected);
    }else if(code==DISK){
        float radial=wave(r*14.86);
        c=vec3(.068,.091,.171)*light+env*(.094+.11*fresnel)+.012*radial+.025*grit;
        float glyph=alphaFrom(dialMap,loc.xy,vec2(22.));
        c=mix(c,vec3(.73,.81,.94)*light,glyph);
        float track=gauss((r-5.14)*4.37);
        c*=1.-.22*track;
    }else if(code==KEY){
        c=mix(vec3(.914,.91,.878)*light,env,.34)+.031*grit;
        c+=vec3(.079,.085,.097);
        float ink=alphaFrom(keyMap,loc.xy,vec2(19.,12.));
        c=mix(c,oxide*(.84+.16*key),ink);
        ao=.68+.32*smoothstep(12.69,13.71,-p.z);
    }else if(code==FOIL||code==MARGIN){
        c=stock(code,loc,p,n,N,V,ray,env,light,fresnel,grit);
    }
    c*=ao;
    if(occlude>.001&&code!=FOIL&&code!=MARGIN){
        // A ray to the broad frontal lamp intersects the actual tilted card.
        // As it leans out, the penumbra follows the edge across the grip.
        vec3 lightDir=transpose(rot)*normalize(vec3(-.127-.021*lamp,.121,1.));
        float facing=dot(lightDir,cardMat[2]);
        float depth=dot(cardOffset-p,cardMat[2])/max(.04,facing);
        vec3 q=transpose(cardMat)*(p+lightDir*depth-cardOffset);
        float d=sbox(q.xy,vec2(37.,24.68),2.078);
        float spread=.23+.135*max(.0,depth);
        float shadow=(.168*soft(.0,spread,d)+.087*soft(.0,2.1*spread,d));
        shadow*=smoothstep(.015,.32,facing)*smoothstep(.0,2.,depth);
        c*=1.-occlude*shadow;
    }
    c+=vec3(.007,.010,.025)*rim+.006*lineNoise;
    c=mix(c,vec3(1.),.29*flash*smoothstep(.01,.95,n.z)*.54);
    c*=exposure;
    outColor=vec4(clamp(c,.0,1.),1.);
}
