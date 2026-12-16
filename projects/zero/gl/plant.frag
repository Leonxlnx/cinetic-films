in vec3 worldPos;
in vec3 worldNormal;
in vec3 veinDir;
in vec2 st;
in vec4 species;
uniform int organ;
uniform highp sampler2DShadow extinction;
#ifndef BROWSER
uniform highp sampler2D scriptAtlas;
uniform vec4 scriptOrigin;
#endif
out vec4 fragColor;

const vec2 disk[12]=vec2[12](
    vec2(.09,.18),vec2(-.37,.02),vec2(.26,-.37),vec2(.04,.53),
    vec2(-.47,-.39),vec2(.68,-.02),vec2(-.58,.41),vec2(.16,-.76),
    vec2(.46,.69),vec2(-.84,-.13),vec2(.78,-.51),vec2(-.31,.91)
);

float visible(vec3 p,float nebula){
    vec3 loc=toLight(p)*.5+.5;
    loc.z-=.00038+.00032*nebula;
    if(max(abs(loc.x-.5),abs(loc.y-.5))>.49)return 1.;
    #ifdef HIGH_QUALITY
    float soft=(exhibit.x>.5&&exhibit.x<2.5)?.28*SILK:SILK;
    float r=.00745+.0072*soft;
    float sum=texture(extinction,loc)*3.;
    for(int k=0;k<12;k++){
        vec2 d=disk[k];
        vec2 j=vec2(d.y,-d.x)*1.12;
        sum+=texture(extinction,loc+vec3(d*r,0.));
        sum+=texture(extinction,loc+vec3(j*r,0.));
        vec2 inner=(d*.328-j*.456)*r;
        sum+=soft*texture(extinction,loc+vec3(inner,0.));
    }
    return sum/(27.+12.*soft);
    #else
    float sum=texture(extinction,loc)*2.;
    for(int k=0;k<8;k++)sum+=texture(extinction,loc+vec3(disk[k]*(.0036+.0037*SILK),0.));
    return sum/10.;
    #endif
}
float seam(float x,float width){
    float dd=max(.001,fwidth(x));
    float q=abs(fract(x+.5)-.5);
    float modulated=1.-smoothstep(width*.18,width+dd*.75,q);
    return mix(modulated,width,smoothstep(.15,.55,dd));
}
float shot(float v){return pow(max(0.,v),.84);}

