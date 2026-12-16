// The LoC Highsmith plate faces the southern edge of the roof. The large
// lettering sits behind a hand-traced occlusion of the actual skyline.
uniform sampler2D cityPrint;
uniform sampler2D signage;
uniform float titleX[6];
uniform float titleW[6];
uniform int stock;
uniform sampler2D dawn;
vec3 eclipseAir(vec2 local,vec3 sky,float radius,float px){
    vec2 v=local/max(1.,radius);
    float d=length(v);
    float edge=max(.008,px/radius);
    float t=atan(v.y,v.x);
    vec2 st=vec2(t/TAU+.5,max(.0,d-1.)/2.8);
    vec3 streams=textureLod(dawn,st,0.).rgb;
    streams=exp(streams*1.78)-1.;
    vec3 cold=vec3(.497,.741,1.);
    vec3 warm=vec3(1.,.592,.237);
    vec3 black=vec3(.0019,.004,.012)+sky*.048;
    vec3 profile=sky*.115+vec3(.004,.006,.014);
    vec3 rays=(cold*streams.x+warm*streams.y+vec3(.55,.38,.29)*streams.z*.64);
    rays*=.331+.123*cos(3.*t+.28)+.124*sq(sin(t*4.1+.73));
    float high=progress(.18,.374,time);
    vec3 colour=mix(black,profile+rays,progress(1.-edge,1.+edge,d));
    colour+=vec3(.63,.718,1.)*exp(-abs(d-1.)*8.2)*.183;
    colour+=vec3(.94,.78,.62)*gaussian((d-1.006)/(.013+edge))*1.12;
    if(stock>=4){
        vec2 shift=stock>=5?vec2(.553,.334)*(1.-.84*progress(.201,.419,time)):
            vec2(.553,.334)+vec2(.447,.248)*high;
        float split=ink(d-1.,edge)*(1.-ink(length(v-shift)-1.046,edge));
        colour=profile*.523+rays*.056*(1.-ink(d-1.,edge));
        colour+=warm*(split*1.71+gaussian((d-1.)/.22)*.134);
        colour+=warm*gaussian((v.x+.821)/.437)*gaussian((v.y+.47)/.317)*.37;
    }
    return colour;
}
vec3 dallas(vec2 p,float px){
    vec2 st=(p+centre)/vec2(1920.,1281.5);
    float lod=clamp(log2(px*2.)-.19,0.,9.);
    vec4 print=textureLod(cityPrint,st,lod);
    vec3 image=pow(max(print.rgb,vec3(0.)),vec3(2.23));
    float haze=progress(-40.,298.,p.y);
    float light=progress(-.14,.91,time);
    float dusk=progress(.67,1.85,time);
    vec3 base=image*vec3(.39,.486,.608);
    vec3 amber=vec3(1.,.616,.287);
    vec3 smoke=vec3(.008,.015,.023);
    float grey=lum(image);
    base=mix(base,vec3(grey*.46),.25);
    base=mix(base,smoke,.053+.12*haze);
    base+=amber*(.142+.22*(1.-light))*pow(grey,2.1);
    base*=1.-.39*dusk;
    vec2 sun=vec2(226.-38.*light,-200.-55.*light);
    float d=length(p-sun);
    float power=(.32+.71*gaussian((time-.361)/.35))*(1.-dusk);
    vec3 glow=amber*(.38*power*gaussian(d/353.)+.058*gaussian(d/986.));
    vec3 col=base+glow*(1.-print.a*.66);
    float shutter=1.;
    float sunrise=progress(.027,.43,time);
    if(stock>=3&&time<.649){
        float radius=mix(115.,5.,progress(.151,.493,time));
        vec2 liveSun=sun+vec2(-17.,-11.)*(1.-sunrise);
        vec3 first=eclipseAir(p-liveSun,image,radius,px);
        if(stock>=5){
            radius=115.;
            liveSun=vec2(208.25,-218.5);
            first=eclipseAir(p-liveSun,image,radius,px);
        }
        vec2 diamond=liveSun+(stock>=4?vec2(.695,-.718):vec2(.909,-.416))*radius;
        if(stock>=5){
            float reflection=progress(.186,.479,time);
            diamond=mix(diamond,sun,reflection);
            diamond+=vec2(17.,8.)*sin(PI*reflection);
        }
        float barrier=dot(p-liveSun,vec2(.74,-.51))+186.-1513.*sunrise;
        float drive=progress(.016,.609,time);
        float sky=progress(-186.,144.,barrier)*(1.-drive);
        float hot=gaussian((time-.304)/.146);
        vec3 dark=vec3(.001,.002,.006)+image*vec3(.084,.108,.142);
        vec3 plate=mix(first,dark,print.a);
        float occlusion=progress(.006,.431,time);
        vec3 spill=glassFlare(turn(p-diamond,.14),19.+73.*hot)*(.237+1.24*hot);
        spill+=amber*gaussian(length(p-diamond)/356.)*.217*hot;
        shutter=progress(.04,.64,time);
        float light=1.-progress(.26,.567,time);
        col=mix(col,plate,light);
        col+=spill*(1.-.44*print.a)*(1.-progress(.33,.56,time));
        if(stock>=5)shutter=progress(.338,.551,time);
    }
    float inkOpacity=0.;
    float beam=0.;
    vec3 dye=vec3(0.);
    for(int i=0;i<6;i++){
        float x=titleX[i];
        float w=titleW[i];
        float begin=(stock>=3?.048:-.196)+(stock>=3?.036:.043)*float(i);
        float one=settle(begin,.585+.026*float(i),time,3.21);
        vec2 shift=vec2(.055*x,-36.)*(1.-one);
        float y=-223.+(1.-one)*(432.-22.*float(i));
        vec2 q=p-vec2(x,y)-shift;
        float rot=.89*(1.-one)-.087*x/840.;
        vec2 v=q;
        float k=max(.086,cos(rot)+q.x*sin(rot)/2320.);
        v.x/=k;v.y*=1.-sin(rot)*v.x/2320.;
        if(abs(v.x)>w*.5+36.||abs(v.y)>278.)continue;
        vec2 local=v+vec2(230.+460.*float(i),260.);
        float prism=1.-one;
        vec2 offset=vec2(-.021*x-44.*sin(rot),12.+20.*prism);
        float deep=0.;
        float face=0.;
        float rim=0.;
        float lodLetter=clamp(log2(1.5*px/k)-.19,0.,8.);
        vec2 atlas=vec2(2760.,520.);
        vec2 uv0=local/atlas;
        vec2 token=textureLod(signage,uv0,lodLetter).rg;
        face=token.r;
        rim=gaussian((token.g*255.-129.)/8.5);
        deep=face;
        vec2 sampleCoord=uv0;
        float len=length(offset);
        float depth=0.;
        if(face<.998){
            float d=(128.-token.g*255.)/5.55;
            for(int j=0;j<20;j++){
                depth+=max(.37*px,d*.86);
                if(depth>len)depth=len;
                sampleCoord=(local-offset*depth/len)/atlas;
                token=textureLod(signage,sampleCoord,lodLetter).rg;
                d=(128.-token.g*255.)/5.55;
                deep=max(deep,token.r);
                if(depth>=len||deep>.997)break;
            }
        }
        float glaze=gaussian((p.x-.48*p.y-1960.*(time-.64))/204.);
        float sidelight=progress(-.2,.72,v.x/w+.71*v.y/351.);
        float mercury=gaussian((p.x+.41*p.y-1470.*(time-.981))/49.);
        vec3 side=vec3(.017,.015,.013)+amber*(.024+.194*glaze+.075*sidelight);
        if(deep>face+.004){
            vec2 delta=vec2(2.4)/atlas;
            vec2 normal=vec2(textureLod(signage,sampleCoord+vec2(delta.x,0.),0.).g-textureLod(signage,sampleCoord-vec2(delta.x,0.),0.).g,
              textureLod(signage,sampleCoord+vec2(0.,delta.y),0.).g-textureLod(signage,sampleCoord-vec2(0.,delta.y),0.).g);
            normal/=max(.001,length(normal));
            vec2 mirror=vec2(.52,.105)+vec2(.184,.043)*normal+vec2(-.43,.032)*light;
            mirror+=.094*p/vec2(964.,542.)+vec2(.074,.042)*(depth/len-.5);
            mirror.y=clamp(mirror.y,.02,.213);
            vec3 cloud=textureLod(cityPrint,mirror,2.96).rgb;
            float hitSun=gaussian((mirror.x-.489)*25.)*gaussian((mirror.y-.137)*64.);
            side+=vec3(.118,.132,.163)*pow(cloud,vec3(3.43))+amber*hitSun*.34;
        }
        vec3 front=mix(vec3(.002,.006,.012),vec3(.023,.037,.048),sat(.51+v.y/403.));
        front+=vec3(.11,.146,.199)*(.51*glaze+.064*mercury);
        front+=.046*image+.045*glow;
        if(stock==2)front=vec3(.674,.541,.346)*(.92+.4*sidelight)+.23*image;
        vec3 edge=vec3(.87,.64,.41)*(.16+.27*mercury+.26*glaze+.32*power*gaussian(d/163.));
        vec3 tone=mix(side,front,face)+edge*rim;
        dye=mix(dye,tone,deep);
        inkOpacity=max(inkOpacity,deep);
        beam=max(beam,rim*power);
    }
    col=mix(col,dye,inkOpacity*(1.-print.a)*(stock>=3?progress(.061,.227,time):1.));
    power*=shutter;
    col+=amber*.089*beam*shutter*(1.-print.a)*gaussian((p.x-sun.x)/337.);
    col+=amber*.093*gaussian(d/273.)*power;
    col+=glassFlare(turn(p-sun,.124),84.)*power*.62*(1.-print.a*.58);
    float shoulder=exp(-abs(p.y-sun.y)*.019)*gaussian(d/487.);
    col+=vec3(.13,.15,.22)*shoulder*power*.28;
    float corner=progress(.75,1.12,length(p/vec2(1127.,866.)));
    return max(vec3(0.),col*(1.-corner*.33));
}
