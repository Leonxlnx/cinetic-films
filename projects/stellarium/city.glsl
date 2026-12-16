// A street, office blocks and a high view of a Texas afternoon. World z is up.
uniform sampler2D clouds;
uniform sampler2D phrase;
uniform sampler2D stone;
uniform vec3 sunlight;
uniform float angle;
uniform float lens;
uniform float altitude;
uniform vec2 focus;
uniform float ellipse;
uniform float dim;
uniform float reading;
uniform float reveal;
uniform float doll;
uniform float gleam;
uniform vec2 samplingOffset;
uniform int variation;
struct Block{vec3 low;vec3 high;};
const int NT=9;
const Block blocks[NT]=Block[](
    Block(vec3(-97.,-72.,-2.),vec3(-35.,41.,151.)),
    Block(vec3(62.,-74.,-2.),vec3(119.,42.,143.)),
    Block(vec3(-29.,42.,-1.),vec3(50.,110.,137.)),
    Block(vec3(-29.,-133.,-1.),vec3(51.,-87.,109.)),
    Block(vec3(-94.,-151.,-1.),vec3(-38.,-84.,155.)),
    Block(vec3(62.,-152.,-1.),vec3(118.,-81.,118.)),
    Block(vec3(54.,46.,-1.),vec3(89.,116.,159.)),
    Block(vec3(-87.,46.,-1.),vec3(-36.,96.,98.)),
    Block(vec3(-26.,-129.,109.),vec3(35.,-91.,122.))
);
struct Contact{float depth;int b;vec3 point;vec3 normal;};
Contact nearest(vec3 origin,vec3 ray,int ignore){
    vec3 inv=1./ray;
    float depth=3500.;
    vec3 normal=vec3(0.);
    int index=-1;
    for(int j=0;j<NT;++j){
        if(j==ignore)continue;
        vec3 a=(blocks[j].low-origin)*inv;
        vec3 b=(blocks[j].high-origin)*inv;
        vec3 t0=min(a,b);vec3 t1=max(a,b);
        float at=max(max(t0.x,t0.y),t0.z);
        float end=min(min(t1.x,t1.y),t1.z);
        if(at>.005&&at<end&&at<depth){
            index=j;
            normal=-step(t0.yzx,t0)*step(t0.zxy,t0)*sign(ray);
            depth=at;
        }
    }
    return Contact(depth,index,origin+depth*ray,normal);
}
vec3 sky(vec3 d,float level){
    // Align the directional radiance map with the simulated altitude.
    vec3 right=normalize(vec3(-sunlight.y,sunlight.x,0.));
    vec3 below=cross(sunlight,right);
    float h=dot(d,sunlight);
    float a=dot(d,right);
    float b=dot(d,below);
    vec3 cam=vec3(.53377*h-.84562*b,a,.84562*h+.53377*b);
    vec2 st=vec2(atan(cam.y,cam.x)/TAU+.88142,.5-asin(clamp(cam.z,-.99999,.99999))/PI);
    vec3 hdr=pow(max(textureLod(clouds,st,level).rgb,vec3(0.)),vec3(2.439))*6.;
    hdr=mix(hdr,vec3(lum(hdr)),.09);
    hdr*=vec3(.61,.76,1.);
    float sun=length(d-sunlight);
    vec3 scattering=vec3(1.,.69,.36)*(.056/(.042+sun*sun));
    vec3 veil=vec3(.008,.04,.067);
    float cloud=pow(1.-exp(-lum(hdr)*1.21),1.25);
    vec3 diffuse=hdr*vec3(.27,.34,.45)+veil*(1.-cloud);
    vec3 blue=diffuse*vec3(.39,.65,.95)*.19;
    vec3 day=diffuse+scattering;
    return mix(day,blue,dim)+scattering*gleam*.11;
}
float lineAA(float d,float w,float pixelAA){
    return 1.-progress(w-pixelAA,w+pixelAA,abs(d));
}
vec3 reflected(Contact glass,vec3 ray,vec2 noiseValue){
    vec3 normal=glass.normal;
    normal.xy+=noiseValue*.0029;
    vec3 toward=reflect(ray,normalize(normal));
    Contact target=nearest(glass.point+glass.normal*.03,toward,glass.b);
    vec3 colour=sky(toward,2.1);
    float glint=length(toward-sunlight);
    if(target.b>=0){
        vec2 g=vec2(target.point.x+target.point.y,target.point.z);
        vec2 panel=fract(g/vec2(1.7,3.8));
        float w=progress(.09,.17,panel.y)*(1.-progress(.88,.965,panel.y));
        float light=max(0.,dot(target.normal,sunlight));
        float r=random12(floor(g/vec2(1.7,3.8)));
        vec3 front=vec3(.003,.005,.009)+vec3(.014,.012,.007)*light;
        colour=mix(front,colour*.36+.019,w*(.3+.44*r));
        glint=1.;
    }
    colour+=vec3(1.,.78,.53)*3.2*gaussian(glint/.031)*(1.-dim);
    return colour;
}
vec3 tower(Contact hit0,vec3 ray){
    vec3 p=hit0.point;
    vec3 N=hit0.normal;
    vec3 along=vec3(-N.y,N.x,0.);
    float facing=max(0.,-dot(ray,N));
    float light=max(0.,dot(sunlight,N));
    int b=hit0.b;
    vec3 start=blocks[b].low;
    vec3 stop=blocks[b].high;
    vec2 local=vec2(dot(p-start,abs(along)),stop.z-p.z);
    float lower=min(local.x,dot(stop-p,abs(along)));
    float aa=.6*hit0.depth*(1920./size.x)/(lens*max(.18,facing));
    float direct=light*(1.-dim);
    vec3 sun=vec3(1.,.62,.32)*1.16;
    float r=0.;
    vec3 color=vec3(.0);
    if(b==0||b==4||b==5||b==6){
        // Narrow curtain wall. The two leaves of each bay have slightly
        // different normals, and the blind height belongs to the whole bay.
        vec2 panel=vec2(1.55,3.62);
        vec2 id=floor(local/panel);
        vec2 q=fract(local/panel);
        float group=random12(floor(id/vec2(3.,1.))+float(b));
        float rand=random12(id+12.6);
        float floorR=random12(vec2(id.y,b));
        float beam=max(lineAA(min(q.x,1.-q.x)*panel.x,.056,aa),lineAA(min(q.y,1.-q.y)*panel.y,.089,aa));
        float spandrel=progress(.69-aa/panel.y,.69+aa/panel.y,q.y);
        float mullion=lineAA((q.y-.203)*panel.y,.031,aa);
        float course=lineAA((fract(local.y/18.1+.5)-.5)*18.1,.139,aa);
        float blind=1.-progress(.74*fract(group*9.6)-aa,.74*fract(group*9.6)+aa,q.y);
        vec2 distortion=vec2(rand-.5,group-.5)*2.8+(q-.5)*vec2(.42,.98);
        vec3 image=reflected(hit0,ray,distortion);
        vec3 tint=b==0?vec3(.47,.73,.77):vec3(.72,.79,.87);
        float fres=.15+.82*pow(1.-facing,3.);
        vec3 glass=image*tint*fres*(.65+.26*floorR+.24*group);
        vec3 electric=vec3(1.,.643,.28)*(.029+.23*dim);
        float on=step(.817,group)*step(.39,rand);
        glass+=electric*on*(.23+.72*(1.-blind))*progress(.09,.21,q.y);
        glass+=vec3(.009,.013,.012)*blind;
        vec3 steel=vec3(.004,.006,.009)+sun*(.048*direct)+.034*image;
        glass=mix(glass,glass*.49,spandrel);
        color=mix(glass,steel,max(beam,mullion));
        color=mix(color,steel*.64,course);
        color+=.048*max(0.,direct)*max(beam,course);
        color*=mix(.45,1.,progress(-.03,.12,lower));
    }else{
        // Art Deco masonry piers with paired recessed windows.
        vec2 spacing=vec2(3.43,3.94);
        vec2 cell=local/spacing;
        vec2 id=floor(cell);
        float seed=random12(id+float(b)+2.3);
        float row=random12(vec2(id.y,b));
        float phase=random12(vec2(id.x,b));
        vec2 q=fract(cell)-.5;
        float cap=1.-progress(1.5-aa,1.5+aa,local.y);
        float split=lineAA(q.x*spacing.x,.047,aa);
        float recessed=ink(rectangle(q*spacing,vec2(1.28,1.56)),aa);
        float sill=lineAA(min(abs(q.y-.29),abs(q.y-.33))*spacing.y,.086,aa);
        float frame=max(split,sill);
        float pilaster=lineAA((.5-abs(q.x))*spacing.x,.23,aa);
        float edge=lineAA((q.x+.39)*spacing.x,.092,aa);
        vec3 tile=textureLod(stone,.058*local,clamp(log2(aa*118.),0.,9.)).rgb;
        float grain=.31+.76*lum(tile);
        vec3 limestone=grain*(vec3(.033,.039,.043)*(1.-dim*.76)+sun*direct*(.58+.08*phase));
        if(b==2||b==7)limestone*=vec3(.36,.44,.49);
        float shade=progress(.14,.46,q.x);
        limestone*=1.-.44*shade+.12*pilaster;
        float inside=max(0.,1.-max(0.,light)*.44);
        vec3 glass=mix(vec3(.002,.004,.006),sky(reflect(ray,N),3.7)*.043,.48+.47*seed);
        glass+=vec3(1.,.61,.27)*step(.92,seed)*(.046+.36*dim)*(.31+row*.7);
        glass=mix(glass,vec3(.013,.014,.017)*(.4+direct),frame);
        color=mix(limestone,glass,recessed*(1.-cap)*progress(.47-aa,.47+aa,lower));
        color+=sun*(.3*direct*edge+.37*lineAA(local.y,.11,aa)*direct);
    }
    float distance=hit0.depth;
    float towards=pow(max(0.,dot(ray,sunlight)),7.);
    vec3 haze=mix(vec3(.043,.069,.087),vec3(.132,.093,.055),towards);
    color=mix(color,haze*(1.-.65*dim),.26*(1.-exp(-distance/130.)));
    return max(vec3(0.),color);
}
vec3 word(vec2 screen,vec3 scene,vec2 star,float depth){
    float appear=settle(2.5,3.16,time,3.33);
    vec2 q=turn(screen,-.054*(1.-appear)-.042*(time-3.4));
    float z=.963+.48*(1.-appear)+1.2*progress(3.73,4.27,time);
    q=(q-vec2(0.,-8.+(1.-appear)*76.))/z;
    float tilt=mix(.24,-.005,appear)+.16*progress(3.83,4.24,time);
    q/=max(.57,1.+q.x*.001*tilt);
    vec2 pos=q+centre;
    vec2 st=pos/gate;
    if(min(min(st.x,st.y),min(1.-st.x,1.-st.y))<=0.)return scene;
    vec2 glyph=texture(phrase,st,-.32).rg;
    float sd=(glyph.g*255.-128.)/(3.7*1.5);
    float edge=gaussian((sd-.57)/1.62);
    float w=(pos.x*.78+pos.y*.22-210.)/1450.;
    float k=3.1*age(2.49,3.29,time)-w-.97;
    float l=1.-progress(3.68,3.955,time);
    float vis=progress(-.15,.42,k)*l;
    float rim=gaussian(k/.22)*1.2;
    vec2 spark=screen-star;
    float radius=length(spark);
    vec3 shadow=vec3(.006,.011,.02)*mix(.36,1.5,st.y);
    vec3 luster=vec3(1.,.63,.32)*(rim+.17*edge);
    vec3 reflectance=vec3(.09,.13,.19)*(.35+progress(.64,.22,st.y));
    vec3 color=shadow+.025*reflectance+luster;
    if(look==2)color=vec3(1.23,1.18,1.17)+luster;
    if(look!=2&&depth<2000.){
        float glass=lum(scene);
        vec3 shadowInk=vec3(.86,.765,.607)*(.99+min(1.44,6.*glass))+.34*scene;
        shadowInk+=vec3(1.,.64,.35)*(.44*rim+.17*edge);
        color=shadowInk;
    }
    color+=vec3(1.,.58,.29)*exp(-radius/98.)*.54;
    float skyLayer=1.;
    return mix(scene,color,vis*glyph.r*skyLayer);
}
void main(){
    vec2 screen=(uv-.5+samplingOffset/size)*gate;
    vec3 cam=vec3(-6.+5.24*(time-3.),-5.8+3.36*(time-3.),3.8+doll*9.5);
    vec3 right=normalize(vec3(-sunlight.y,sunlight.x,0.));
    vec3 down=cross(sunlight,right);
    vec2 v=turn(screen-focus,angle)/lens;
    vec3 ray=normalize(sunlight+right*v.x+down*v.y);
    Contact first=nearest(cam,ray,-1);
    bool openSky=first.b<0;
    vec3 col=openSky?sky(ray,max(0.,log2(832./lens))):tower(first,ray);
    vec2 local=screen-focus;
    float d=length(local);
    float rad=.00464*lens;
    vec2 q=turn(local,-angle-2.787*reveal)/rad;
    float blur=.008+1660./size.x/rad;
    float partial=ink(length(q)-1.,blur)*(1.-ink(length(q-ellipse*vec2(.92,.39))-(variation==0||variation>=5?1.046:1.05677),blur));
    float wide=progress(2.497,2.961,time)*(1.-progress(3.816,4.18,time));
    float sunVisible=1.-dim*.66;
    if(openSky){
        col*=mix(.0024,1.,wide);
        col+=vec3(1.,.58,.214)*partial*(1.85+4.1*wide);
        col+=glassFlare(local,21.+9.*wide)*.84*sunVisible*wide;
        col+=vec3(.69,.43,.27)*exp(-d/168.)*wide*.52;
    }
    col=word(screen,col,focus,first.depth);
    col+=vec3(1.,.64,.35)*.051*wide*gaussian(d/188.);
    vec2 bend=turn(vec2(-.927,-.354)*rad,angle+2.787*reveal);
    col+=glassFlare(turn(local-bend,-.213*reveal),27.+.481*rad)*gleam*(1.-wide)*1.07;
    col+=vec3(1.,.43,.17)*(.051*gaussian(d/356.)+.021*gaussian(d/128.))*(1.-wide);
    col+=vec3(1.,.51,.19)*progress(4.018,4.234,time)*.65*gaussian(length(local-bend)/1350.);
    pixel=vec4(col,1.);
}