vec3 tissue(vec3 n,vec3 e,vec3 l,vec3 h,float occlusion){
    float t=st.y;
    float u=st.x*2.-1.,a=abs(u);
    float k=species.y*5.,g=species.z,rank=species.w;
    float d=length(worldPos.xz);
    float inside=1.-smoothstep(.085,.45,d+.24*worldPos.y);
    float coverage=smoothstep(.02,.536,t);
    float lobe=smoothstep(.632,1.,t);
    vec3 vein=normalize(veinDir);
    vec3 tangent=normalize(cross(vein,n));
    // Keep vascular stripes in the blade's own coordinates. Short
    // diagonals connect adjacent vessels rather than crossing the petal.
    float j=u*(1.+.129*sin(PI*t)+.035*cos(t*4.6+k));
    j+=.008*sin(6.6*t+u*5.+k)+.003*cos(12.*t+u*11.+k);
    float fiberWave=fog2(vec2(u*6.+species.x,t*3.+k))-.5;
    j+=.009*SILK*fiberWave;
    float smallRib=6.9*j+.064*sin(6.*t+u*19.+k)+k;
    float second=23.*j+sin(u*19.+k)*.198+.178*cos(10.*t+k);
    float beam=seam(smallRib,.058);
    float bars=seam(second,.067);
    float central=1.-smoothstep(.002,.021+fwidth(u),abs(j));
    float thread=72.*j+.23*sin(j*91.+k+12.*t);
    float fine=seam(thread,.086);
    float fork=seam(second+5.*t+.46*sin(j*29.+t*7.),.058)*(1.-beam);
    float panel=fog2(vec2(j*16.,t*2.7+species.x))-.5;
    float sub=fog2(vec2(j*67.,t*7.+k))-.5;
    float speck=fog2(vec2(j*234.,t*182.+k))-.5;
    float cords=beam+.36*bars+.239*fine+.227*fork+.87*central;
    float pigment=pow(sat(t*.89+.079*a+.019*(1.-rank)),3.26);
    pigment+=.238*panel*smoothstep(.24,.995,t)+.052*sub;
    pigment+=.207*cords*(.33+.67*t);
    pigment+=.118*pow(a,9.)+.36*lobe;
    pigment+=.167*(1.-g)-.053*cos(2.4*k)-.078*rank;
    float macro=exhibit.x>2.5?0.:smoothstep(.5,1.,exhibit.x);
    pigment+=macro*(.116+.129*cords+.147*pow(a,2.4));
    if(exhibit.x>1.5&&exhibit.x<2.5)pigment+=.186*pow(a,6.8)+.052*panel;
    float glaze=SILK*(1.-.74*macro);
    pigment+=glaze*(.112*fiberWave*t+.052*(h1(species.x*11.+5.9)-.5));
    float dye=sat(pigment);
    vec3 base=vec3(1.,.906,.833);
    vec3 tip=vec3(.793,.059,.239);
    vec3 blush=vec3(.992,.439,.652);
    base+=glaze*vec3(-.007,.019,.016);
    tip+=glaze*vec3(.026,.019,.026);
    blush+=glaze*vec3(.003,.031,.022);
    tip=mix(tip,vec3(.923,.887,.767),reveal.y);
    blush=mix(blush,vec3(.973,.941,.866),reveal.y);
    vec3 color=mix(mix(base,blush,smoothstep(.00,.647,dye)),tip,smoothstep(.511,1.08,dye));
    color=mix(mix(vec3(.956,.648,.239),vec3(.97,.768,.584),macro),color,smoothstep(.033,.375,t));
    if(species.x<4.){
        float p=smoothstep(.131,.972,t+.106*panel);
        color=mix(vec3(.119,.221,.039),vec3(.472,.479,.106),p);
        color=mix(color,blush,p*p*.618);
        color*=1.-.131*cords;
    }
    color*=1.+.142*panel+.087*sub+.064*speck+glaze*(.075*sub+.044*speck+.051*panel);
    float minute=1.-smoothstep(.2,.52,fwidth(thread));
    #ifdef HIGH_QUALITY
    // A shifting field of shallow epidermal cells. Use only frequencies
    // that survive the actual screen footprint.
    float saturn=152.*j+.614*sin(j*91.+k+4.*t)+.158*cos(j*127.+t*13.);
    float wax=1.-smoothstep(.16,.586,fwidth(saturn));
    float vessel=seam(saturn,.132);
    float pore=fog2(vec2(j*642.,t*454.+k))-.5;
    float waxPatch=fog2(vec2(j*156.,t*24.+k))-.5;
    color*=1.+wax*(.127*pore+.149*waxPatch+.043-.153*vessel);
    color*=1.+macro*(.102*panel+.19*sub+.109*speck-.089*cords);
    #endif
    float relief=.047*sin(smallRib*TAU)*(1.-smoothstep(.11,.47,fwidth(smallRib)));
    relief+=.025*sin(second*TAU)*(1.-smoothstep(.18,.48,fwidth(second)));
    relief+=minute*(.017*sin(thread*TAU)+.029*speck);
    relief+=.058*panel+.033*sub;
    #ifdef HIGH_QUALITY
    relief+=wax*(.047*sin(TAU*saturn)+.039*waxPatch+.045*pore);
    relief*=1.+.453*macro;
    #endif
    relief*=1.+glaze*.418;
    n=normalize(n+tangent*relief);
    float s=dot(n,l);
    float lt=sat(dot(n,e));
    float edge=pow(max(1.e-6,1.-lt),3.7);
    float diffuse=.105+.987*shot(.929*s+.071);
    float scatter=pow(sat(-s),.74)*(.44+.586*t);
    float gloss=sat(dot(n,h)+.009*sin(smallRib*TAU)*dot(tangent,h));
    float fiber=pow(max(.000001,1.-sq(clamp(dot(vein,h),-1.,1.))),6.);
    float shine=(.084+.053*edge)*pow(gloss,17.)+.132*fiber*pow(gloss,41.);
    float through=glaze*(1.-.61*inside)*(.031+.053*coverage);
    float luminous=mix(.154+through,1.,occlusion);
    if(macro>.5)luminous=mix(.63,1.,occlusion);
    vec3 sun=vec3(1.13,1.061,.984);
    vec3 ambience=mix(vec3(.129,.066,.094),vec3(.343,.337,.392),.5+.5*n.y);
    ambience+=vec3(.142,.102,.136)*sat(dot(n,normalize(vec3(.72,.49,.79))));
    float deep=mix(.56,1.,coverage)*(1.-.474*inside);
    ambience=mix(ambience,ambience*vec3(1.05,.926,1.103),glaze);
    vec3 indirect=color*ambience*deep;
    vec3 direct=sun*color*(diffuse*1.07+scatter*.86)*luminous;
    direct*=1.-glaze*.076;
    vec3 back=vec3(.173,.061,.071)*coverage*(1.-occlusion)*color;
    vec3 result=(indirect+direct+back)*(.644+.356*coverage);
    result+=sun*(shine*luminous+.099*edge*(.47+.53*t));
    // Wax on the upper surface gives a shallow directional sheen along
    // the vascular bundle. The effect disappears toward the warm core.
    float satiny=glaze*coverage*(.53+.47*luminous);
    float sheen=pow(max(1.e-6,1.-lt),1.83)*(.072+.146*fiber);
    result+=satiny*(sheen+.061*pow(gloss,12.))*vec3(1.,.809,.861);
    float rim=max(smoothstep(.982,.998,a),smoothstep(.992,1.,t));
    result+=mix(vec3(.092,.044,.059),vec3(.183,.156,.126),occlusion)*rim;
    result+=vec3(.077,.037,.009)*exp(-9.*max(0.,d-.13))*g*(1.-macro);
    result*=1.-macro*(.129+.183*panel);
    return result;
}

