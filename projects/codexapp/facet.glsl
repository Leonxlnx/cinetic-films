uniform vec4 needle;
in vec3 where;
in vec3 normal;
in vec3 across;
in vec4 coord;
in float tone;
in float open;
in float reach;
out vec4 outPixel;
float occlusion(vec3 p,vec3 n){
    vec3 s=ortho(p+n*.013);
    vec2 q=s.xy;
    float z=.5+p.z*.4;
    float sun=0.;
    const vec2 w=vec2(.0024,.0008);
    for(int i=0;i<5;i++){
        vec2 col=textureLod(castMap,q+rot(w,float(i)*2.399963),.45).rg;
        sun+=1.-smoothstep(.007,.039,col.x-z)*col.y;
    }
    vec2 deep=textureLod(castMap,q,3.8).rg;
    float valley=smoothstep(.017,.119,deep.x/max(.03,deep.y)-z)*deep.y;
    return .29+.71*sun*.2-.29*valley;
}
vec3 booth(vec3 r,float u,float v,float a){
    vec2 glass=rot(vec2(r.x+.46*r.z,r.y-.186*r.z),opts.x+.2);
    float wall=bell((glass.y+.21*glass.x-.19)/.338);
    float slip=bell((glass.x+.24*glass.y-.18)/.066);
    float slit=bell((glass.y-.26*glass.x+.57)/.049);
    float line=bell((glass.y-.031*glass.x+.047)/.115);
    float glint=bell((glass.x+glass.y*.47+.594)/.041);
    float streak=bell((glass.x+.16*glass.y+.163)/.258);
    vec3 c=vec3(.018,.035,.16)*(.5+wall*.75)+vec3(.19,.41,1.08)*wall;
    c+=vec3(.17,.18,.49)*bell((r.z-.89)/.23);
    c+=vec3(.035,.18,.39)*slip;
    c+=vec3(.42,.79,.87)*line*.52;
    c+=vec3(.284,.386,1.12)*streak*.67;
    c+=vec3(.42,.82,1.)*glint*.56;
    c+=vec3(.72,.93,1.)*slit*.59;
    return c;
}
void main(){
    vec2 xy=plane(gl_FragCoord.xy);
    if(clipDistance(xy)>0.)discard;
    float u=coord.x,v=coord.y,j=coord.z,inner=coord.w;
    vec3 eye=normalize(vec3(-where.xy*opts.y,1.-where.z*opts.y));
    vec3 n=normalize(normal+vec3(0.,0.,.00005));
    n*=dot(n,eye)>0.?1.:-1.;
    vec3 l=normalize(vec3(-sun(),1.));
    vec3 r=reflect(-eye,n);
    float ndv=sat(dot(n,eye));
    float light=sat(dot(n,l));
    float edge=pow(1.-ndv,2.1);
    float vis=occlusion(where,n);
    float turnOn=smoothstep(.02,.59,open);
    float wave=sin(v*3.4+u*5.2+.22*j);
    float shade=.42+.47*light+.11*wave;
    vec3 dye=mix(vec3(.008,.013,.172),vec3(.011,.142,.956),smoothstep(.064,.72,u+.15*v));
    dye=mix(dye,vec3(.087,.027,.864),smoothstep(.38,1.45,u-.5*v)*.62);
    float seam=smoothstep(.018,.005,abs(v+.034));
    float hem=smoothstep(.874,.999,abs(v));
    float ridge=bell((v+.04)/.142);
    float diff=mix(.07,.82,sat(light))*vis;
    float sky=bell((r.y-.217)/.58)*bell((r.x+.014)/.95);
    vec3 gloss=booth(r,u,v,tone);
    float surround=.43+.57*smoothstep(.04,.79,reach);
    float etch=bell((fract(v*27.+.34)-.5)/.041)*(1.-smoothstep(.005,.022,fwidth(v)));
    float ridgeLight=sat(sin(j*.7+time*.31)*.17+.81);
    vec3 color;
    float slide=bell((u-opts.z+.19*tone-.21*v)/.133);
    if(finish==0){
        color=dye*(.094+1.23*diff)*(.41+.84*shade);
        color+=gloss*(.29+edge*.8+sky*.16)*(.26+.74*vis);
        color+=vec3(.28,.68,1.)*(.04+ridge*.127+hem*.373)*shade*vis;
        color+=vec3(.49,.81,1.)*pow(edge,1.6)*.6;
    }else if(finish==1){
        color=dye*(.128+1.69*diff)*(.264+.94*shade)*(1.-.26*inner);
        color+=gloss*(.14+.52*edge+.059*wave)*vis;
        color=mix(color,gloss*(.47+.66*edge),smoothstep(.13,.92,v)*(.67+.11*wave));
        color+=vec3(.42,.56,1.)*ridge*.224*light*vis;
        color+=vec3(.52,.87,1.)*hem*.34*shade*vis;
    }else{
        color=dye*(.095+.84*diff)*(.54+shade);
        color+=gloss*(.225+edge)*(.206+.794*vis);
        color+=vec3(.33,.86,1.)*(.07+.45*hem)*(.494+.506*light)*vis;
        color+=vec3(.78,.93,1.)*ridge*pow(light,4.)*.18*ridgeLight;
    }
    if(finish>=3){
        vec2 plane=rot(r.xy,opts.x+.16);
        float silk=dot(n,normalize(vec3(-.25,-.11,.963)));
        float narrow=smoothstep(-.167,.14,plane.y+.35*plane.x);
        float depth=smoothstep(.01,.83,u+.22*v*wave);
        float under=smoothstep(.105,1.14,reach);
        float frost=bell((plane.y+.503*plane.x-.119)/.32);
        float crystal=bell((plane.y-.386*plane.x+.411)/.263);
        float streak=bell((plane.y+.236*plane.x-.354)/.092);
        float solar=bell((plane.x+.11*plane.y-.036)/.057);
        float sideLine=bell((plane.y-.11*plane.x+.766)/.126);
        float lightLine=bell((plane.y+.397*plane.x-.266)/.018)*smoothstep(.0,.44,plane.x);
        vec3 ultra=vec3(.006,.011,.197);
        vec3 cyan=vec3(.055,.541,1.253);
        vec3 skyBlue=vec3(.012,.221,1.13);
        vec3 winter=vec3(.612,.906,1.34);
        vec3 wet=mix(ultra,skyBlue,.31+.56*depth);
        float halfLight=pow(sat(.69+.31*silk),3.);
        vec3 substrate=mix(ultra*.18,wet,vis*(.164+.836*depth));
        substrate*=.08+.88*diff;
        vec3 through=mix(vec3(.032,.016,.564),cyan,sat(.116+plane.x*.63+.32*u));
        float press=smoothstep(.43,1.17,abs(v)+.23*cos(2.4*u));
        color=substrate*.74;
        color+=through*(frost*.25+crystal*.42)*(.096+.86*vis)*halfLight;
        color+=wet*edge*.89;
        color+=winter*(.44*streak+.69*solar*streak+.156*solar+.182*frost*crystal)*(.17+.88*vis);
        color+=mix(ultra,cyan,vis)*(.454*sideLine+.04);
        color+=vec3(.359,.522,.984)*(lightLine*.62+.074*ridge)*vis;
        float hem2=smoothstep(.88,.996,abs(v));
        float whiteHot=bell((v-.904)/.054)*smoothstep(.16,.54,u);
        color+=winter*(.342*hem2+.103*whiteHot)*(.2+.8*vis);
        if(finish==4){
            vec3 wine=mix(vec3(.011,.013,.162),vec3(.306,.081,1.18),depth);
            color=mix(color,color*vec3(.46,.228,.86)+wine*.356,smoothstep(.13,.63,-v)*.58);
            color+=(cyan*.19+winter*.39)*bell((silk-.863)/.093)*vis;
            color+=winter*(.29*crystal+.22*edge+.37*streak)*(.26+.75*vis)*under;
        }
        if(finish==5){
            vec3 transmission=mix(vec3(.001,.036,.483),vec3(.036,.265,.951),sat(.23+plane.x*.58+.45*depth));
            float energy=pow(max(.0,1.16-ndv),3.);
            color=transmission*.104+color*vec3(.67,.54,.88);
            color+=winter*(.22*crystal*frost+1.26*energy+.65*whiteHot)*vis;
            color+=vec3(.47,.67,1.)*pow(press,3.)*vis*(.25+.42*frost);
        }
        // Thin etched striations terminate precisely at each facet.
        float pitch=44.;
        float uv=v*pitch+2.*u+.45*wave+.66*abs(v);
        float width=fwidth(uv);
        float cut=abs(fract(uv)-.5);
        float profile=exp(-sq(cut/(.055+.37*width)))*(1.-smoothstep(.22,.96,width));
        float rail=bell((v+.92)/.093)+.48*pow(abs(v),1.25);
        float grain=hash(gl_FragCoord.xy)-.5;
        color+=profile*(vec3(.047,.128,.203)+winter*.27*rail)*(.04+.96*vis)*float(finish!=3);
        color+=.005*grain*sqrt(color);
        color*=mix(.735,1.24,under);
        if(finish==3)color+=winter*.21*pow(silk,8.)*depth;
    }
    if(model==8){
        // Interior reflections carry a pale blue copy of the illuminated studio.
        float fold=smoothstep(.15,.83,edge+.28*abs(v));
        float outside=smoothstep(.08,.72,reach);
        float sky=bell((r.x-.078+.42*r.y)/.622);
        vec3 mirror=mix(vec3(.021,.076,.246),vec3(.078,.39,.61),sky);
        vec3 winter=vec3(.15,.36,.95)*(.42+.62*sky);
        vec3 glass=mirror*.33+winter*.25;
        float dim=1.-smoothstep(.025,.25,color.y);
        color+=glass*dim*(.53+.42*fold)*(.57+.43*vis);
        // A broad glancing key moves with the cursor, brightest on a facing rib.
        vec2 delta=where.xy-feel.zw;
        float contact=bell(length(delta)/.48)*sat(feel.x*2.);
        float lip=bell((r.x-.31*r.y-.39*feel.z+.15*feel.w)/.218);
        float highlight=bell((r.y-.11+.18*r.x+.53*feel.w)/.175);
        color+=vec3(.123,.476,.79)*contact*(.23+.72*lip+.12*edge);
        color+=vec3(.362,.743,1.)*lip*highlight*(.078+.26*contact)*vis;
        color+=vec3(.043,.16,.275)*(.13+.84*fold)*hem*(.22+.78*vis);
    }
    color*=mix(surround,1.,model==8?.422:.174);
    color+=vec3(.61,.87,1.)*slide*(.22+.73*edge+.16*hem)*(.34+.68*vis);
    color+=vec3(.26,.64,1.)*etch*.144*smoothstep(.14,.46,u);
    vec3 brand=rgb(vec3(.074,.329,.959));
    vec3 idle=mix(brand*.49,brand*1.12,sat(.73*u+.24*v+.21));
    idle+=gloss*.012+vec3(.015,.024,.044)*hem;
    color=mix(idle*mix(1.,.68,inner),color,.075+.925*turnOn);
    if(model>=4){
        vec3 artwork=mix(vec3(.006,.042,.906),vec3(.031,.153,1.04),sat(.19+.68*u+.13*v));
        color=mix(artwork,color,smoothstep(.036,.391,open));
    }
    if(model==8 && touchAt.w>.0 && abs(j-1.)<.1){
        vec2 uvTouch=mix(vec2(.552,-.009),vec2(.336,-.181),act.x);
        vec2 offset=vec2(u,v)-uvTouch;
        float contact=bell(offset.x/.346)*bell(offset.y/.89);
        float pressureGain=sat(abs(touchAt.z));
        float glancing=bell((v-.634+.28*u)/.375)*bell((u-.56)/.47);
        float trace=bell((v+.895-.192*u)/.093)*bell((u-.56)/.31);
        color*=1.-pressureGain*(.27+.38*contact);
        color+=vec3(.143,.462,1.)*pressureGain*(glancing*.83+trace*.92);
    }
    #include "needle.glsl"
    color=exposure(color);
    outPixel=vec4(max(vec3(.0),color),1.);
}
