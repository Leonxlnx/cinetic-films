// An invitation. Three panes are registered to the Grok Bot desktop measurements.
// Focus walks from a single avatar to the event on the right, then the actual command field.
uniform sampler2D prev;
uniform sampler2D desktop;
uniform sampler2D icons;
uniform sampler2D typebeat;
uniform sampler2D faces;
const vec3 tin=vec3(.3294,.7255,.651);
const vec3 pink=vec3(.997,.387,.707);
const vec3 violet=vec3(.675,.51,.995);
vec4 at(vec2 xy,float lod){
    return textureLod(desktop,xy/vec2(288.,480.),lod);
}
vec4 art(vec2 p,vec2 uv,vec2 size2,float lod,float aa){
    return at(p+uv,lod)*cover(sdBox(p,size2),aa);
}
vec4 icon(vec2 p,float id,float lod){
    vec2 uv=vec2(id*32.+16.,16.)+clamp(p,vec2(-15.8),vec2(15.8));
    return textureLod(icons,uv/vec2(128.,32.),lod);
}
float signs(vec2 q){
    vec4 pair=textureLod(faces,(vec2(1.5,.5)+q*.753)*.25,0.);
    return unpackD(pair.ba)*.2;
}
vec3 glass(vec2 p,float f){
    float t=.015*(f-235.);
    vec2 u=rot(-.34+.09*sin(t))*p;
    float x=u.x-.38*cos(t);
    float y=u.y-.12*sin(t);
    float layer=min(1.,.51*gauss(p/.58)+.85*gauss((p+vec2(.65,.39))/vec2(.37,.19)));
    float bars=.48+.31*sin(u.y*10.+2.*t)+.19*sin(u.y*24.+t);
    vec3 col=mix(vec3(.047),vec3(.071,.064,.069),layer);
    col+=.43*vec3(.35,.91,.85)*gauss(vec2(1.3*x,5.*y))*layer*(.86+.25*bars);
    col+=.27*vec3(.43,.58,.84)*gauss(vec2(1.83*(x+.48),2.75*(y+.17)));
    col+=.12*gauss((p-vec2(.61,.2))/vec2(.35,.54))*violet;
    col+=.07*gauss((p+vec2(.27,.44))/vec2(.65,.25))*pink;
    return col;
}
#include <horizon>
vec3 side(vec3 col,vec2 local,float f,float aa,float level){
    float x=local.x;
    float y=local.y;
    float d=rr(local-vec2(143.,123.),vec2(127.,27.),10.);
    float open=curve(225.,253.,f,2.14);
    float peak=ss(220.,228.,f)*ss(258.,240.,f);
    float select=ss(-21.,24.,16.+265.*open-x)*ss(224.,238.,f);
    float sweep=mix(14.,305.,open);
    vec3 lamp=vec3(.18,.84,.83)*gauss(vec2((x-sweep)/36.,(y-122.)/21.))*peak;
    vec3 base=col*(1.-.075*select)+.075*select;
    float light=airy(d,1.1)*gauss(vec2((x-sweep)/73.,(y-123.)/75.))*peak;
    col=mix(col,base,cover(d,aa));
    col+=(lamp*(.36+.77*bell(y-150.,.83))+.44*light*tin*select)*ss(1.,13.,x);
    float head=ss(234.,259.,f);
    vec2 hPos=local+vec2(0.,19.*(1.-head));
    vec4 menu=art(hPos-vec2(140.,47.),vec2(140.,47.),vec2(139.,46.),level+1.6*(1.-head),aa);
    col=baseLayer(col,menu*head);
    for(int j=0;j<3;j++){
        float idx=float(j);
        float centre=123.+58.*idx;
        vec2 v=local-vec2(141.,centre);
        float phase=ss(230.,245.,f-idx*4.-v.x*.031);
        float wait=1.-phase;
        vec2 u=v-vec2((23.+idx*8.)*wait,idx*wait*3.);
        vec4 row=art(u,vec2(141.,centre),vec2(132.,25.),level+1.72*wait,aa);
        col=baseLayer(col,row*phase);
    }
    // Eye marks retain the original outer and inner path contours, with no facial deformation.
    vec2 disc=(local-vec2(42.,123.))/33.05;
    float circle=length(disc);
    float mask=cover((circle-.5)*33.05,aa);
    vec3 color=mix(tin,one,cover(33.05*signs(clamp(disc,vec2(-.57),vec2(.57))),aa));
    return mix(col,color,mask);
}
vec3 mail(vec3 col,vec2 local,float f,float aa,float level){
    float y=local.y;
    float x=local.x;
    float show=ss(258.,279.,f-pow(max(.0,(x-280.)/56.),.69));
    vec2 layer=local-vec2(12.,2.)*(1.-show);
    col=baseLayer(col,art(layer-vec2(346.,22.),vec2(65.,293.),vec2(59.,14.),level,aa)*show);
    col=baseLayer(col,art(layer-vec2(644.,22.),vec2(275.,293.),vec2(11.,14.),level,aa)*show);
    float rise=curve(253.,283.,f,2.01);
    vec2 pic=local-vec2(482.,144.)+vec2(-17.,-21.)*(1.-rise);
    float image=rr(pic,vec2(162.,93.),13.);
    col=mix(col,.14*col,.31*ss(20.,1.,image)*rise);
    if(image<2.){
        vec3 design=horizon(pic,f,level);
        vec4 title=art(pic+vec2(0.,22.),vec2(144.,335.),vec2(135.,21.),level,aa);
        vec4 info=art(pic+vec2(0.,-13.),vec2(144.,370.),vec2(115.,14.),level,aa);
        design=baseLayer(baseLayer(design,title),info);
        design+=.071*airy(image,.56);
        col=mix(col,design,cover(image,aa)*rise);
    }
    float e=ss(263.,286.,f);
    vec2 ask=local-vec2(372.,271.+16.*(1.-e));
    float bubble=rr(ask,vec2(72.,18.),16.);
    col=mix(col,mix(col,vec3(1.),.062),cover(bubble,aa)*e);
    col=baseLayer(col,art(ask,vec2(74.,402.),vec2(70.,14.),level,aa)*e);
    return col;
}
vec3 stream(vec2 p,float f){
    float x=(p.x+252.)/402.;
    float t=(f-312.)/105.;
    float s=ss(.045,.92,t);
    float gateout=ss(1.055,.938,t);
    vec3 outc=vec3(.0);
    float support=ss(-.06,.08,x)*ss(1.053,.852,x);
    for(int lane=0;lane<2;lane++){
        float side=float(2*lane-1);
        vec3 lip=mix(vec3(.18,.68,1.),vec3(.135,1.,.817),float(lane));
        vec3 col=mix(vec3(.384,.28,1.),vec3(.95,.238,.66),float(lane));
        col=mix(col,lip,.61+.39*ss(.24,.89,x));
        float off=t-.085*side;
        float osc=sin(5.*x-4.*t+1.6*side);
        float phase=9.*x-6.*off+1.7*side;
        float strip=45.+22.*osc+6.*sin(phase);
        float bite=10.*bell(x-.62,.14)*sin(t*3.1+1.29*side);
        float band=28.+6.*sin(t*3.7+.77*side)+strip*(.88-x)+bite;
        float path=side*band*ss(1.015,.863,x);
        float shift=curve(.127,1.105,off,1.35);
        float beat=ss(.13,.25,off)*ss(1.091,.962,off);
        float distanceFromFront=x-shift;
        float curveDist=p.y-path;
        float shaft=airy(distanceFromFront,.263);
        float glint=airy(distanceFromFront,.019);
        float envelope=ss(.82,.1,abs(distanceFromFront))*beat;
        float spec=nv(vec2(7.3*x-t*2.7,float(lane)+17.));
        outc+=col*gauss(vec2(distanceFromFront*3.,curveDist*.036))*.103*beat;
        outc+=col*(.092+.048*spec)*airy(curveDist,9.3)*envelope;
        float blur=.12+.34*abs(osc+.15);
        for(int k=0;k<4;k++){
            float index0=float(k);
            float ix=index0-1.42;
            float freq=cos(phase*.47+ix*1.25);
            float center=curveDist+ix*(4.42+3.*freq)+3.6*freq*osc;
            float core=airy(center,blur+.024*index0)*(.385*shaft+.64*glint);
            float energy=bell(shift-x+.042*ix,.032);
            outc+=col*(core+.024*airy(center,1.9)+.25*airy(center,.53)*energy)*
                 (.45+.64*spec)*envelope;
        }
        // Depth-separated grains take their hue from each of the two assigned Bots.
        vec2 uv=vec2(87.*x-64.*off+.17*curveDist+.65*osc,curveDist*.31+float(lane)*4.37);
        vec4 n=textureLod(salt,(floor(uv)+.5)/256.,0.);
        vec2 cell=fract(uv)-.15-.7*n.xy;
        float grain0=gauss(cell*vec2(9.,8.)*(1.16-.46*n.w))*ss(.46,.969,n.z);
        outc+=mix(col,vec3(.97,1.,1.),n.w*.56)*grain0*bell(curveDist,9.5)*envelope;
    }
    return outc*s*gateout*support*1.17;
}
vec3 field(vec3 back,vec2 q,float f,float aa,float level,float lod,float pop){
    float frameT=f-334.;
    float opacity=ss(257.,281.,f);
    float on=ss(338.,344.,f);
    float click=bell(f-419.,2.82);
    vec2 point=q+vec2(150.,.0);
    vec2 seal=q-vec2(150.,.0);
    float outline=rr(q,vec2(172.,22.),22.);
    float line=.5*ss(338.,352.,f);
    float clear=ss(302.,333.,f);
    float charging=ss(383.,419.,f);
    vec3 bloom1=tin*ss(300.,329.,f)*win(306.,340.,406.,425.,f);
    float center=-186.+352.*curve(310.,363.,f,1.65);
    float wave=bell(q.x-center,64.);
    float peak=bell(q.x-mix(188.,-179.,win(369.,423.,450.,451.,f)),54.);
    vec3 key=bloom1*.35*wave;
    vec3 glow=(.71*tin+.21*ice)*bell(length(seal)-14.,13.)*charging;
    float drop=rr(q-vec2(0.,3.2),vec2(172.,22.),22.);
    vec3 under=back*(1.-.49*airy(max(drop,0.),6.+8.*clear)*opacity);
    vec3 col=vec3(.147)+(1.-clear)*back*.1+.037*clear;
    col+=key*.065+glow*.13;
    col+=.032*airy(q.y+22.,9.);
    col+=.177*back+.071*bloom1*airy(q.y-22.,1.4)*wave;
    float arm=length(point)-14.;
    col=mix(col,.94*col+.06,cover(arm,aa));
    col=baseLayer(col,icon(point,0.,lod));
    vec2 cursor=texelFetch(typebeat,ivec2(int(clamp((f-330.)*4.,0.,319.)),0),0).rg;
    vec2 loc=q+vec2(121.,0.);
    float tx=loc.x;
    float z=loc.y;
    vec4 def=art(loc-vec2(81.,.0),vec2(81.,433.),vec2(78.,13.),level,aa);
    vec4 body=art(loc-vec2(103.,.0),vec2(103.,463.),vec2(101.,14.),level,aa);
    float reveal=ss(-.142,.135,cursor.x-tx)*on;
    col=baseLayer(col,def*ss(341.,335.,f));
    col=baseLayer(col,body*reveal);
    float caret=cover(sdBox(vec2(tx-cursor.y,z),vec2(.65,8.35)),aa);
    float blink=win(328.,334.,388.,390.,f)+win(398.,401.,408.,413.,f);
    col=mix(col,vec3(.42,.75,1.),blink*caret);
    float r=14.*(1.-.12*click)+.92*bell(f-424.,2.1);
    float send=length(seal)-r;
    float contact=ss(418.,424.,f);
    vec3 color=mix(vec3(.941),vec3(.66,.97,.94),.65*click);
    float b=bell(send,1.17);
    col+=glow*(.12*airy(send,2.)+.13*b)*charging;
    col=mix(col,color,cover(send,aa));
    float fade1=ss(344.,338.,f)*(1.-contact);
    float fade2=ss(338.,344.,f)*ss(427.,422.,f);
    col=baseLayer(col,icon(seal*14./r/(.64+.36*fade1),1.,lod)*fade1);
    col=baseLayer(col,icon((seal+vec2(.0,8.*contact))*14./r/(.68+.32*fade2),2.,lod)*fade2);
    float edge=bell(outline,.49+aa*.65);
    col+=.072*edge*(1.+clear*.37);
    col+=(key+.1*glow)*edge*1.5;
    col=mix(under,col,cover(outline,aa));
    col+=.164*key*airy(outline,9.)+glow*charging*(.023+.085*pop);
    return mix(back,col,opacity);
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*gate;
    vec2 film=p*1080.;
    float pane=curve(230.,257.,f,2.09);
    float room=curve(251.,291.,f,2.18);
    float tilt=win(230.,248.,260.,296.,f);
    float read=curve(307.,340.,f,2.42);
    float click=curve(400.,430.,f,2.1);
    vec2 aim=mix(vec2(42.,126.46),vec2(127.,140.),pane);
    aim=mix(aim,vec2(330.,178.),room);
    aim=mix(aim,vec2(472.,321.),read);
    float px=mix(306./33.05,6.21,pane);
    px=mix(px,1.966+.034*sin(f*.22),room);
    px=mix(px,4.68,read);
    px+=.132*win(333.,389.,403.,427.,f);
    float yaw=.294*tilt+.148*win(259.,282.,286.,323.,f)+.031*win(324.,355.,363.,420.,f);
    float pitch=-.158*tilt+.195*win(256.,294.,302.,347.,f);
    float roll=.089*tilt+.043*win(262.,293.,296.,356.,f);
    Sight cam=viewOn(film,aim,px,yaw,pitch,roll,1840.);
    vec2 u=atZ(cam,.0);
    float aa=.76*1080./(size.y*px);
    float t=f-220.;
    vec2 point=u-vec2(332.,178.);
    float dof=(1.-ss(260.,289.,f))*ss(224.,244.,f)*abs(u.y-123.)*.034;
    float keep=ss(311.,345.,f);
    dof+=keep*max(.0,abs(u.y-321.)-21.)*.122;
    float level=log2(max(.99,6.*1.26*aa+2.35*dof));
    float sharp=log2(max(.99,6.*1.26*aa));
    float lod=log2(max(.99,12.*1.26*aa));
    vec3 col=glass(p,f)*1.44;
    float border=rr(point,vec2(332.,178.),17.);
    float margin=rr(point-vec2(-3.,11.),vec2(332.,178.),18.);
    col*=1.-.42*airy(max(.0,margin),29.);
    col*=1.-.32*airy(max(.0,margin+10.),16.);
    vec3 left=vec3(.077,.081,.089)+.11*col;
    vec3 right=vec3(.142,.141,.144)+.05*col;
    float enter=ss(233.,267.,f);
    vec3 paper=mix(left,right,ss(280.-aa,280.+aa,u.x));
    paper+=.026*ss(280.9+aa,.0+280.,u.x)*ss(279.3,280.,u.x);
    paper=mix(vec3(.059,.063,.067),paper,enter);
    paper-=.036*ss(292.,326.,f);
    if(u.x<280.)paper=side(paper,u,f,aa,level);
    if(f>261.&&u.x>280.)paper=mail(paper,u,f,aa,level);
    paper+=ss(263.,286.,f)*.128*bell(border,.35+aa*.53);
    col=mix(col,paper,cover(border,aa+2.6*(1.-enter)));
    vec2 p2=atZ(cam,0.)-vec2(472.,321.);
    float pop=bell(f-423.,3.);
    vec3 before=col;
    col=mix(col,vec3(.063,.071,.082)+.041*ice*gauss(vec2(p.x*1.1,(p.y+.0)*3.3)),ss(319.,351.,f));
    if(f>320.&&f<425.)col+=stream(p2,f);
    if(f>264.)col=field(col,p2,f,aa,sharp,lod,pop);
    float coverField=mix(ss(225.,233.,f),ss(229.,230.,f),ss(282.,194.,length(film+vec2(.0,32.))));
    if(f<233.)col=mix(texture(prev,st).rgb,col,coverField);
    col+=.009*(grain(gl_FragCoord.xy+f*.132)-.5);
    fragColor=vec4(col,1.);
}