vec3 yellow(vec3 n,vec3 e,vec3 l,vec3 h,float lit){
    float t=organ==3?filamentTime(st.y):st.y;
    float anther=smoothstep(.532,.64,t);
    float q=fog2(st*vec2(67.,18.)+species.x);
    vec3 base=vec3(.914,.504,.039);
    if(organ==2) {
        base=mix(vec3(.454,.241,.006),vec3(.975,.569,.049),smoothstep(.02,.77,t));
        base*=.91+.154*q;
        base*=1.+SILK*(.117*(fog2(st*vec2(188.,82.))-.5)-.085);
        // Uneven pollen and a subtle olive cast around the rolled lip.
        float gold=fog2(worldPos.xz*186.+worldPos.y*87.);
        float lid=smoothstep(.454,.551,t);
        float rim=1.-smoothstep(.0,.13,abs(t-.536));
        float ridges=sin(-3.87*t+st.x*TAU*13.);
        float side=(1.-lid)*(.139*ridges+.081*sin(st.x*TAU*7.));
        vec3 hue=mix(vec3(.84,.923,.594),vec3(1.,1.126,.817),lid);
        base*=mix(vec3(1.),hue*(.93+.126*gold-side-.06*rim),CORE);
    }else if(organ==3){
        base=mix(vec3(.957,.383,.017),vec3(.985,.667,.127),anther);
        base=mix(base,vec3(1.,.932,.744),smoothstep(.869,.939,t));
        base*=.897+.183*species.y;
        base*=1.-.114*anther*sq(cos(st.x*TAU*1.5));
        float f=st.x*TAU+species.x;
        float pollen=.89+.067*species.y+.102*sq(sin(f))+.08*q;
        vec3 tips=mix(vec3(.951,.531,.023),vec3(1.,.839,.387),anther);
        tips=mix(tips,vec3(1.007,.976,.841),smoothstep(.858,.921,t));
        base=mix(base,tips*pollen,CORE);
    }else {
        base=mix(vec3(.78,.357,.01),vec3(.928,.673,.121),smoothstep(.24,.53,t));
        base=mix(base,vec3(.236,.114,.011),smoothstep(.68,.876,t));
        vec3 gold=mix(vec3(.473,.211,.009),vec3(.812,.562,.076),smoothstep(.32,.54,t));
        vec3 seed=vec3(.226,.146,.019)*(.61+species.y);
        vec3 cap=mix(gold,seed,smoothstep(.618,.784,t));
        base=mix(base,cap*(.914+.142*q),CORE);
    }
    float gloss=pow(sat(dot(n,h)),21.);
    vec3 ambient=base*(vec3(.489,.237,.151)+.089*n.y);
    vec3 result=base*(.27+.79*sat(dot(n,l)))*(.4+.9*lit)+ambient;
    float wax=1.-CORE*(organ==4?.68:organ==2?.234:.369);
    result+=vec3(.28,.233,.118)*gloss*(.268+.73*lit)*wax;
    return result;
}

