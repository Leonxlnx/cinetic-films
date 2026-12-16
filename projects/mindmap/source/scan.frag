/* One pixel. The colored stroke of the o is sampled at (126,-24).
   A 1-unit pixel projects to 1px at the initial scale. The climb resolves
   stripes only after their projected widths clear the sample footprint. */
uniform float optics;
uniform float phrase;
const vec2 target=vec2(126.,-24.);
vec2 voice(vec2 p,float t,float k,float curl){
    float hand=1.-2.*k;
    float lead=2.+(39.-2.*k)*curl;
    float hit=pulse(1.25+k*.5,.248,t);
    if(phrase<.5)return p+vec2(.17,1.)*hand*(lead+14.*pulse(1.26+k*.5,.21,t));
    float power=soft(.049,.692,t)*soft(2.695,2.134,t);
    float u=p.x/855.;
    if(phrase<1.5){
        float angle=2.76*(t-.314)-2.57*u;
        float wave=sin(angle);
        float crest=sin(angle-1.42*k);
        float stepSize=power*(29.+hit*54.);
        p.x=p.x/(1.-.032*power*cos(angle))+.17*hand*lead+stepSize*hand*.181;
        p.y=p.y/(1.+.109*power*wave)+power*53.*wave+hand*lead+stepSize*(.815*crest+.33*hand);
        return p;
    }
    // Both vertical stems belong to the same letterform. The two
    // pitches pull one each, as they do again at the end of the film.
    float wave=power*sin(3.92*(t-.519)-2.02*u);
    p.x+=.17*hand*lead+hand*wave*5.;
    p.y=(p.y+wave*47.)/(1.+.18*wave);
    float stem=soft(69.,61.,abs(p.x+143.96-k*139.));
    p.y+=hand*(lead+power*(19.+hit*(11.+stem*133.)));
    // Keep the crossing of the two colors within each glyph. Open the
    // left diagonal only while its other-color neighbor approaches it.
    float offset=4.+76.*curl;
    float swell=power*(38.+11.*(pulse(1.25,.248,t)+pulse(1.75,.248,t)));
    vec2 shift=vec2(.17*offset+10.*power*sin(3.92*(t-.519)+1.194),offset+swell);
    vec2 n=vec2(.929,.368);
    float reach=abs(dot(shift,n))-(28.011-10.5);
    float blend=clamp((reach+3.)/6.,0.,1.);
    float extra=(blend*blend*3.+max(0.,reach-3.))/n.x;
    float cut=dot(p-vec2(-505.265,-58.205),n);
    p.x+=extra*soft(12.8,-1.75-extra*n.x,cut);
    // Let the w breathe as the second l leaves the baseline.
    float breathe=8.5*power*pulse(1.9,.384,t);
    float right=dot(p,vec2(.9572,-.28935))-362.399;
    p.x-=breathe*soft(-11.525,11.525+breathe*.9572,right);
    return p;
}
vec3 yellow(vec2 p,float t,float aa){
    float curl=1.-ease(-.17,.73,t);
    float stagger=p.x/1590.;
    float u=1.-ease(-.31+stagger*.32,.7+stagger*.32,t);
    float path=sin(5.*t+stagger*5.2)*pulse(.25,.68,t);
    p.y+=u*(99.-68.*path);
    p.y/=1.+.18*u;
    p.x/=1.+.202*u;
    float a=letter(voice(p,t,0.,curl));
    float b=letter(voice(p,t,1.,curl));
    float ar=soft(-aa,aa,a),ag=soft(-aa,aa,b);
    float y=min(ar,ag);
    float glare=pulse(.03,.38,t)+.3*pulse(1.25,.25,t);
    vec3 outc=ink*(1.-max(ar,ag))+(ar-y)*red+(ag-y)*green+y*gold;
    outc+=glare*.1*exp(-abs(min(a,b))*.035)*gold;
    return outc;
}
vec3 aperture(vec2 p,float t,float aa,float depth,float shade){
    vec2 grid=p-target;
    vec2 id=floor(grid+.5);
    vec2 pt=grid-id;
    float index=floor((pt.x+.5)*3.);
    vec2 q=pt-vec2((index-1.)/3.,0.);
    float strip=index<.5?-1.:index<1.5?0.:1.;
    vec3 dye=index<.5?red:index<1.5?green:blue;
    float fog=soft(1.22,.11,abs(depth));
    float high=soft(5.35,7.27,t);
    float alive=1.-step(1.5,index);
    float hero=1.-step(.4,max(abs(id.x),abs(id.y)));
    float radial=min(6.,length(id));
    float on=soft(5.25+index*.93,5.51+index*.93,t);
    float pop=pulse(5.54+index, .22,t)*(index<1.5?1.:0.);
    float fade=soft(6.32-.125*radial,5.48-.125*radial,t);
    float blank=1.-soft(6.32,6.99,t);
    float hit=hero*pop;
    float locked=soft(6.42,7.24,t);
    float mid=mix(mix(.47,.447,look),294./624.,locked);
    float corner=mix(mix(.024,.108,look),mix(19.,72.,look)/624.,locked);
    float aw=mix(mix(.139,.134,look),88./624.,locked);
    float halfWidth=aw+hero*pop*.016;
    float halfHeight=mid+hero*pop*.022;
    float d=rectDist(q,vec2(halfWidth,halfHeight),corner);
    float env=soft(-.7,.7,.54-pt.y*.65-depth*.35);
    float border=soft(aa,-aa,d);
    float inner=soft(aa,-aa,d+.014);
    float lip=border-inner;
    float cross=soft(aa,-aa,d-.009);
    float trough=1.-cross;
    float ribs=.91+.09*line(fract((q.y+q.x*.065)*24.)-.5,.37,.11);
    float mesh=mix(1.,ribs,soft(.018,.006,aa))*(1.-.038*shade);
    float depth2=pow(sat(abs(pt.x)*1.6),2.);
    float A=letter(target+id);
    float emission=alive*sat(.5+A)*(1.-.12*depth2)*(hero+fade*(1.-hero));
    float edgeLight=soft(.06,-.054,d);
    float glow=.345*exp(-abs(d)*13.);
    float em=emission*(.93+.055*hash(id)+.018*fog+.12*hit);
    vec3 plastic=mix(vec3(.051,.055,.063),dye,.084+.052*high);
    vec3 col=ink;
    col+=mix(blank,1.,hero)*(
           plastic*border*(1.+.32*high)+.062*lip*env+.014*trough*env+
           .085*cross*(1.-border)*soft(.028,.004,aa));
    vec3 lamp=mix(dye*.91+.026,dye*(1.096+.082*pop)+.046,.39+.605*env);
    lamp+=.056*lip+.064*exp(-abs(d)*30.);
    col=mix(col,lamp*mesh*em,emission*border);
    float isolate=sat(optics)*soft(4.793,6.497,t);
    float borderGlow=glow*em*(1.-inner*.84)*(1.-soft(.0017,.024,d)*locked);
    col+=borderGlow*dye*(1.-hero*isolate);
    // Separate the bloom field from each cell. The real light on a hero
    // stripe should not stop at an imaginary grid boundary.
    if(isolate>0.){
        for(int j=0;j<2;j++){
            float k=float(j);
            float contact=pulse(5.54+k,.22,t);
            vec2 v=grid-vec2((k-1.)/3.,0.);
            vec2 sizeG=vec2(aw+.016*contact,mid+.022*contact);
            float sd=rectDist(v,sizeG,corner);
            float air=exp(-abs(sd)*12.73);
            float mask=soft(-.012,.003,sd);
            vec3 tint=j==0?red:green;
            col+=isolate*tint*air*(.033+.083*mask+.041*contact);
        }
    }
    col+=.04*mix(blue,red,hash(id))*sat(depth)*blank;
    return col;
}
vec2 camera(vec2 q,float t,out float magnify,out float depth,out vec2 aim){
    float turn=ease(2.07,4.27,t);
    float push=ease(4.44,7.27,t);
    float roll=turn*(1.-push)*(.38+sin(2.7*t)*.115+look*(-1.05+sin(1.32*t)*.20));
    float tilt=turn*(1.-push)*(.78+.18*sin(1.52*t)+look*(.185-.128*sin(1.52*t)));
    magnify=exp(mix(-.045+max(0.,t)*.024,5.03+.18*sin(2.45*t)+look*.13,turn));
    magnify=mix(magnify,624.,push);
    float orbit=sin(t*3.)*.52;
    vec2 center=mix(vec2(0.),target,ease(1.41,3.38,t));
    center+=turn*pow(sat(1.-push),2.)*vec2((1.-turn)*20.+1.04*cos(t*2.7),.76*sin(t*1.78));
    float slack=.98+.02*sin(2.31*t+.3);
    aim=vec2(-508.*ease(5.32,7.51,t),0.);
    vec2 uv=rotate(q-aim,roll);
    float z=1.+uv.y*tilt/1900.+uv.x*tilt/3220.;
    vec2 p=uv/max(.22,z);
    p.y/=cos(tilt);
    p=center+p/magnify;
    depth=1.-z;
    return p;
}
void main(){
    vec2 q=paper();
    float t=time;
    float free=soft(7.21,7.68,t);
    float magnify,depth;
    vec2 aim;
    vec2 p=camera(q,t,magnify,depth,aim);
    vec2 tangent=dFdx(p);
    vec2 normal=dFdy(p);
    float footprint=max(length(tangent),length(normal));
    // Optical bandwidth at a 384-pixel mobile viewing width. The reciprocal
    // horizontal lattice period is also affected by roll and perspective.
    float density=max(length(vec2(tangent.x,normal.x))*3.,length(vec2(tangent.y,normal.y))*1.36);
    float stripePixels=384./(size.x*max(.0001,density));
    float focus=abs(depth)*sat((magnify-14.)/55.);
    float aa=max(.0006,.64*footprint+.13*focus);
    float reveal=optics>2.5?soft(27.,67.,magnify):soft(20.,57.,magnify);
    vec3 c=ink;
    if(reveal<1.)c=yellow(p,t,aa);
    if(reveal>.0){
        vec3 lens=aperture(p,t,aa,depth,q.y/540.);
        float otherZoom,otherDepth;
        vec2 otherAim;
        vec2 delta=camera(q,t+.0118,otherZoom,otherDepth,otherAim)-camera(q,t-.0118,otherZoom,otherDepth,otherAim);
        float speed=length(delta*vec2(2.84,.93));
        float blur=soft(.9,2.3,speed)*.48;
        float far=max(blur,soft(.046,.18,footprint));
        float focusWindow=soft(.88,3.83,stripePixels);
        float speedWindow=soft(.85,3.36,speed);
        float darken=soft(2.8,3.83,t);
        vec3 diffuse=mix(vec3(.868,.778,.104),vec3(.514,.478,.144),darken);
        float gap=max(1.-focusWindow,.666*speedWindow);
        far=mix(far,max(gap,far),sat(optics)*soft(4.236,3.504,t));
        // At this angle most of the high contrast repeats across x. The
        // centre can resolve stripes while the fast-moving rim stays soft.
        float omega=max(abs(delta.x),.41*abs(delta.y));
        float drift=.902*soft(.268,.936,omega);
        if(optics>1.5)far=max(far,drift*soft(4.037,3.742,t));
        vec3 unfocused=mix(ink,mix(vec3(.514,.463,.146),diffuse,sat(optics)),soft(-.7,.7,letter(p)));
        c=mix(c,mix(lens,unfocused,far),reveal);
    }
    if(free>.0)c=mix(c,panel(q-aim,t),free);
    c=question(c,q,t);
    expose(c);
}

