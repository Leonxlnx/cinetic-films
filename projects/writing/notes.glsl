#include "pigment.glsl"
in vec2 uv;
out vec4 result;
uniform sampler2D doc;
uniform sampler2D menu;
uniform sampler2D badge;
uniform sampler2D arrow;
uniform sampler2D beam;
uniform vec4 cam;
uniform float at;
uniform vec2 cursor;
uniform vec3 pointer;
uniform vec3 hover;
uniform vec4 selection;
uniform int outputMode;
uniform int carryWord;
uniform float consume;
uniform vec2 size;
float radius;
float rounded(vec2 p,vec2 dimensions,float r){
    vec2 d=abs(p)-dimensions*.5+r;
    return min(max(d.x,d.y),.0)+length(max(vec2(0.),d))-r;
}
float box(vec2 p,vec2 dim,float r){
    return 1.-smoothstep(-radius*.61,radius*.61,rounded(p,dim,r));
}
float disk(vec2 p,float r){
    return 1.-smoothstep(-radius*.61,radius*.61,length(p)-r);
}
vec2 rotate(vec2 p,float a){return vec2(cos(a)*p.x-sin(a)*p.y,sin(a)*p.x+cos(a)*p.y);}
bool inside(vec2 p){return p.x>=0.&&p.x<=1.&&p.y>=0.&&p.y<=1.;}
vec3 desktop(vec2 p){
    // Cool peripheral light, with the canvas and its controls in front.
    float x=(p.x+155.)/838.;
    float y=(p.y+46.)/511.;
    float sweep=.83-.61*x+.091*cos(x*5.52)-y;
    float horizon=.32+.22*cos(x*4.33)-y;
    vec3 dawn=mix(vec3(.57,.72,.84),vec3(.81,.825,.859),ease(.05,.46,y));
    vec3 sea=mix(vec3(.10,.51,.79),vec3(.025,.75,.834),bell((x-.1)*6.));
    vec3 wash=mix(dawn,sea,ease(.16,-.02,horizon));
    wash=mix(wash,vec3(.87,.914,.934),.53*bell((y+.42*x-.60)/.096));
    vec3 deep=mix(vec3(.014,.493,.976),vec3(.012,.188,.754),ease(.03,-.39,sweep));
    wash=mix(wash,deep,1.-ease(-.001,.006,sweep));
    wash+=vec3(.211,.241,.166)*bell((sweep-.01)/.013);
    float veil=2.41-1.77*x-y;
    wash=mix(wash,vec3(.713,.842,.903),1.-ease(-.01,.018,veil));
    wash+=.066*bell((veil-.01)/.025);
    return wash;
}
vec3 document(vec2 p){
    vec2 c=vec2(259.,210.);
    vec2 delta=p-c;
    vec2 dim=c*2.;
    float edge=rounded(delta,dim,18.65);
    vec3 base=desktop(p);
    float penumbra=max(.0,rounded(delta-vec2(0.,13.),dim,21.));
    base*=1.-.226*exp(-.039*penumbra)-.19*exp(-.26*max(.0,edge));
    vec4 mark=texture(doc,p/dim);
    vec3 paper=mix(vec3(.987),vec3(1.),smoothstep(6.,62.,p.y));
    if(outputMode==0&&selection.x<6.9&&p.y>100.6){
        float row=floor((p.y-100.6)/40.8);
        float start=mix(34.,selection.y,1.-step(.4,abs(row-selection.x)));
        float end=row<5.5?484.:selection.z;
        float on=step(selection.x,row)*step(row,6.)*step(start,p.x)*step(p.x,end);
        paper=mix(paper,mix(vec3(1.,.908,.595),vec3(.863),selection.w),on);
    }
    paper=mix(paper,mark.rgb,mark.a);
    return mix(base,paper,1.-smoothstep(-radius*.56,radius*.56,edge));
}
vec3 emboss(vec2 p,vec3 col){
    if(hover.x>0.){
        vec2 q=(p-vec2(17.,121.))/(vec2(19.2,16.)*(.825+.175*hover.x)*(1.-.086*pointer.z))+.5;
        vec4 icon=texture(badge,q);
        if(inside(q))col=mix(col,icon.rgb,icon.a*hover.x);
    }
    if(hover.y<.001)return col;
    vec2 q=p-vec2(35.,-13.);
    q=(q-vec2(0.,134.))/(.911+.089*hover.y)+vec2(0.,134.);
    vec2 c=vec2(98.5,134.);
    // Tuck the crossbar of the selected t under the popover. Only the left
    // inset grows, so the control grid and the opposite margin stay fixed.
    vec2 rimSize=c*2.+vec2(1.30,.0);
    vec2 d=q-c+vec2(.65,.0);
    float m=rounded(d,rimSize,16.8);
    float pip=rounded(rotate(q-vec2(1.76,134.),.785398),vec2(16.6),2.56);
    float a=min(m,pip);
    float occlusion=rounded(d-vec2(0.,3.23),rimSize,16.8);
    vec3 film=col*(1.-.206*hover.y*exp(-.162*max(.0,occlusion)));
    vec4 ink=texture(menu,q/(c*2.));
    vec3 wall=mix(vec3(.961,.964,.973),vec3(.946,.945,.95),smoothstep(39.,147.,q.y));
    float lower=ease(164.,269.,q.y);
    wall+=vec3(.031,.028,.021)*lower;
    // The thin glass rim faces the top of the selected paragraph.
    wall=mix(wall,vec3(.79),bell((a+.18)/max(.34,radius))*.91);
    wall=mix(wall,vec3(1.),.49*bell((a+1.)/.62));
    vec2 focus=q-vec2(98.5,22.);
    float field=rounded(focus,vec2(172.,18.7),9.35);
    float moving=sin(q.x*.023+at*3.);
    vec3 glow=mix(vec3(.159,.773,1.),vec3(.44,.797,1.),.5+.5*moving);
    wall=mix(wall,glow,.32*bell((field-1.289)/(6.84+moving*.86)));
    wall=mix(wall,vec3(.758,.855,.929),.892*ease(1.,-2.,field));
    wall+=vec3(.112,.127,.144)*bell((field+.25)/1.8);
    float y=184.76;
    float button=box(q-vec2(98.5,y),vec2(173.,19.46),5.23);
    wall=mix(wall,vec3(.866,.874,.886)-.072*pointer.z,button*hover.z);
    vec3 print=mix(wall,ink.rgb,ink.a);
    vec2 badgePos=q-vec2(22.94,184.76);
    float rounding=box(badgePos,vec2(12.,12.92),1.5);
    float activate=ease(14.98,15.16,at);
    vec3 label=vec3(.907,.911,.924)-.04*hover.z;
    vec3 symbol=mix(vec3(.293,.292,.307),vec3(.02,.031,.064),activate);
    label=mix(label,vec3(.98,.985,.99),activate);
    for(int k=-1;k<=1;k++){
        vec2 local=badgePos-vec2(0.,2.61*float(k));
        float bar=box(local-vec2(1.07,0.),vec2(6.10,1.306),.368);
        // Each dot appears on its corresponding pitch.
        float dt=at-(15.283333+.09375*float(k));
        float press=bell(dt/.045);
        float dot=disk(local+vec2(3.47,0.),.55+.152*press);
        float hand=ease(-.053,.009,dt);
        vec3 mark=mix(symbol,pow(spectrum(.5+.39*float(k)),vec3(1./2.2)),hand*.77);
        label=mix(label,symbol,bar);
        label=mix(label,mark,dot);
    }
    print=mix(print,label,rounding);
    return mix(film,print,hover.y*(1.-smoothstep(-.6*radius,.6*radius,a)));
}
#include "handoff.glsl"
void main(){
    radius=1920./size.x/cam.z;
    vec2 p=rotate((uv-.5)*vec2(1920.,1080.),-cam.w)/cam.z+cam.xy;
    vec3 ink=document(p);
    if(outputMode==1){
        float arrive=ease(30.70,31.28,at);
        float depart=ease(33.18,33.842,at);
        ink=mix(pow(vec3(.982,.985,.99),vec3(1./2.2)),ink,arrive*(1.-depart));
    }
    if(outputMode==0&&at<5.93){
        vec2 d=abs(p-vec2(130.368496,161.8))-vec2(36.98,20.28);
        float spotlight=step(max(d.x,d.y),.0);
        float expand=ease(5.31666,5.715,at);
        float edge=length(max(vec2(.0),d));
        float reveal=ease(-15.,16.,expand*256.-17.-edge);
        vec3 paper=vec3(.992,.993,.995);
        vec3 dark=mix(ink,ink*.57,(1.-expand)*spotlight*(1.-ink.g));
        ink=mix(paper,mix(dark*paper,dark,expand),max(spotlight,reveal));
    }
    if(outputMode==0){
        ink=emboss(p,ink);
        vec2 q=p-cursor;
        vec2 a=q/(44.*(1.-pointer.z*.092))+vec2(12.5,9.76)/44.;
        vec2 b=q/44.+.5;
        vec4 ptr=texture(arrow,a);
        vec4 beamColor=texture(beam,b);
        if(inside(b))ink=mix(ink,beamColor.rgb,beamColor.a*pointer.y*(1.-pointer.x));
        if(inside(a))ink=mix(ink,ptr.rgb,ptr.a*pointer.y*pointer.x);
    }
    vec3 rgb=power(ink);
    if(carryWord!=0){
        // Keep the 512 px/em face during the pullback. The Notes texture
        // takes over once the original letters are small enough to sample.
        vec2 boxCenter=vec2(130.368496,161.8);
        vec2 label=(p-boxCenter)*(512./30.)/vec2(textureSize(read,0))+.5;
        float mask=texture(read,label).r;
        vec2 q=abs(p-boxCenter);
        float hold=1.-ease(5.589,5.867,at);
        float matte=hold*(1.-ease(36.60,37.36,q.x))*(1.-ease(19.2,20.18,q.y));
        float soften=ease(5.327,5.693,at);
        vec3 paper=mix(vec3(.982,.985,.99),vec3(1.),ease(5.31666,5.715,at));
        matte*=smoothstep(.0,.014,max(mask,1.-ink.g));
        float gloss=smoothstep(.02,.45,.5+label.x-.31*label.y);
        vec3 original=mix(power(vec3(.10,.106,.114)),power(vec3(.22,.216,.233)),.24*(1.-gloss));
        vec3 print=mix(original,power(vec3(.188,.188,.20)),soften);
        rgb=mix(rgb,mix(paper,print,mask),matte);
    }
    if(at>=15.533333 && outputMode==0)rgb=handoff(rgb);
    result=vec4(rgb*consume,consume);
}