vec3 refractDrop(vec3 n,vec3 e,vec3 l){
    vec3 r=reflect(-e,n);
    float f=pow(1.-sat(dot(n,e)),3.29);
    float window=smoothstep(.02,.52,r.y)*(.24+.54*smoothstep(.15,.7,-r.x));
    float white=pow(sat(dot(r,l)),96.);
    float dim=1.-smoothstep(-.86,-.25,r.y);
    vec3 pond=vec3(.038,.088,.061);
    float variation=.5+.5*sin(species.x*11.);
    vec3 tint=mix(vec3(.96,.427,.627),vec3(1.,.806,.756),variation);
    tint=mix(tint,pond,sat(.137+dim*.876-window*.36));
    vec3 sky=vec3(.78,.93,.87)*window;
    float hotspot=pow(sat(dot(r,normalize(vec3(.38,.17,.91)))),48.);
    vec3 core=mix(tint,sky,.214+.681*f);
    vec3 star=vec3(1.,.99,.984)*(white*3.4+hotspot*.57);
    return core+star+pow(sat(dot(-r,l)),11.)*vec3(.779,.583,.599)+.18*f;
}

#ifndef BROWSER
vec3 lettering(vec3 substrate){
    float t=st.y;
    float a=st.x*2.-1.;
    float channel=t+.034*sin(18.*a+3.*t)+.026*sin(54.*a+.9)+.004*cos(92.*a);
    float tinted=1.-smoothstep(ink.y-.138,ink.y+.073,channel);
    float reach=1.-smoothstep(ink.y-.056,ink.y+.092,channel-.063);
    float crisp=.119*seam(a*18.+.127*sin(6.*t+a*27.),.093);
    float wet=exp(-186.*sq(channel-ink.y-.072));
    vec3 clear=mix(vec3(1.46,1.408,1.399),substrate,.415);
    vec3 page=mix(clear,substrate,.226+.774*tinted);
    vec2 printUV=vec2(.5+(t-.5)*.923,.5-.5*a);
    vec2 screen=vec2(gl_FragCoord.x,size.y-gl_FragCoord.y)*(1080./size.y);
    vec2 flatUV=(screen-scriptOrigin.xy)/scriptOrigin.zw;
    // The impression is initially projected from the exact code editor
    // coordinates. Its phase settles onto the blade's material coordinates.
    vec2 uv=mix(printUV,flatUV,ink.w);
    vec4 printInk=texture(scriptAtlas,uv);
    printInk*=1.-ink.w*smoothstep(.15,.219,abs(uv.y-.5));
    vec3 pigment=printInk.rgb/max(.001,printInk.a);
    pigment=pow(max(pigment,vec3(0.)),vec3(2.2));
    float text=ink.x*(1.-reach)*printInk.a;
    vec3 hue=mix(page,pigment,text);
    hue*=1.-wet*(.061+crisp);
    hue+=vec3(.113,.041,.067)*wet;
    return hue;
}

vec3 engraving(vec3 lit){
    float shade=dot(lit,vec3(.29,.64,.07));
    float wear=1.-smoothstep(.007,1.21,shade);
    float across=st.x*2.-1.;
    float lengthwise=st.y;
    float acid=st.x*76.+.51*sin(13.*lengthwise+species.x)+.27*sin(32.*st.x+lengthwise*2.);
    float ribs=seam(acid,.019+.358*wear);
    float hatched=seam(st.y*56.+across*17.+.9*sin(17.*st.x),.034+.184*wear);
    float border=smoothstep(.979,.999,abs(across));
    float midrib=1.-smoothstep(.004,.012,abs(across));
    float dry=seam(st.x*14.+.17*sin(5.*lengthwise+7.*across),.068);
    float press=max(ribs,max(hatched*smoothstep(.29,.9,wear),.51*dry));
    float inked=sat(.071+wear*.31+max(press,mix(.8*border,midrib,.38)));
    vec3 dark=organ==0&&species.x>3.?vec3(.263,.028,.097):vec3(.022,.061,.041);
    vec3 ground=vec3(1.328,1.19,1.094);
    if(organ!=0)inked=sat(.236+.68*wear+.31*hatched);
    return mix(ground,dark,inked);
}
#endif

