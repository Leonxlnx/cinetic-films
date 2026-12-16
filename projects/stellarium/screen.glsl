// The planetarium sits behind a single sheet of smoked glass. All dimensions
// through the display functions are physical screen pixels in a 1920-wide GUI.
uniform sampler2D dialog;
uniform sampler2D controls;
uniform sampler2D sidebar;
uniform sampler2D options;
uniform sampler2D numerals;
uniform sampler2D legends;
uniform sampler2D cursor;
uniform sampler2D last;
uniform sampler2D sky;
uniform vec3 mount;
uniform vec3 rotation;
uniform vec3 arrow;
uniform vec4 stamp;
uniform vec4 lunar;
uniform float button;
uniform int rate;
uniform int isOpen;
uniform int returning;
uniform int hover;
float sdRound(vec2 p,vec2 side,float r){return rectangle(p,side-r)-r;}
float op=1.;
float px=1.;
float blur=0.;
float angle=0.;
vec3 alphaOver(vec3 c,vec4 pic){return pic.rgb+c*(1.-pic.a);}
vec4 card(sampler2D image,vec2 q,vec2 span){
    if(q.x<0.||q.y<0.||q.x>span.x||q.y>span.y)return vec4(0.);
    float rho=float(textureSize(image,0).x)/span.x;
    return textureLod(image,q/span,max(0.,log2(px*rho)-.28+blur));
}
vec3 exposure(vec3 c){
    vec3 y=pow(clamp(c*.944,vec3(0.),vec3(.996)),vec3(1./.48));
    vec3 a=2.32-2.08*y,b=.67*y-.118;
    return (b+sqrt(b*b+.708*a*y))/(2.*a);
}
vec3 typeOver(vec3 back,vec2 p,int j,vec2 start){
    p-=start;
    if(min(p.x,p.y)<0.||p.x>396.||p.y>44.)return back;
    float att=textureLod(legends,(p+vec2(.0,44.*float(j)))/vec2(396.,132.),max(0.,log2(px*4.)-.24)).r;
    return mix(back,vec3(.995),att);
}
float digit(vec2 q,float glyph,float zoom){
    q=q/zoom+vec2(16.,24.);
    if(min(q.x,q.y)<0.||q.x>32.||q.y>48.)return 0.;
    vec2 st=(q+vec2(glyph*32.,0.))/vec2(512.,48.);
    return textureLod(numerals,st,max(0.,log2(px/zoom*5.)-.34+blur)).r;
}
float number(vec2 p,float v){
    if(abs(p.y)>21.)return 0.;
    int n=v>999.?4:v>9.?2:1;
    float w=18.9;
    float id=floor(p.x/w+float(n)*.5);
    float center=(id-.5*float(n-1))*w;
    if(id<0.||id>=float(n))return 0.;
    float d=mod(floor(v/pow(10.,float(n-1)-id)+.0001),10.);
    return digit(p-vec2(center,0.),d,1.);
}
vec3 dialogue(vec3 back,vec2 p){
    vec2 q=p-vec2(230.,168.);
    float overhang=sdRound(q-vec2(421.,96.),vec2(420.,90.),3.);
    back*=1.-.40*exp(-max(0.,overhang)/7.);
    float edge=ink(rectangle(q-vec2(420.,90.),vec2(420.,90.)),.71*px);
    if(edge<=0.)return back;
    q=clamp(q,vec2(.01),vec2(839.99,179.99));
    vec3 col=card(dialog,q,vec2(840.,180.)).rgb;
    const float xs[6]=float[6](96.,257.,372.,492.,632.,772.);
    if(q.y>89.){
        float v[6]=float[6](stamp.x,4.,8.,stamp.y,stamp.z,stamp.w);
        float mark=0.;
        for(int i=0;i<6;i++)mark=max(mark,number(q-vec2(xs[i],134.),v[i]));
        col=mix(col,vec3(.067,.097,.149),mark);
        if(arrow.x<346.&&arrow.x>305.&&arrow.y<364.&&arrow.y>314.){
            col*=1.-.2*button*ink(rectangle(q-vec2(96.,164.),vec2(21.,11.)),1.);
        }
    }
    return mix(back,col,edge);
}
vec4 icon(vec2 q,int id,float sizeIcon){
    vec2 st=q/sizeIcon+.5;
    if(min(st.x,st.y)<0.||max(st.x,st.y)>1.)return vec4(0.);
    return textureLod(options,vec2((st.x+float(id))/12.,st.y),max(0.,log2(px*160./sizeIcon)-.11+blur));
}
float digits(vec2 q){
    if(abs(q.y)>19.)return 0.;
    float digits[19]=float[19](2.,0.,2.,stamp.x-2020.,10.,0.,4.,10.,0.,8.,12.,floor(stamp.y/10.),mod(stamp.y,10.),11.,
        floor(stamp.z/10.),mod(stamp.z,10.),11.,floor(stamp.w/10.),mod(stamp.w,10.));
    float spacing=16.48;
    int j=int(floor(q.x/spacing+.5));
    if(j<0||j>=19)return 0.;
    return digit(vec2(q.x-spacing*float(j),q.y),digits[j],.845);
}
vec3 desktop(vec3 back,vec2 p){
    vec3 col=back;
    if(p.x<105.&&p.y>287.){
        vec4 side=card(sidebar,p-vec2(0.,288.),vec2(104.,792.));
        col=alphaOver(col*(1.-.53*sat(side.a*5.)),side*vec4(1.194,1.194,1.194,1.));
        vec2 st=p-vec2(52.,462.);
        col=alphaOver(col,icon(st,9+isOpen,90.));
        if(hover==0)col=alphaOver(col,icon(st,11,94.));
    }
    if(hover==0)col=typeOver(col,p,0,vec2(124.,440.));
    if(p.y>884.&&p.x<1640.){
        vec4 bottom=card(controls,p-vec2(0.,886.),vec2(1640.,194.));
        col=alphaOver(col*(1.-.56*sat(bottom.a*5.)),bottom*vec4(1.205,1.205,1.205,1.));
        col=mix(col,vec3(.99),digits(p-vec2(1304.,950.)));
        if(p.x>1228.&&p.x<=1532.&&abs(p.y-1020.)<=38.){
            int i=int(floor((p.x-1228.)/76.));
            int id=i==0?(rate<0?1:0):i==1?(rate==0?8:rate==1?3:2):i==2?4:(rate>1?7:6);
            bool over=(i==3&&hover==1)||(i==0&&hover==2);
            vec2 st=p-vec2(1266.+float(i)*76.,1020.);
            col=alphaOver(col,icon(st,id,76.)*vec4(1.18,1.18,1.18,1.));
            if(over)col=alphaOver(col,icon(st,11,76.)*(.92-.28*button));
        }
    }
    if(hover>=1)col=typeOver(col,p,hover,vec2(123.,871.));
    if(isOpen==1)col=dialogue(col,p);
    float shift=progress(7.278,7.421,time)*(1.-progress(16.08,16.23,time));
    if(returning==1)shift=1.-progress(35.51,35.65,time);
    vec2 ptr=(p-arrow.xy)/arrow.z+vec2(13.,10.);
    col=alphaOver(col,card(cursor,ptr,vec2(72.,88.))*shift);
    return col;
}
vec3 daylight(vec2 p){
    vec2 q=(p-centre)/lunar.w;
    float r=length(q);
    float edge=max(.001,px/lunar.w);
    float occult=length(q-lunar.xy)-lunar.z;
    float emit=ink(r-1.,edge)*ink(-occult,edge);
    float progressSun=progress(.055,1.67,length(lunar.xy));
    float halo=exp(-max(0.,r-1.)*.73);
    vec3 clear=mix(vec3(.079,.193,.396),vec3(.307,.496,.665),sat(p.y/1500.));
    clear*=.83+.18*progressSun;
    vec3 clouds=vec3(.34,.34,.326)*(.27+.6*progressSun)*halo;
    // Under the daytime sky the atmosphere is added over the hidden disc.
    // The Moon takes away direct light, leaving this layer undisturbed.
    float crescent=1.-progress(.17,1.882,abs(occult));
    vec3 sky=clear+clouds*(.87+.13*crescent);
    float granules=noise(q*86.)*.010+noise(q*203.)*.014;
    vec3 lamp=vec3(1.09,1.018,.852)*(.989+.056*sqrt(sat(1.-r*r)))+granules;
    sky=mix(sky,lamp,emit);
    sky+=vec3(.075,.070,.045)*exp(-abs(r-1.)*54.)*progress(-.14,.079,occult);
    return sky;
}
vec3 indoors(vec2 p,Eye eye){
    vec2 q=turn(p/gate-vec2(.55,.41),-.16);
    vec2 st=vec2(.883+q.x*.133,.21+q.y*.167);
    vec3 light=textureLod(sky,st,6.42).rgb;
    float rail=progress(.04,.087,abs(fract(q.x*4.38+.23)-.5));
    float drape=progress(.12,.28,q.x+.5*q.y);
    vec3 low=vec3(.0012,.0027,.006);
    vec3 high=pow(light,vec3(2.2))*vec3(.148,.187,.246);
    vec3 room=low+high*rail*(.061+.69*drape);
    room+=vec3(.46,.238,.084)*gaussian((q.y+.35-.15*q.x)*26.)*exp(-abs(q.x+.08)*2.1)*.52;
    room+=vec3(.091,.141,.196)*gaussian((q.y-.55)*7.4)*(.12+.26*drape);
    room*=returning==1?.33:1.;
    return room;
}
vec3 pane(vec2 p,Eye eye,vec3 under,float sd){
    vec2 q=p/gate;
    vec3 bounce=vec3(.076,.124,.144);
    vec2 field=turn(q+vec2(.62*eye.ray.x,.29*eye.ray.y),-.163+.32*rotation.z);
    float wide=gaussian((field.x-.31)*4.4);
    float reflection=wide*progress(.13,.21,abs(fract(field.x*3.1+.5)-.5));
    float glint=gaussian((field.x-.534)*186.)*exp(-abs(field.y)*1.6);
    float cloth=noise(p*.221);
    float ambient=(.019+.21*reflection+.155*glint)*(.56+.36*cloth);
    vec3 color=under;
    float aa=px*.67;
    if(sd>-2.){
        vec3 edge=vec3(.0023,.0032,.0053)+ambient*.24*bounce;
        color=mix(color,edge,progress(-aa,aa,sd));
        float outside=sdRound(p-centre,centre+vec2(24.),27.);
        float lip=progress(-5.-aa,-5.+aa,outside);
        float rim=gaussian((outside+2.55)/(.58+aa));
        float silver=progress(-.41,.03,field.y-.23)*.75+.23;
        vec3 paint=vec3(.027,.039,.058)*(.78+.18*cloth)*silver;
        vec3 strip=paint+bounce*(.83*rim+.29*glint+.92*reflection);
        float shine=gaussian((field.x-.64)*11.)+gaussian((field.x-.095)*18.);
        strip+=vec3(.631,.402,.228)*(.5+shine*1.72)*rim;
        color=mix(color,strip,lip);
        color=mix(color,indoors(p,eye),progress(-aa,aa,outside));
    }
    float glare=1.-progress(22.,26.,sd);
    color+=bounce*glare*ambient*(returning==1?.18:.64);
    color+=vec3(1.,.616,.314)*glare*glint*.019;
    return color;
}
void main(){
    vec2 screen=(uv-.5)*gate;
    float lens=1841.;
    Eye eye=camera(screen,mount.xy,mount.z,rotation.x,rotation.y,rotation.z,lens);
    vec2 p=hit(eye,0.).xy;
    px=max(length(dFdx(p)),length(dFdy(p)));
    float sd=sdRound(p-centre,centre,9.);
    vec3 pic=vec3(.0);
    if(sd<3.){
        vec3 rgb=daylight(p);
        if(returning==1){
            float disc=lunar.w*lunar.z;
            vec2 st=(p-centre)/disc*138.53/gate+vec2(.50003,.49303);
            vec3 rays=textureLod(last,st,.17).rgb;
            float dark=progress(.159,.056,length(lunar.xy));
            vec3 blue=vec3(.0072,.0175,.059)*(.8+.24*p.y/1080.);
            vec3 skyA=vec3(.994)*rays+blue*progress(33.,33.53,time);
            vec3 code=pow(clamp(skyA*1.14,vec3(0.),vec3(1.)),vec3(.476));
            vec3 ui=desktop(code,p);
            vec3 wet=exposure(ui);
            pic=mix(skyA,wet,progress(33.04,33.415,time));
            pic=mix(exposure(desktop(rgb,p)),pic,dark);
        }else pic=exposure(desktop(rgb,p));
        float vignette=1.-.117*sq(length(screen/1000.));
        pic*=vignette;
        float screenMesh=progress(1.63,3.8,1./px);
        vec3 uvw=TAU*(vec3(p.x)+vec3(.0,.333,.666));
        vec3 display=vec3(1.)-.053*cos(uvw)-.025*cos(p.y*TAU);
        pic*=mix(vec3(1.),display,screenMesh);
    }
    vec3 frame=pane(p,eye,pic,sd);
    if(returning==1){
        float close=progress(32.999,33.277,time);
        frame=mix(textureLod(last,uv,.0).rgb,frame,close);
    }
    pixel=vec4(frame,1.);
}
