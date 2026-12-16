
uniform vec4 cleatAxis,shinAxis;
uniform vec4 solar;
// Bicycle. Physical chain pitch, opaque parts and three-stop studio sky.
uniform vec2 res;
uniform vec3 eye,rightAxis,upAxis,forward;
uniform float lens,focus,iris,pathPos,chainSide,clockTime,grade;
uniform sampler2D exterior,pore,raw;
uniform sampler2DShadow occluders;
uniform float zOnly;
uniform float spin,slices,motionOn,spokeOffset;
uniform sampler2D motion;
const vec3 lamp=vec3(-.36816,.74992,.54966);
vec3 shadowClip(vec3 pos){
    vec3 u=normalize(cross(lamp,vec3(.0,1.,.0)));
    vec3 v=cross(u,lamp);
    vec3 d=pos-vec3(132.,-28.,0.);
    return vec3(dot(d,u),dot(d,v),-dot(d,lamp))/vec3(520.,570.,570.);
}
float lightMask(vec3 p){
    vec3 projected=.5+.5*shadowClip(p);
    if(any(greaterThan(abs(projected-.5),vec3(.494))))return 1.;
    projected.z-=.00057;
    float sum=texture(occluders,projected)*2.;
    sum+=textureOffset(occluders,projected,ivec2(-1,-1));
    sum+=textureOffset(occluders,projected,ivec2( 1,-1));
    sum+=textureOffset(occluders,projected,ivec2( 1, 1));
    sum+=textureOffset(occluders,projected,ivec2(-1, 1));
    return sum/6.;
}
const float TAU=6.28318530718;
const float PI=3.14159265359;
float sat(float v){return clamp(v,0.,1.);}
vec3 sat(vec3 v){return clamp(v,vec3(0.),vec3(1.));}
float sq(float v){return v*v;}
float gauss(float x,float s){return exp(-sq(x/s));}
vec2 radial(float a){return vec2(cos(a),sin(a));}
mat2 rotateBy(float a){vec2 c=radial(a);return mat2(c.x,c.y,-c.y,c.x);}
vec3 direction(vec2 xy){return normalize(xy.x*res.x/res.y*rightAxis+xy.y*upAxis+lens*forward);}
float bokeh(float depth){return sat(abs(1.-focus/max(4.,depth))*iris);}
float n2(vec2 xy){return texture(pore,xy/512.).r;}
vec3 distant(vec3 d){
    vec2 uv=vec2(.5,.3)+vec2(.49,-.80)*vec2(d.x,d.y);
    vec3 col=textureLod(exterior,uv,3.8).rgb;
    col=1.12*mix(col,vec3(.91,.733,.49),smoothstep(.15,.55,d.y));
    return col;
}
#ifdef QUAD
out vec2 uv;
void main(){
    uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(uv*2.-1.,0.,1.);
}
#endif
#ifdef WORLD
in vec2 uv;
out vec4 outPixel;
void main(){
    vec2 q=uv*2.-1.;
    vec3 dir=direction(q);
    vec3 col=distant(dir);
    float coc=1.;
    if(dir.y<-.01){
        float sec=(-332.67-eye.y)/dir.y;
        vec3 p=eye+dir*sec;
        vec2 st=p.xz;
        st.x+=pathPos*334./rearRadius;
        float offset=st.y-806.+82.*sin(st.x*.00016);
        float big=n2(st*.007);
        float tiny=n2(st*1.35);
        float rough=n2(st*.266);
        float gravel=n2(st*.071);
        float flow=n2(st*vec2(.024,.55));
        float grit=dot(vec4(gravel,rough,tiny,big)-.5,vec4(.094,.237,.17,.082));
        float paint=(1.-smoothstep(59.+12.*grit,69.+12.*grit,abs(offset)));
        vec3 asphalt=mix(vec3(.042,.049,.051),vec3(.55,.51,.39),paint*.81);
        asphalt*=max(.12,.62+.64*flow+grit*3.1);
        float ao=gauss(length(p.xz*vec2(.39,1.)),36.);
        float ground=gauss(length(p.xz*vec2(.17,1.)),57.);
        float shadow=gauss(p.z-139.,73.)*gauss(p.x,619.);
        float litPatch=lightMask(p);
        vec3 lit=asphalt*(1.-ao*.91)*(1.-shadow*.71)*(.57+.41*litPatch);
        lit*=vec3(.94,1.05,1.1);
        lit+=pow(max(.0,1.+dir.y),3.)*vec3(.21,.14,.08)*(.34+.68*big);
        lit+=vec3(.009,.014,.017);
        lit*=1.-ground*.61;
        lit*=1.-ao*.79;
        col=mix(col,lit,1.-smoothstep(2300.,6500.,sec));
        coc=bokeh(dot(dir*sec,forward));
    }
    vec3 key=normalize(vec3(.62,.27,-.78));
    float flare=pow(max(0.,dot(dir,key)),21.);
    col+=vec3(.9,.52,.217)*flare;

    if(solar.w>.0){
        vec3 emitter=normalize(solar.xyz);
        float dist=length(dir-emitter);
        float sun=1.-smoothstep(.0041,.0055,dist);
        vec3 air=vec3(.143,.205,.251)*(.42+.75*dir.y);
        vec3 bounce=vec3(.77,.467,.191)*exp(-sq(dist/.33));
        vec3 glow=vec3(1.,.624,.22)*(.17*exp(-sq(dist/.15))+.67*exp(-sq(dist/.032)));
        vec3 directSun=vec3(1.,.742,.41)*(33.*sun+2.7*exp(-sq(dist/.010)));
        col=mix(col,air+bounce*.23,.89)+solar.w*(glow+directSun);
    }
    outPixel=vec4(max(vec3(.0),col),coc);
}
#endif
#ifdef CYCLE
in vec3 xyz,norm;
in float material,bone;
out vec3 localPos,worldNormal,P;
out float depth_;
flat out int kind;
vec2 pin(float s){
    s=mod(s,L);
    if(s<run)return rearRadius*radial(top)+s*radial(top-PI*.5);
    s-=run;
    if(s<frontArc)return crank+frontRadius*radial(top-s/frontRadius);
    s-=frontArc;
    if(s<run)return crank+frontRadius*radial(low)+s*radial(low-PI*.5);
    s-=run;
    return rearRadius*radial(low-s/rearRadius);
}
void main(){
    vec3 pos=xyz;
    vec3 N=norm;

    if(bone>3.5){
        vec4 pivot=bone>4.5?shinAxis:cleatAxis;
        mat2 R=mat2(pivot.z,pivot.w,-pivot.w,pivot.z);
        pos.xy=pivot.xy+R*xyz.xy;
        N.xy=R*N.xy;
    }else if(bone>2.5){

        float u=pathPos+(2.*gl_InstanceID+chainSide)*pitch;
        vec2 pa=pin(u),pb=pin(u+pitch);
        vec2 E=normalize(pb-pa);
        mat2 orient=mat2(E.x,E.y,-E.y,E.x);
        pos.xy=(pa+pb)*.5+orient*xyz.xy;
        pos.z+=zchain;
        N.xy=orient*N.xy;
    }else if(bone>1.5){
        mat2 R=rotateBy(-pathPos/frontRadius);
        pos.xy=crank+R*(pos.xy-crank);
        N.xy=R*N.xy;
    }else if(bone>.5){
        float advance=0.;
        if(abs(spin)>1.e-7)advance=spokeOffset+spin*((float(gl_InstanceID)+.5)/slices-.5);
        mat2 R=rotateBy(-pathPos/rearRadius-advance);
        pos.xy=R*pos.xy;
        N.xy=R*N.xy;
    }
    localPos=xyz;
    worldNormal=N;
    if(bone>.5&&bone<1.5&&pos.y<-329.){
        // A 1.33 mm radial deflection leaves about 60 mm in road contact.
        float d=pos.y+332.67;
        pos.y=-332.676+.5*(d+sqrt(d*d+.0196));
    }
    P=pos;
    kind=int(material+.5);
    vec3 q=pos-eye;
    vec3 pr=vec3(dot(q,rightAxis),dot(q,upAxis),dot(q,forward));
    float farD=6000., nearD=.8;
    gl_Position=vec4(pr.x*lens/(res.x/res.y),pr.y*lens,
             ((farD+nearD)*pr.z-2.*nearD*farD)/(farD-nearD),pr.z);
    depth_=pr.z;
    if(zOnly>.5)gl_Position=vec4(shadowClip(pos),1.);
}
#endif
#ifdef SUN_DEPTH
void main(){}
#endif
#ifdef SHADE
in vec3 localPos,worldNormal,P;
in float depth_;
flat in int kind;
out vec4 outPixel;
vec3 normalMap(vec3 N,vec3 pos,float h,float strength){
    vec3 tx=dFdx(pos),ty=dFdy(pos);
    vec3 sx=cross(ty,N),sy=cross(N,tx);
    float det=dot(tx,sx);
    vec3 grad=sign(det)*(dFdx(h)*sx+dFdy(h)*sy);
    return normalize(max(abs(det),.0000001)*N-strength*grad);
}
void main(){
    vec3 V=normalize(eye-P);
    vec3 N=normalize(worldNormal);
    if(abs(spin)>1.e-7&&dot(V,N)<0.)discard;
    if(dot(V,N)<0.)N=-N;
    vec2 xy=localPos.xy;
    float radialD=length(xy);
    float axial=atan(xy.y,xy.x);
    vec2 coord=vec2(330.*axial,radialD+localPos.z*.53);
    vec2 part=vec2(xy.x+localPos.z*1.33,xy.y+localPos.z*.389);
    float grind=n2(part*vec2(9.,38.));
    float grain=n2(part*23.);
    float floss=n2(coord*vec2(1.7,17.));
    float trace=sin(coord.x*6.+.55*coord.y)*sin(coord.y*8.-.33*coord.x);
    float fade=1.-smoothstep(.06,.57,length(fwidth(coord)));
    vec3 base=vec3(.022,.028,.034);
    float specular=.23,rough=.27,metal=.08;
    float noiseH=grain-.5;
    float strength=.002;
    float reflectivity=1.;
    if(kind==2||kind==9||kind==3||kind==10||kind==19||kind==20){
        base=vec3(.139,.134,.123);
        if(kind==2)base*=.74;
        if(kind==3)base*=1.24;
        if(kind==9||kind==19)base*=.50;
        if(kind==10)base*=.213;
        rough=kind==3?.103:.24;
        if(kind==20)rough=.286;
        if(kind==19)rough=.166;
        metal=.97;
        specular=1.36;
        strength=.0009;
        noiseH=.68*(grind-.5)+.28*(grain-.5);
        base*=1.+noiseH*.23;
        if(kind==20){
            float d=abs(length(vec2(abs(xy.x)-6.35,xy.y))-2.62);
            base*=1.-.52*gauss(d,.09);
            base*=1.-.16*gauss(xy.y,.61);
        }
    }
    if(kind==4||kind==13){
        base=vec3(.64,.058,.0028);
        specular=.43;
        rough=.123;
        metal=.11;
        strength=.0004;
    }
    if(kind==5||kind==15){
        base=vec3(.019,.023,.024);
        specular=.32;
        float weft=.5+.5*trace*fade;
        base*=.60+.81*weft;
        noiseH=.6*weft+.4*grain;
        strength=.0055;
        rough=.31;
        metal=.44;
    }
    if(kind==8||kind==16||kind==17){
        base=vec3(.053,.067,.077);
        specular=.37;
        metal=.83;
        rough=.26;
    }
    if(kind==6||kind==7){
        bool tanWall=kind==7;
        base=tanWall ? vec3(.38,.219,.094):vec3(.018,.021,.022);
        float seam=sin(224.*axial+abs(localPos.z)*.26);
        float t=1.-smoothstep(.89,.99,seam);
        float cut=gauss(abs(localPos.z)-11.85,.19);
        float hatch=sin(2340.*axial+abs(localPos.z)*3.1)*fade;
        float wall=tanWall ? (1.+.14*hatch):.86+.25*t;
        float stripe=gauss(radialD-316.8,.26)+gauss(radialD-314.,.19);
        base*=wall*(1.-.62*cut)*(.79+.42*floss)*(1.-.58*stripe);
        strength=.037;
        noiseH=.66*(floss-.5)+.22*t-.7*cut;
        specular=.163;
        rough=.46;
        metal=.0;
    }
    if(kind==14){base=vec3(.51,.523,.536);specular=.55;rough=.23;}

    if(kind>=21){
        // Half-matte synthetic upper with small perforations and bonded edges.
        vec2 st=vec2(localPos.x+.27*localPos.z,localPos.y-.24*localPos.z);
        vec2 holes=st/3.35;
        holes.x+=.5*mod(floor(holes.y),2.);
        float d=length(fract(holes)-.5);
        float vent=(1.-smoothstep(.082,.154,d))*smoothstep(-128.,-62.,localPos.x);
        vent*=1.-smoothstep(.22,.6,length(fwidth(st)));
        base=vec3(.034,.042,.049)*(1.-vent*.85);
        base*=.91+.18*grind;
        specular=.152;
        rough=.49;
        metal=.023;
        float fabric=gauss(fract(st.x*.876)-.5,.133);
        float thread=gauss(fract(st.y*2.7)-.5,.167);
        float atten=1.-smoothstep(.08,.51,length(fwidth(st)));
        if(kind==22){base=vec3(.027,.031,.034);specular=.22;rough=.255;}
        if(kind==23){
            base=vec3(.052,.058,.068)*(.72+grain*.46);
            base*=1.-(.4*fabric+.17*thread)*atten;
            specular=.071;rough=.617;
        }
        if(kind==24){base=vec3(.22,.252,.26);specular=.28;rough=.26;}
        if(kind==25){base*=.49;specular=.122;rough=.41;}
        if(kind==26){base=vec3(.011,.013,.017);specular=.085;rough=.68;}
        strength=.008;
        noiseH=.46*(grain-.5)+.095*(fabric-thread)*atten-.46*vent;
    }
    N=normalMap(N,P,noiseH,strength);
    vec3 R=reflect(-V,N);
    vec3 L0=normalize(lamp);
    float visible=lightMask(P+N*.24);
    vec3 L1=normalize(vec3(1.,.46,.24));
    float q=max(0.,dot(N,L0))*(.084+.916*visible);
    float fill=max(0.,dot(N,L1));
    float horizon=1.-smoothstep(-.17,.77,dot(N,vec3(.0,1.,.0)));
    float rim=pow(1.-sat(dot(N,V)),3.);
    vec3 key=vec3(1.56,1.18,.78);
    vec3 cool=vec3(.38,.53,.73);
    vec3 direct=vec3(.041,.052,.061)+key*(1.12*q+.12*rim)+cool*(fill+.18*(1.-horizon));
    vec3 diffuse=base*direct;
    float upGlide=R.y-.115*R.x+.18+.123*sin(R.x*5.-clockTime*.5);
    float bounce=.22*gauss(upGlide+.57,.137)+.094*gauss(upGlide-.25,.32);
    vec3 env=vec3(.014,.02,.025)+cool*bounce+vec3(.18,.139,.11)*smoothstep(.13,.96,R.y);
    float line=gauss(upGlide-.45,.09*(rough+.27))*1.12;
    float strip=gauss(R.x+.44*R.y+.62,.037+rough*.13)*smoothstep(-.8,.4,R.y);
    float panel=gauss(R.x-.91*R.z-.41,.044+rough*.10)*smoothstep(-.08,.72,R.y);
    float hi=pow(max(.0,dot(R,L0)),110./(rough+.12));
    float fillHi=pow(max(.0,dot(R,L1)),33./(rough+.15));
    float backWall=gauss(dot(R,vec3(.65,.94,.13))+.08,.051+.26*rough);
    env+=key*(line+hi*1.8)+cool*(strip+fillHi*.76)+panel*vec3(.87,.86,.81);
    env+=backWall*vec3(.88,.74,.52);
    env*=.34+.66*visible;
    vec3 ambient=base*vec3(.041,.045,.059);
    float fresnel=mix(.245,.67,metal)+rim*.8;
    vec3 glossy=env*specular*fresnel;
    vec3 result=diffuse+ambient+glossy;
    if(kind==4||kind==13)result+=vec3(.031,.003,.0001);
    // Occlusion in the web between adjacent plates and around each roller.
    if(kind==9||kind==20){
        result*=.49+.51*smoothstep(1.84,3.55,length(vec2(abs(xy.x)-6.35,xy.y)));
    }
    float distFromCog=length(P.xy);
    float contact=gauss(P.z-45.,29.)*gauss(distFromCog,67.);
    float occ=(1.-contact*.47);
    if((kind==2||kind==3||kind==9)&&P.z>25.&&P.z<80.&&distFromCog<90.){
        float axle=1.-smoothstep(20.,50.,distFromCog);
        occ*=1.-.57*axle;
    }
    vec3 mist=vec3(.018,.021,.023)*smoothstep(260.,670.,depth_);

    if(solar.w>.0){
        vec3 emitter=normalize(solar.xyz);
        float grazing=pow(max(.0,dot(R,emitter)),136./(.36+rough));
        float transmission=pow(1.-sat(dot(V,N)),5.);
        float nearSun=exp(-sq(length(V+emitter)/.15));
        vec3 amber=vec3(1.,.643,.245);
        result*=.83;
        result+=solar.w*amber*((.52+1.6*metal)*grazing+.74*transmission*nearSun);
    }
    result=result*occ+mist;
    outPixel=vec4(max(vec3(.0),result),bokeh(depth_));
    if(abs(spin)>1.e-7)outPixel=vec4(outPixel.rgb,1.)/slices;
}
#endif
#ifdef GRADE
in vec2 uv;
out vec4 outPixel;
vec4 sourceAt(vec2 tc,float level){
    vec4 body=textureLod(raw,tc,level);
    if(motionOn>.5){
        vec4 spokes=textureLod(motion,tc,level);
        body.rgb=body.rgb*(1.-sat(spokes.a))+spokes.rgb;
    }
    return body;
}
vec3 filmic(vec3 x){
    x=max(vec3(.0),x-.003);
    return (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
}
void main(){
    vec2 xy=(uv-.5)*vec2(1.7778,1.);
    vec4 center=sourceAt(uv,0.);
    float radius=center.w*15.*res.y/1080.;
    float level=log2(max(1.,radius*.65));
    vec3 defocus=sourceAt(uv,level).rgb;
    if(radius>1.24){
        vec2 spin=vec2(1.,0.);
        vec3 total=defocus*2.;
        for(int i=1;i<=9;i++){
            vec2 q=uv+spin*sqrt(float(i)/10.)*radius/res;
            total+=sourceAt(q,max(0.,level-1.6)).rgb;
            spin=mat2(-.73737,.67549,-.67549,-.73737)*spin;
        }
        defocus=mix(defocus,total/11.,smoothstep(1.24,2.4,radius));
    }
    vec3 bloom=sourceAt(uv,max(2.,log2(res.y/32.))).rgb;
    vec3 broad=sourceAt(uv,max(3.,log2(res.y/9.))).rgb;
    vec3 col=defocus+.043*max(vec3(.0),bloom-.18)+.039*max(vec3(.0),broad-.31);
    col*=1.-.29*dot(xy,xy);
    vec3 dir=direction(uv*2.-1.);
    float warm=pow(max(0.,dot(dir,normalize(vec3(.62,.27,-.78)))),21.);
    col+=vec3(.125,.057,.024)*warm;

    if(solar.w>.0){
        vec3 emitter=normalize(solar.xyz);
        vec2 st=vec2(dot(emitter,rightAxis)*res.y/res.x,dot(emitter,upAxis));
        vec2 q=.5+.5*st*lens/max(.2,dot(emitter,forward));
        float radiusSource=max(1.,res.y/1080.*15.);
        // Defocus and diffraction are driven by the exposed disc. The same
        // shutter-integrated spokes partially occlude it in the light meter.
        vec3 band=sourceAt(q,log2(radiusSource)).rgb;
        float visibility=smoothstep(.72,7.8,dot(band,vec3(.39,.52,.09)));
        vec2 where=(uv-q)*vec2(res.x/res.y,1.);
        float d=length(where);
        float a=atan(where.y,where.x);
        float star=pow(abs(cos(a*5.+.42)),24.)*exp(-d*19.);
        vec3 halo=vec3(1.,.484,.141)*(.24*exp(-d*5.)+.72*exp(-d*19.)+.64*exp(-d*41.));
        vec3 scatter=vec3(1.,.674,.284)*(.39*star+.043*exp(-sq(where.y/.012))*exp(-d*4.6));
        col+=solar.w*visibility*(halo+scatter);
    }
    col*=grade;
    col=pow(filmic(col),vec3(.525));
    col=1.074*(col-.226)+.226;
    col=mix(vec3(.008,.025,.039),col,vec3(.992,.971,.947));
    float n=texture(pore,(gl_FragCoord.xy+floor(clockTime*60.)*vec2(47.,-71.))/512.).r;
    col+=.019*(n-.5);
    outPixel=vec4(sat(col),1.);
}
#endif