void main(){
    vec3 eye=normalize(eyeAt()-worldPos);
    vec3 n=normalize(worldNormal);
    if(dot(n,eye)<0.)n=-n;
    vec3 l=sunAt();
    vec3 h=normalize(eye+l);
    float facing=dot(n,l);
    float occ=visible(worldPos+n*sign(facing)*.0023,1.-abs(facing));
    vec3 c;
    if(organ==0)c=tissue(n,eye,l,h,occ);
    else if(organ==1){
        float grain=fog2(st*vec2(86.,35.));
        c=vec3(.148,.206,.042)*(.253+.3*occ+.742*sat(facing)*occ);
        c+=vec3(.008,.015,.007)*grain;
        c*=.93+.064*sin(31.*TAU*st.x);
        c+=vec3(.123,.14,.08)*pow(sat(dot(h,n)),7.);
        c*=mix(.43,1.,smoothstep(.126,.316,-worldPos.y));
        c=mix(c,vec3(.008,.025,.014),smoothstep(.403,1.14,-worldPos.y));
    }else if(organ<=4)c=yellow(n,eye,l,h,occ);
    else c=refractDrop(n,eye,l);
    float opacity=organ==1?smoothstep(-1.673,-.49,worldPos.y):1.;
    if(reveal.x<1.){
        // Construction visualized on the real surface. Front defined by
        // vessel length, so veins and surface meet at the same moving edge.
        float d=reveal.x*1.39-.2;
        float w=organ==0?st.y*.82+.13*species.w-.018*cos(18.*st.x+species.x):.38;
        float draw=1.-smoothstep(d-.05,d+.06,w);
        float stroke=organ==0?max(seam(st.x*16.,.022),seam(st.y*13.,.018)):.2;
        float lead=1.-smoothstep(d+.095,d+.39,w);
        if(lead<.002)discard;
        c=mix(mix(vec3(.934,.936,.948),vec3(.074,.141,.078),stroke),c,draw);
    }
    #ifndef BROWSER
    if(exhibit.x>2.5&&(organ!=0&&organ!=5||organ==0&&species.x<4.)){
        bool back=organ==1||organ==0;
        float fraction=organ==3?.031*(species.y-.5):0.;
        float start=back?.119:.197+fraction;
        float end=back?.172:.267+fraction;
        opacity*=1.-smoothstep(start,end,exhibit.y);
        if(opacity<.003)discard;
    }
    if(ink.x>.001&&exhibit.x>.5&&exhibit.x<1.5&&organ==0)c=lettering(c);
    if(ink.z>.001){
        float paper=ink.z;
        if(develop.z>.5){
            // Pigment reaches the outer tips after the stalk takes water.
            // Every blade has its own capillary channels in local space.
            float needle=.038*sin(st.x*40.+5.*st.y+species.x)
                       +.017*cos(82.*st.x-3.*st.y)
                       +.036*(fog2(st*vec2(23.,8.))-.5);
            float f=organ==0?.185+.545*st.y+.078*species.w+needle:
                    organ==1?.17-.073*sat(-worldPos.y):.263+.32*st.y;
            float relative=develop.x-f;
            paper*=1.-smoothstep(-.079,.089,relative);
            c*=1.-.111*exp(-1226.*sq(relative));
        }
        c=mix(c,engraving(c),paper);
        if(exhibit.x<.5&&ink.w>.00001){
            float frontier=organ==0?.096+.841*st.y+.039*species.w:
                            organ==1?.107*st.y:.273+.405*st.y;
            frontier+=.018*cos(27.*st.x+species.x)+.015*sin(51.*st.x-5.*st.y);
            frontier+=.048*(fog2(st*vec2(16.,7.))-.5);
            if(develop.w>.0001){
                // Underpressure leaves the deepest grooves first. Keep
                // the rest of the plate legible as a delicate key drawing.
                float groove=1.-smoothstep(.162,.936,dot(c,vec3(.31,.62,.07)));
                if(organ==0)frontier=.264+abs(st.y-.46)*.84+frontier*.124;
                else if(organ==1)frontier=.52+.19*sat(-worldPos.y);
                frontier+=.037*sin(34.*st.x+7.*st.y);
                float body=smoothstep(frontier-.29,frontier+.202,ink.w);
                opacity*=smoothstep(.008,.296,ink.w)*mix(.095+.375*groove,1.,body);
                if(organ==1)opacity*=1.-smoothstep(.466,.943,develop.w);
            }else opacity*=1.-smoothstep(ink.w-.018,ink.w+.03,frontier);
            if(opacity<.0005)opacity=0.;
        }
    }
    #endif
    fragColor=vec4(max(c,vec3(0.))*opacity,opacity);
}
