// The citation highlight becomes a wet film under tension. The strip spans
// a pair of receding contact lines. Its sag and normals come from the same
// displaced patch and its black letters are minima of optical thickness.
//
// radius is the half-width of exposed film. control.x is half-height,
// .y is the residual deformation at the fluid boundary, .z the strength
// of the printed dark region and .w the opening central black cap.
// extra.xy is the center of the released word, .z its scale, .w its tint.
uniform sampler2D etched,thinnest;
struct Surface {vec3 p;vec3 n;float graze;vec2 coord;};
vec2 bladeCurve(float x){
    // Fluid ends are pinned outside the frame. Two long waves and a short
    // transverse wave travel at different speeds along the contact line.
    float qt=.77*time;
    float slow=sin(2.81*x+.36-.83*qt);
    float slow2=sin(5.61*x+2.31+.78*qt);
    float r=sin(8.82*x+qt*.87-.2)*.31+.54*sin(16.37*x-1.11*qt+1.);
    float w=.17*slow+.059*slow2+.017*r+.017*cos(27.*x-1.1-.7*time);
    float p=.027*sin(13.13*x-1.98+1.23*qt)+.016*sin(19.2*x-.17-.52*qt);
    return vec2(w-.117-.017*slow2,.041*slow2-.058*slow+.063+p);
}
vec2 boundaries(vec2 xy){
    vec2 p=xy-center;
    float x=p.x/810.;
    float h=max(.01,control.x);
    vec2 curl=bladeCurve(x);
    float tether=h*(.042+.163*x*x);
    float lift=h*.07*sin(3.21*x+.6*time);
    float top=-h+control.y*(curl.x*h-tether+lift);
    float bottom=h+control.y*(curl.y*h+tether+lift);
    return vec2(center.y+top,center.y+bottom);
}
float surfaceDepth(vec2 p){
    // Shallow catenary under an edge slant. Units are in 758 pixels.
    float a=.86*time;
    float sag=.5-.5*cos(1.71*p.x+1.92);
    float wave=.021*sin(4.21*p.x+1.03*p.y+a)*cos(3.*p.y-.99*a);
    float creep=.052*cos(2.86*p.x+3.1*p.y-a*.45)*sin(2.18*p.x-.72*a);
    float b=.015*sin(8.1*p.y+7.61*p.x-a*.57);
    return -.081*sag+wave+creep+b;
}
Surface castFilm(vec2 xy){
    float angle=pose;
    float v=sin(angle),c=cos(angle);
    vec2 screen=(xy-center)/758.;
    vec3 cam=vec3(3.8*v,0.,3.8*c);
    vec3 d=normalize(vec3(screen.x*c,screen.y,-screen.x*v)-cam);
    float s=-cam.z/d.z;
    vec3 p=cam+s*d;
    for(int k=0;k<2;k++){
        s=(surfaceDepth(p.xy)-cam.z)/d.z;
        p=cam+s*d;
    }
    vec2 e=vec2(.002,0.);
    vec2 slope=.25e3*vec2(surfaceDepth(p.xy+e.xy)-surfaceDepth(p.xy-e.xy),
                             surfaceDepth(p.xy+e.yx)-surfaceDepth(p.xy-e.yx));
    vec3 n=normalize(vec3(-slope,1.));
    vec3 ray=reflect(d,n);
    return Surface(p,ray,sat(-dot(d,n)),screen);
}
vec3 silk(Surface f,float edge,float h){
    vec3 v=f.n;
    float key=pow(sat(dot(normalize(vec3(-.25,.25,.96)),v)),3.);
    float strip=card(v,vec3(-.28,.44,.69),vec2(.73,.095),-.34,.17);
    float panel=card(v,vec3(.12,.48,.47),vec2(.73,.51),.64,.32);
    float window=card(v,vec3(-.48,-.41,.7),vec2(.82,.36),-.11,.14);
    float kick=pow(sat(dot(normalize(vec3(.48,-.33,1.)),v)),5.);
    vec3 src=vec3(.24,.39,.45)+vec3(1.,.98,.96)*1.8*key;
    src+=vec3(.81,.97,1.)*(strip*.64+panel*.38+window*1.25);
    src+=vec3(.66,.91,1.)*kick*.69;
    float lamp=card(v,vec3(-.06,.049,.95),vec2(.88,.52),-.31,.46);
    float side=card(v,vec3(.11,.23,.7),vec2(.7,.058),-.34,.048);
    float ground=card(v,vec3(.38,-.068,.64),vec2(.96,.43),-.27,.16);
    vec3 fill=vec3(.71,.95,1.05)*lamp*2.15+vec3(.95,.99,1.)*side*1.41;
    fill+=vec3(.92,.97,.99)*ground*1.17;
    return src+fill;
}
float printed(vec2 xy){
    vec2 p=(xy-extra.xy)/max(extra.z,.01);
    vec2 uv=p/vec2(480.,192.)+.5;
    float q=textureLod(etched,uv,0.).x;
    return (q-.5)*68.*extra.z;
}
float returnWord(vec2 xy){
    vec2 p=(xy-extra.xy)/max(extra.z,.01);
    vec2 uv=p/vec2(480.,192.)+.5;
    return textureLod(thinnest,uv,0.).x;
}
float waveEdge(vec2 xy){
    float x=xy.x*.0078+time*.62;
    return .81*sin(x)+.19*sin(3.1*x-.41*time);
}
vec3 material(vec2 xy,vec2 span,float edge){
    Surface f=castFilm(xy);
    float x=f.coord.x;
    float u=sat((xy.y-span.x)/(span.y-span.x));
    float v=u*2.-1.;
    float h=span.y-span.x;
    float pix=pixel/758.;
    vec2 bend=vec2(.043*sin(x*3.1+.77*time),.031*cos(1.79*x-.58*time));
    vec2 uv=f.p.xy+.36*bend+vec2(.114,-.143);
    uv.y+=(.27+shift)*v;
    vec2 p=body(uv,time*.76);
    vec2 vort=flowA(p*.82+time*.013);
    vec2 shear=flowB(uv*1.03+vec2(.02*time,.03*time));
    vec2 local=flowA(uv*1.36-bend*.67);
    float wav=.5*vort.x+.23*vort.y+.13*shear.x+.08*shear.y;
    float micro=spots(uv+p*.012,24.,.102,pix);
    float colorFilm=depthNm(uv,p);
    // Reflected colors narrow to the first three hundred nanometres
    // around the draining region. Broad white centers, cyan overtone.
    float broad=bell((f.coord.y+.047*local.x+.017*wav)/.31);
    float localCalm=bell(x/.56);
    float around=broad*(.32+.68*localCalm);
    float centerTone=94.+9.*wav+2.*local.y;
    float layer=172.+.251*(colorFilm-438.)+v*67.+42.*wav+18.*shear.x;
    layer=16.+281.*stepSoft(-91.,388.,layer);
    float thick=mix(layer,centerTone,around);
    float letter=printed(xy);
    float contact=bell((letter-4.1)/3.12);
    float bleed=stepSoft(42.,3.,letter);
    thick=mix(thick,99.+4.*wav,control.z*bleed*.87);
    // Once the letters are read, their Newton-black domains grow. The
    // distance field of each glyph continues into the free surrounding film.
    // The local stream contributes distortion only beyond the letter stroke.
    float k=max(0.,control.w)*1310.;
    vec2 delta=xy-vec2(960.,535.);
    float outDist=length(max(abs(delta)-vec2(100.,15.),vec2(.0)));
    float bodyGap=max(27.,outDist);
    float dist=mix(letter,bodyGap,stepSoft(18.,31.,letter));
    float churn=.41*wav+.34*local.x+.24*shear.y;
    float along=.29*local.y+.36*shear.x+.18*vort.y;
    float jitter=stepSoft(5.,54.,dist)*min(93.,.23*dist);
    float blackPath=dist+jitter*(churn+.61*along);
    float smear=1.2+min(57.,.164*k);
    float flood=stepSoft(k+smear,k-smear,blackPath)*stepSoft(-.002,.0008,control.w);
    float centerline=.094*sin(2.8*x+.74*time)+.029*local.y;
    float dome=abs(v-centerline)+.142*churn+.046*along;
    float basin=stepSoft(.944,.69,dome);
    float cap=flood*basin;
    float etchedBlack=stepSoft(.51*pixel,-.51*pixel,letter)*control.z;
    thick=mix(thick,3.54+.7*wav,max(cap,etchedBlack));
    float velvet=1.-stepSoft(12.,61.,thick);
    thick=clamp(thick,1.1,1290.);
    float angle=abs(f.graze);
    vec3 R=lut(thick,angle);
    vec3 softbox=silk(f,edge,h);
    softbox+=vec3(.93,.975,.98)*around*4.;
    vec3 response=(R+vec3(.012,.017,.024)*(1.-velvet))*softbox;
    response+=vec3(.002,.004,.006)*(1.-velvet);
    response*=1.-.49*micro;
    vec3 silver=vec3(.86,.95,1.)*luma(response);
    response=mix(response,silver,.085);
    // Wetting and contact angle leave a real iridescent meniscus. It
    // recedes toward a single fine contour under increasing tension.
    float a=.5+.5*waveEdge(xy);
    float y0=abs(edge);
    float lip=bell((y0-1.4)/max(pixel,.72));
    float trough=bell((y0-3.1)/3.);
    float bank=bell(y0/min(28.,max(2.,h*.15)));
    float ridge=bell((y0-5.3)/1.8);
    vec3 rim=vec3(.37,.63,.74)*(.31+.69*a);
    response=mix(response,rim*.054,.75*trough);
    response+=rim*lip*1.04+rim*(.064*bank+.25*ridge);
    response+=vec3(.82,.91,.98)*(.01+.05*a)*contact*control.z*(1.-cap);
    vec3 rgb=transfer(response);
    vec3 bg=abyss(xy);
    rgb=bg+(1.-bg)*rgb;
    // Keep letters dark to the final pixel. The wet film flows and
    // collects at their edges, never through the body of the type.
    rgb=mix(rgb,bg,etchedBlack);
    if(extra.w>0.){
        float glyph=returnWord(xy)*extra.w;
        // A bright meniscus can run through the word for a few frames.
        // Transfer ink to the light side, ivory to the dark side. There
        // is only one type mask and one physical inversion.
        vec3 paperInk=vec3(40.,38.,32.)/255.;
        vec3 letterColor=mix(ivory,paperInk,stepSoft(.415,.525,luma(rgb)));
        rgb=mix(rgb,letterColor,glyph);
    }
    return rgb;
}
float outline(vec2 xy,vec2 span){
    vec2 q=vec2(abs(xy.x-center.x)-radius,max(span.x-xy.y,xy.y-span.y));
    float r=min(radius*.3,min(18.,.23*(span.y-span.x)));
    return -(length(max(q+r,vec2(0.)))+min(max(q.x+r,q.y+r),0.)-r);
}
void main(){
    vec2 xy=world;
    vec2 span=boundaries(xy);
    float d=outline(xy,span);
    vec3 rgb=paper;
    float coverage=stepSoft(-.61*pixel,.61*pixel,d);
    if(coverage>0.){
        rgb=material(xy,span,d);
    }
    if(backdrop>0.){
        rgb=mix(paper,rgb,coverage);
        coverage=1.;
    }
    fragColor=vec4(dither(rgb,gl_FragCoord.xy),coverage);
}
