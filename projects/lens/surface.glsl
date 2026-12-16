// Copper and glass under a sodium lamp. Scene-linear floating point output.
in vec3 P;
in vec3 N;
in vec2 uv;
in vec3 ink;
in vec3 style;
in float blur;
in float distanceToLens;
uniform vec3 camera;
uniform sampler2D flux;
uniform sampler2D art;
uniform int atlas;
uniform float clock;
uniform vec4 optics;
uniform vec4 event;
out vec4 fragColor;
vec3 paint(vec3 reason,vec3 source){
 return max(vec3(0.),reason*source);
}
vec3 glass(float nv,vec3 R){
    // Gassy core, outer tube and black glass discharge collars.
    float p=uv.y;
    float wave=style.z;
    float v=max(0.,style.y);
    float live=v*.88+.72*wave;
    vec3 tint=ink;
    float pulse=.994+.005*sin(p*87.+clock*31.);
    float core=smoothstep(.71,.95,nv)*(.24+.76*pow(nv,5.));
    float caustic=.6*exp2(-sq((nv-.42)*8.))+.3*exp2(-sq((nv-.2)*25.));
    float light=(.65+core*3.+caustic)*live*pulse;
    vec3 plasma=tint*(light+wave*3.2);
    plasma+=tint*tint*(1.9*core+.12)*live;
    plasma+=vec3(1.,.89,.59)*pow(core,2.)*(.29+1.15*wave)*live;
    vec3 rim=vec3(.39,.66,.97)*(.06+.7*pow(1.-nv,3.))*max(.08,1.-R.y);
    rim+=vec3(.9,.95,1.)*pow(max(0.,1.-abs(nv-.47)),90.)*.18;
    return plasma+rim;
}
vec3 source(vec2 pt){
 return textureLod(flux,pt,4.).rgb*.315+textureLod(flux,pt,5.3).rgb*.28+
        textureLod(flux,pt,6.45).rgb*.3;
}
float wet(vec2 p){
 vec2 cell=floor(p);
 vec2 f=fract(p)-.5-(rand2(cell)-.5)*.63;
 f.y+=.04*noise(p*10.0);
 float r=length(f)*7.;
 float hot=smoothstep(.3,.9,hash(cell+7.));
 return (.6*exp(-r*r*5.)+.91*exp(-sq((r-.91)*9.)))*hot;
}
vec3 shadeLight(vec3 n,vec3 Nview,float nv){
 float radius=cos((uv.x-.5)*6.283185);
 float y=uv.y*2.-1.;
 float height=1.-abs(y);
 float directed=pow(max(.0,n.z),.43);
 vec2 p=uv*vec2(1800.,710.);
 float slow=noise(p*vec2(.031,.01));
 float weave=noise(p*vec2(.11,.88)+1.2*slow);
 float stain=noise(p*vec2(.012,.006));
 float fold=noise(p*vec2(.34,.064));
 float fiber=noise(p*vec2(.92,.44));
 float u=(uv.x-.5)*6.2831853;
 float groove=p.y/12.3+.045*noise(p*vec2(.011,.005))+.057*uv.x+.22*style.z;
 float bend=fract(groove);
 float wrinkle=.67+.21*fold+.13*weave+.17*stain;
 float low=1.-smoothstep(.0,.145,abs(bend-.47));
 float cord=exp(-sq((bend-.43)*23.));
 float high=exp(-sq((bend-.604)*13.));
 float edge=smoothstep(.0,.12,height);
 vec3 paper=ink;
 float bulb=(.27+.74*pow(max(0.,1.-y*y),2.1));
 bulb*=.47+.68*directed;
 vec3 hot=paper*style.y*bulb*(.76+.24*edge);
 hot*=wrinkle*(.88+.2*fiber);
 hot*=1.-.25*low-.16*cord+.17*high;
 float thread=1.-smoothstep(.0,.013,abs(fract(uv.x*9.+.51)-.5));
 hot*=1.-.126*thread;
 float bands=abs(height-.142);
 float rim=(1.-smoothstep(.0,.028,bands))+.86*(1.-smoothstep(.0,.016,abs(height-.21)));
 hot=mix(hot,hot*vec3(.29,.089,.057),min(1.,rim));
 vec2 point=vec2(.5+u*.451,.5+y*.661);
 vec3 marks=texture(art,point).rgb;
 float inked=style.x<8.5?marks.r:(style.x<9.5?marks.g:marks.b*.92);
 inked*=(1.-smoothstep(.49,.504,abs(point.x-.5)))*(1.-smoothstep(.49,.5,abs(point.y-.5)));
 vec3 dye=vec3(.009,.007,.008)*(.53+.45*wrinkle);
 dye+=hot*.005;
 float shine=pow(max(0.,dot(Nview,n)),47.)*(.018+.016*high);
 float sideLight=pow(max(.0,dot(n,normalize(vec3(.8,-.52,.04)))),8.);
 vec3 result=mix(hot,dye,inked);
 result+=vec3(.99,.74,.38)*shine;
 result+=vec3(.071,.145,.24)*sideLight*pow(1.-nv,1.7);
 result+=vec3(.013,.072,.126)*pow(1.-nv,6.);
 return result;
}
vec3 diner(vec3 n,vec3 R,float nv){
 vec3 photo=texture(art,uv).rgb;
 if(event.z>.0&&style.y<.5){
    vec2 p=uv*vec2(960.,961.);
    float x0=437.+(670.-p.y)*.112;
    float x1=683.+(670.-p.y)*.055;
    vec2 donor=vec2(.765+.024*sin(p.x*.0291+p.y*.004),clamp(uv.y,.18,.72));
    vec3 red=texture(art,donor).rgb;
    float within=smoothstep(x0-8.,x0+2.,p.x)*(1.-smoothstep(x1-2.,x1+21.,p.x));
    within*=smoothstep(139.,149.,p.y)*(1.-smoothstep(656.,674.,p.y));
    float text=1.-smoothstep(.067,.81,photo.r-photo.g);
    red*=vec3(.94,.77,.71)*(.91+.14*noise(p*vec2(.124,.64)));
    photo=mix(photo,red,sat(within*event.z*(.44+text*.79)));
 }
 vec3 cold=vec3(.058,.093,.194);
 float turn=pow(max(.0,dot(R,normalize(vec3(.77,.21,-.13)))),6.);
 vec3 rim=cold*pow(1.-nv,3.8)*.83;
 if(style.y>.5){
   vec3 base=pow(photo,vec3(2.01))*vec3(.541,.48,.93);
   return base+rim*.36+cold*.08*turn+vec3(.003,.002,.006);
 }
 vec3 warm=pow(photo,vec3(2.141,2.23,2.13))*vec3(2.27,.863,.277);
 float paper=smoothstep(.256,.7,photo.r);
 vec3 dark=pow(photo,vec3(2.39))*vec3(.284,.333,.48)+vec3(.002,.003,.008);
 float red=smoothstep(.17,.56,photo.r-photo.g);
 vec2 a=(uv-vec2(.646,.437))*vec2(4.,2.854);
 float center=exp(-dot(a,a)*.88);
 float live=.952+.04*sin(clock*1.72)+.014*cos(clock*8.);
 vec3 base=mix(dark,warm*.48,paper);
 base+=red*paper*vec3(.772,.014,.003)*center*live;
 base+=warm*.38*center*paper;
 base+=vec3(.58,.061,.02)*red*pow(photo.r,3.);
 float detail=noise(uv*vec2(1280.,934.));
 base*=.916+.12*detail;
 vec3 back=pow(max(.001,dot(R,normalize(vec3(-.6,.7,-.32)))),23.)*vec3(.248,.161,.093);
 vec3 strip=pow(max(.001,1.-abs(R.x-.77)),29.)*vec3(.67,.84,1.);
 float ignited=event.w;
 if(ignited>.0){
    float black=1.-smoothstep(.213,.467,photo.r);
    float letters=black*smoothstep(.144,.169,uv.y)*(1.-smoothstep(.674,.69,uv.y));
    float core=letters*pow(sat(1.-photo.g*3.),.4);
    float fill=textureLod(art,uv,4.69).r;
    float stripe=1.-smoothstep(.24,.44,fill);
    base*=1.-.973*ignited;
    base+=ignited*vec3(.009,.029,.052);
    base+=ignited*(vec3(1.02,.058,.032)*letters+vec3(3.76,.46,.217)*core*(.257+.75*stripe));
 }
 return base+rim+back*.36+strip*.07*(.45+detail*.69);
}
vec3 noren(vec3 n,vec3 V,float nv){
 vec2 p=uv*vec2(1776.,1536.);
 vec3 type=texture(art,uv).rgb;
 float lint=noise(p*.54);
 float warp=noise(p*vec2(.036,.678));
 float weft=noise(p*vec2(.688,.025));
 float blot=noise(p*.0148);
 float crossed=.39*warp+.46*weft+.15*lint;
 float bias=.91+.18*blot;
 float yarn=(.63+.64*crossed+.08*lint)*bias;
 float printed=style.y<.5?type.r:type.g;
 printed=sat(printed-.049*pow(1.-crossed,1.44));
 float hem=min(p.x,1776.-p.x);
 float edge=min(p.y,1536.-p.y);
 float border=smoothstep(.0,20.,hem);
 float doubleCloth=1.-smoothstep(20.,27.,min(hem,edge));
 float stitch=exp(-sq((hem-10.)*.88))*smoothstep(-.4,.15,cos(p.y*.914));
 stitch+=exp(-sq((edge-10.)*.81))*smoothstep(-.4,.15,cos(p.x*.92));
 float shadow=exp(-sq((hem-22.)*.64))+exp(-sq((edge-22.)*.57));
 float seam=exp(-sq((hem-24.)*.816))+exp(-sq((edge-23.)*.771));
 float paper=pow(sat(dot(n,normalize(vec3(.861,-.29,.571)))),1.32);
 float moon=pow(sat(dot(n,normalize(vec3(-.25,-.35,.86)))),2.6);
 float angle=1.-nv;
 float darkside=pow(sat(dot(n,normalize(vec3(-.95,.23,-.27)))),1.7);
 vec3 cold=vec3(.002,.021,.036);
 vec3 warm=vec3(.233,.025,.009);
 vec3 substrate=style.y<.5?cold:vec3(.226,.009,.003);
 vec3 light=vec3(.19,.475,.91)*moon+vec3(1.,.53,.207)*paper;
 vec3 result=substrate*(vec3(.26,.26,.36)+1.56*light);
 vec3 dye=vec3(.874,.699,.476)*(.26+paper*.8+moon*.48);
 if(style.y>.5)dye=vec3(.871,.544,.216)*(.31+paper*.85+moon*.61);
 result=mix(result,dye,printed);
 result=mix(result,vec3(.711,.387,.136)*(.31+paper*.71+moon*.55),type.b);
 result+=cold*(.31+.48*blot)*moon*(1.-printed);
 result+=vec3(.04,.081,.152)*pow(angle,2.);
 result*=1.-.24*doubleCloth-.33*shadow+.27*seam;
 result+=vec3(.66,.38,.161)*stitch*.365;
 float falloff=exp(-sq(P.x*.00172)-sq((P.y-112.)*.002661));
 result+=vec3(.095,.028,.011)*falloff*(1.-doubleCloth*.73);
 result+=vec3(.233,.041,.013)*(1.-border)*(.55+.35*darkside);
 float shape=pow(sat(dot(normalize(vec3(.864,-.189,.468)),n)),2.256);
 float sculpt=.53+.42*paper+.783*shape;
 float self=1.-.791*style.z;
 float edgeFace=1.-.62*smoothstep(.71,.994,angle);
 result+=(1.-printed)*pow(angle,1.3)*vec3(.037,.076,.124)*sat(1.+n.x);
 result*=mix(vec3(.91,.886,.969),vec3(1.,.963,.891),shape);
 result*=mix(sculpt*1.12*edgeFace*self,.71+paper*.467,printed*.73);
 result*=yarn;
 return result;
}
vec3 liquid(vec3 n,vec3 V,float nv){
 vec2 screen=gl_FragCoord.xy/vec2(textureSize(art,0));
 vec3 I=-V;
 vec3 R=reflect(I,n);
 vec3 T=refract(I,n,.745);
 vec2 d=T.xy-I.xy;
 float fresnel=.023+.91*pow(1.-nv,3.7);
 bool bead=style.z>.5;
 vec2 offset=(d*.117+R.xy*.032)*(bead?.656:1.);
 vec3 through=texture(art,screen+offset).rgb;
 vec3 reflection=textureLod(art,screen+.271*R.xy,3.1).rgb;
 float first=pow(sat(dot(R,normalize(vec3(.43,-.618,.63)))),43.);
 float second=pow(sat(dot(R,normalize(vec3(-.363,-.83,.412)))),70.);
 float soft=exp(-sq((R.x-.416)*12.))*sat(.14+R.z);
 float fine=pow(sat(1.-abs(nv-.391)),67.);
 vec3 key=vec3(2.312,1.851,1.251)*(first+.87*second+.46*soft);
 key+=vec3(.403,.57,.856)*fine;
 float grain=noise(vec2(P.x,P.y+P.z)*.983);
 float syrup=bead?.63:.41+uv.y*.21;
 vec3 amber=vec3(.527,.167,.021)*(.196+.984*sat(n.z*.5+.5));
 vec3 body=mix(through*vec3(.881,.446,.223),amber,syrup);
 body+=amber*grain*.143;
 vec3 lighting=reflection*vec3(1.691,1.861,2.09);
 vec3 result=mix(body,lighting,.19+fresnel*.76);
 result+=key*(1.013+.41*grain);
 result+=vec3(.106,.152,.221)*pow(1.-nv,2.1);
 float line=pow(max(.0,1.-abs(nv-.43)),28.);
 result+=vec3(.363,.238,.137)*line;
 result=mix(texture(art,screen).rgb,result,smoothstep(-.47,2.1,P.z));
 if(!bead)result=mix(texture(art,screen).rgb,result,smoothstep(.0,.28,uv.y));
 return result;
}
vec3 cake(vec3 n,vec3 V,float nv){
 vec2 p=(uv-.5)*151.;
 vec3 colour=texture(art,uv).rgb;
 float stain=colour.r;
 float u=colour.g/max(.0001,stain);
 float fiber=noise(p*vec2(3.56,2.91));
 float soft=noise(p*.681);
 float grit=noise(p*5.591);
 float fine=noise(p*.183);
 vec2 a=vec2(p.x-.167*p.y,p.y*.953);
 float theta=atan(a.y,a.x);
 float tooth=cos(18.*theta+.281*sin(5.*theta));
 float radius=57.53+2.982*tooth-.443*tooth*tooth+1.061*sin(3.*theta+.75)+.7*sin(11.*theta+.5);
 float edge=radius-length(a);
 float soaked=1.-smoothstep(.0,8.4,edge);
 float base=.727+.17*soft+.115*fiber+.136*fine+.087*grit;
 float pore=smoothstep(.742,.977,soft*grit+.18*fine);
 float pits=pow(smoothstep(.66,.944,noise(p*1.63+vec2(11.,8.))),4.);
 // Fine irregularities in the wet paste. A cooler key gives the oil its sheen.
 vec2 perturb=vec2(fiber-.54,grit-.51)*.093+vec2(soft-.53,fine-.55)*.084;
 vec3 Nwet=normalize(n+vec3(perturb,.0));
 vec3 R=reflect(-V,Nwet);
 float spec=pow(sat(dot(R,normalize(vec3(.39,-.24,.92)))),163.);
 float shine=pow(sat(dot(R,normalize(vec3(.13,-.41,.84)))),114.);
 float side=sat(dot(n,normalize(vec3(-.64,-.34,.79))));
 vec3 white=vec3(1.162,.934,.699)*(.631+.39*side);
 vec3 blush=vec3(.825,.189,.231);
 vec3 pink=mix(white,blush,sat(.78+.18*colour.b+.19*soft));
 float pressure=stain;
 float wave=smoothstep(32.086,32.747,clock)*1.21;
 float energy=smoothstep(-.144,.091,wave-u);
 float scar=exp(-sq((wave-u)*9.1))*smoothstep(.0,.11,wave);
 float released=smoothstep(.0,.048,style.z+u-1.);
 pressure*=1.-.84*released;
 pink=mix(pink,vec3(.84,.061,.071),energy);
 vec3 body=mix(white,pink,pressure);
 body+=vec3(.962,.186,.063)*(scar+.066*energy)*pressure*colour.b;
 body*=base*(1.-.517*pore-.29*pits);
 body*=.938+.082*nv;
 body=mix(body,body*vec3(.71,.438,.189),sat(soaked*1.17-.08+.16*soft));
 body+=vec3(1.41,1.59,1.94)*(spec*.46+shine*.62)*(.23+.81*fiber);
 float oil=noise(p*.873+clock*.091);
 body+=vec3(.91,.767,.581)*pow(sat(oil+.073*grit),17.)*.52;
 body*=1.-.321*smoothstep(-.4,.74,-P.z);
 vec2 floor=P.xy/vec2(990.,595.)+.5;
 vec4 shadow=textureLod(flux,floor,2.71);
 float dim=smoothstep(33.141,34.389,clock);
 body*=1.-.879*dim;
 body*=1.-.55*shadow.a;
 body+=vec3(.047,.011,.003)*shadow.rgb;
 return body;
}
vec3 icing(vec3 n,vec3 V,float nv){
 vec3 R=reflect(-V,n);
 float front=pow(nv,2.2);
 float cream=style.z;
 float wake=style.y;
 float ridge=exp(-sq((nv-.697)*14.77));
 float rim=exp(-sq((nv-.219)*18.31));
 float sheen=pow(max(.0,dot(R,normalize(vec3(-.44,.76,.61)))),22.);
 float gleam=pow(max(.0,dot(R,normalize(vec3(.69,.41,.82)))),38.);
 float white=smoothstep(.391,.918,nv);
 float edgeLight=pow(sat(dot(n,normalize(vec3(-.37,-.81,.94)))),4.);
 float grain=noise(vec2(uv.x*62.,uv.y*343.));
 vec3 red=vec3(.76,.022,.023);
 vec3 light=vec3(1.32,.741,.334);
 vec3 glow=mix(red,light,cream);
 vec3 surface=mix(vec3(.261,.011,.003),glow,.176+.824*white);
 surface*=.39+.473*front+.081*grain+.181*sat(n.z);
 surface+=vec3(.483,.156,.118)*ridge*.337;
 surface+=vec3(.173,.118,.089)*rim;
 surface+=vec3(.92,.675,.536)*(sheen+gleam+.091*edgeLight);
 surface+=vec3(.148,.105,.086)*front*cream;
 surface+=vec3(.961,.277,.137)*wake*(.34+.84*nv);
 return surface;
}
void main(){
    if(atlas==3){
        fragColor=vec4(mix(vec3(.73,.163,.061),vec3(1.,.589,.28),style.z),1.);
        return;
    }
    if(event.x==1.&&atlas==0&&P.y>365.1&&style.x<3.5)discard;
    if(atlas==2&&P.y<364.9)discard;
    vec3 V=normalize(camera-P);
    vec3 n=normalize(N);
    if(dot(n,V)<0.)n=-n;
    vec3 R=reflect(-V,n);
    float nv=sat(dot(n,V));
    vec3 result;
    if(style.x>14.5&&style.x<15.5){
        result=icing(n,V,nv);
    }else if(style.x>13.5&&style.x<14.5){
        if(P.z<-.34)discard;
        result=cake(n,V,nv);
    }else if(style.x>12.5&&style.x<13.5){
        if(P.z<-.54)discard;
        result=liquid(n,V,nv);
    }else if(style.x>11.5&&style.x<12.5){
        result=noren(n,V,nv);
    }else if(style.x>10.5&&style.x<11.5){
        result=diner(n,R,nv);
    }else if(style.x>7.5&&style.x<10.5){
        result=shadeLight(n,V,nv);
    }else if(style.x>2.5&&style.x<3.5){
        result=glass(nv,R);
        if(atlas==1){
            fragColor=vec4(glass(.99,R),1.);
            return;
        }
    }else{
        vec3 key=normalize(vec3(-.72,-.72,.46));
        vec3 warm=normalize(vec3(1.,.5,.4));
        vec2 st=P.xy/vec2(1920.,960.)+.5;
        float angle=1.-nv;
        float c=style.x;
        vec2 p=P.xy;
        float grain=noise(p*.43);
        float grit=noise(p*1.3);
        float coat=noise(p*vec2(.08,.001));
        vec3 material=ink;
        vec3 env=vec3(.145,.245,.35)*(.44+.61*sat(dot(n,key)))+
                 vec3(.16,.095,.03)*(.4+.61*sat(dot(n,warm)));
        vec3 electricity=source(st)*(.13+.31*sat(style.y));
        float haze=exp(-abs(P.z)*.015);
        float cold=sat(dot(R,normalize(vec3(.4,-1.,.53))));
        float rim=sat(dot(R,normalize(vec3(-1.,-.24,.45))));
        vec3 chrome=vec3(.32,.68,.94)*(pow(cold,21.)+.14*pow(cold,4.));
        chrome+=vec3(1.0,.62,.22)*(pow(rim,24.)+.6*pow(rim,93.));
        float line=exp2(-sq((R.y+.28)*55.));
        chrome+=vec3(.84,.9,1.)*(line*.14+.03*pow(sin(R.y*8.)*.5+.5,9.));
        if(c<.5){
            // Weathered enamelled tray. Projection comes from a second view of
            // the light tubing, so its spill travels over the ribs as they move.
            vec2 fibre=p*vec2(.18,.011);
            float run=noise(fibre)*noise(p*.01);
            float ridge=pow(.5+.5*cos((p.x+style.z)*6.283185/49.),62.);
            float flake=smoothstep(.55,.9,grit*grain);
            float grime=.72+.17*grain+.19*run+.06*grit+.18*coat;
            float patina=wet(p*vec2(.118,.095));
            material*=grime;
            vec3 aux=textureLod(flux,st-.003*R.xy,3.0).rgb*.026;
            float shadow=textureLod(flux,st-vec2(.005,.01),4.).a;
            float thin=.5+.5*sin(p.x*6.283185/49.);
            float edge=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
            env*=.7+.3*smoothstep(.0,.036,edge);
            result=material*(env+electricity*2.7)+electricity*(.48+.12*thin+.22*grime);
            result+=aux*(.63+run*.64+ridge*.7);
            result+=chrome*(.031+.15*angle+.12*run+.126*patina);
            result+=vec3(.025,.037,.041)*flake;
            result*=1.-.33*shadow;
            result*=(1.-.66*ridge);
            result+=(electricity+env)*(.063*patina+.04*pow(ridge*thin,.65));
        }else if(c<1.5){
            float rough=.64+.19*grit+.22*grain;
            result=material*(env+electricity*.64)*rough;
            result+=(chrome+electricity)*(.12+style.y*.62)*rough*(.41+angle*angle);
            result+=electricity*.11*(.3+abs(n.z));
            result+=vec3(.08,.113,.132)*pow(angle,3.);
        }else if(c<2.5){
            result=material*(env+electricity)*(.62+.52*grit);
            result+=(chrome+electricity*.5)*(.022+.11*angle);
        }else if(c<4.5){
            result=material*style.y;
        }else if(c<5.5){
            vec4 raw=texture(art,uv);
            if(raw.a<.1)discard;
            result=pow(max(vec3(.00001),raw.rgb),vec3(2.2))*material*style.y;
        }else if(c<6.5){
            result=material;
        }else{
            bool sheet=style.z>.5;
            float breakage=smoothstep(.44,.94,uv.y)*noise(vec2(uv.x*69.,uv.y*8.-clock*7.));
            if(sheet&&breakage>.69)discard;
            float fresnel=.022+.97*pow(1.-nv,4.);
            vec3 ray=refract(-V,n,.746);
            vec2 lens=gl_FragCoord.xy/vec2(textureSize(art,0));
            vec2 shift=vec2(1.,1.778)*(R.xy+ray.xy*.36)*(.019+.005*noise(P.xy*.19));
            vec3 refracted=texture(art,lens+shift).rgb;
            vec3 reflected=texture(art,lens+vec2(R.x,R.y-.24)*.12).rgb;
            float hi=pow(max(0.,dot(R,normalize(vec3(.48,-.41,-.708)))),24.);
            float lamp=pow(max(0.,dot(R,normalize(vec3(-.38,-.58,-.71)))),19.);
            vec3 shine=(vec3(.28,.65,.95)*hi+vec3(1.,.41,.2)*lamp)*1.6;
            vec3 c0=mix(refracted,reflected,fresnel);
            vec3 c1=vec3(.9,.19,.046)*(1.-smoothstep(80.,225.,length(P-vec3(-144.,312.,758.))));
            result=c0*.78+shine+vec3(.027,.068,.12)*fresnel+c1*(fresnel*.65+lamp+.072);
            if(sheet)result=mix(texture(art,lens).rgb,result,smoothstep(.01,.38,uv.y));
        }
    }
    if(event.y>.0){
        vec3 off=vec3(.039,.003,.001)*(.5+.7*sat(n.z));
        result=mix(result,.044*result+off*max(.35,ink.r),event.y);
    }
    float focus=blur;
    if(style.x>13.5&&style.x<14.5)focus+=smoothstep(33.662,35.17,clock)*4.17;
    fragColor=vec4(max(vec3(0.),result),focus);
}
