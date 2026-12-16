#version 330
// SHARED
// LIGHT
centroid in vec3 P;
centroid in vec3 N;
centroid in vec3 rest;
centroid in vec2 coords;
flat in vec4 info;
flat in float index_;
uniform vec4 palette[32]; // linear RGB and specular roughness
uniform vec2 response[32]; // metallic and finish
uniform sampler2D inkMap;
uniform vec3 size;
uniform float solidTint;
uniform float editLens;
uniform float gripMetal;
uniform float showInk;
uniform float spring;
uniform float grainDepth, leafLight;
out vec4 outColor;
float mortar(float r,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(r));}
float edgeAA(float q,float w){
    float dd=max(.00001,fwidth(q));
    return mortar(q,dd*w,dd*.61);
}
vec3 antireflect(vec3 n,vec3 v,vec3 p,float rough,out float opacity){
    vec2 l=(p.xz-MOUNT)/14.66;
    vec3 r=reflect(-v,n);
    float ndv=abs(dot(v,n));
    float pivot=length(l);
    vec3 reflection=boxes(p,r,rough*.62);
    float c=.025+.71*pow(1.-ndv,4.);
    vec3 tint=index_<.5?vec3(.125,.80,.98):vec3(.45,.24,.98);
    vec3 angleMix=.55+.45*cos(vec3(1.,.71,.56)*ndv*17.+vec3(.6,1.44,.28));
    vec3 ar=mix(tint,angleMix,.38);
    // Secondary coated cell. Distinct card reflections shift in opposite
    // directions as the view passes through the optical axis.
    vec3 n_inner=normalize(vec3(l.x*.66,-1.,l.y*.66));
    vec3 redir=reflect(-v,n_inner);
    vec3 rear=boxes(p,redir,.115);
    vec2 offset=v.xz*.78+vec2(.09,-.02);
    vec2 h=l-offset;
    float inner=inside(length(h),.71,.064);
    float edgeLight=exp(-sq((length(h)-.66)/.037));
    float glint=exp(-sq((length(l+v.xz*.53)-.49)/.068));
    float outer=pow(sat(pivot),3.);
    vec3 irr=ar*(reflection*(c+.006)+.0023);
    irr+=rear*vec3(.008,.028,.032)*inner*(index_<.5?.87:.42);
    irr+=vec3(.012,.11,.182)*edgeLight*sat(.45-l.y-.32*l.x)*.71;
    irr+=vec3(.089,.018,.116)*glint*sat(.45+l.y+.45*l.x)*.66;
    irr+=vec3(.000,.006,.014)*outer;
    vec2 local=rotate2(l+.71*v.xz-vec2(-.38,.46),-.21);
    local.y+=.36*local.x*local.x;
    float catchlight=inside(boxSDF(local,vec2(.163,.041),.026),0.,.017);
    float strip=inside(boxSDF(local-vec2(.213,.0),vec2(.015,.044),.012),0.,.008);
    float pin=inside(length(l+.48*v.xz-vec2(.43,.15)),.039,.016);
    float secondary=inside(boxSDF(rotate2(l-.52*v.xz-vec2(.31,-.34),.22),vec2(.061,.108),.055),0.,.02);
    if(index_<.5)irr+=vec3(.42,.85,.98)*(catchlight+strip*.5)*.49+vec3(.097,.205,.28)*pin;
    if(index_>.5)irr+=vec3(.12,.054,.017)*secondary;
    float occ=inside(pivot,.97,.15);
    if(photo.x>.001){
        vec3 additional=lensRail(p,r,rough)*(index_<.5?.96:.44);
        irr=mix(irr,irr*.79+additional,photo.x);
    }
    irr*=.83+.17*occ;
    opacity=clamp(.026+.54*pow(luminance(irr)*3.2,.53)+.07*outer,.042,.74);
    return toDisplay(irr/max(.08,opacity));
}
float obscurance(vec3 p,vec3 n,int tag,int move){
    // Local contact at the exact coordinates of the hose, mount, barrel
    // seal, release and shaft. The screen-space pass adds residual occlusion.
    float ao=1.;
    vec2 mount=p.xz-MOUNT;
    float r=length(mount);
    if(tag==1 || tag==8){
        if(p.y<0.){
            float d=r-29.54;
            ao*=.38+.62*smoothstep(-.2,2.4,d);
            ao*=1.-.33*exp(-max(0.,d)*.127);
            // Oblique, diffuse shadow of the front cell on the body.
            vec2 dir=vec2(4.0,-5.7)*(1.+.037*(action.x+action.y));
            float shadeRing=length(mount-dir)-28.;
            ao*=1.-.23*inside(shadeRing,0.,6.4);
            ao*=1.-.44*exp(-max(0.,p.x+31.53)*.61);
            float gate=boxSDF(p.xz-vec2(42.45,19.15),vec2(9.86,4.65),3.12);
            ao*=1.-.32*exp(-max(0.,gate)*1.76);
            ao*=1.-.27*exp(-abs(length(p.xz-vec2(42.32,7.03))-3.10)*1.7);
            ao*=1.-.28*exp(-abs(length(p.xz-vec2(49.52,7.03))-1.4)*1.7);
        }
        if(p.z>30.){
            float d=length(p.xy-vec2(33.,0.))-11.39;
            ao*=1.-.56*exp(-max(0.,d)*.54);
            float gate=boxSDF(p.xy-vec2(-10.8,0.),vec2(10.24,9.7),2.1);
            ao*=1.-.31*exp(-max(0.,gate)*.76);
        }
    }
    if(tag==2){
        float d=length(p.xy-vec2(-44.8,-1.5))-8.7;
        ao*=1.-.57*exp(-max(0.,d)*.59)*smoothstep(30.,34.,p.z);
        vec2 groove=p.xz-vec2(-47.,-.1);
        float lane=abs(fract(groove.x/1.075+.5)-.5);
        float ends=inside(abs(groove.y),26.42,.51)*smoothstep(-.9,-.35,groove.x)*inside(groove.x,timing.z*1.075-.45,.47);
        ao*=1.-.30*ends*inside(lane,.33,.15)*step(p.y,-20.3);
    }
    if(tag==3)ao*=.76+.24*abs(n.y);
    if(tag==4 || tag==17){
        ao*=.78+.22*smoothstep(15.,18.,-p.y);
        ao*=1.-.28*exp(-sq((-p.y-20.66)/.41));
    }
    if(tag==5){
        float start=move==2?26.4:(27.3+action.x);
        ao*=.43+.57*smoothstep(-.36,3.8,-p.y-start);
    }
    if(tag==12)ao*=.40+.60*smoothstep(20.,29.,-rest.y);
    if(tag==10)ao*=.94-.43*smoothstep(7.,13.,r);
    if(shade>1.5)ao*=.65+.35*smoothstep(-34.4,-26.4,p.z);
    return max(.06,ao);
}
vec3 studio(int mat,int tag,int mech,vec3 n,vec3 v){
    vec4 attr=palette[mat];
    float metal=response[mat].x;
    int finish=int(response[mat].y+.5);
    vec3 base=attr.rgb;
    float rough=attr.w;
    if(finish==3){
        base=grip;
        rough=surface.w;
        metal=gripMetal;
    }
    float radius=length(P.xz-MOUNT);
    vec2 st=abs(n.y)>.58?rest.xz:(abs(n.z)>.64?rest.xy:rest.yz);
    // Screen-filtered, physically fixed microtexture on the cap and shell.
    float dx=max(length(dFdx(P)),length(dFdy(P)));
    float direct=inside(dx,.10,.060);
    float flecks=(tile(st*23.)-.5)*direct+(noise(st*5.7)-.5)*.49;
    float tooth=finish==3?grainDepth:(finish==1?.39:.18);
    float ink=0.;
    if(tag==6 || tag==7 || tag==8 || tag==1){
        float side=tag==7?n.z:-n.y;
        vec2 uv=coords;
        if(tag==1)uv=vec2(.25+(rest.x-43.20)/40.,.75-(rest.z+20.4)/40.);
        ink=texture(inkMap,uv).r*showInk*smoothstep(.72,.975,side);
        if(tag==1 && (abs(rest.x-43.2)>9.7 || abs(rest.z+20.40)>9.7 || phase<8.3))ink=0.;
        if(tag==6 || tag==7)base=mix(base,vec3(.74,.736,.695),ink);
        else base=mix(base,vec3(.017,.020,.023),ink);
        metal*=1.-ink;
        rough=mix(rough,.39,ink);
    }
    vec3 perturb=vec3(flecks,noise(st.yx*6.2)-.5,tile(st*15.+19.)-.5);
    n=normalize(n+perturb*tooth*.079*direct);
    rough=clamp(rough+flecks*.076*tooth,.055,.82);
    base*=1.+flecks*(.052+.099*tooth);
    if(tag==7 || tag==6 || finish==8 || finish==9){
        float q=tag==7?length(rest.xy-vec2(33.,0.)):length(rest.xz-MOUNT);
        float a=sin(130.*q)*inside(130.*fwidth(q),3.,1.5);
        rough+=a*.019*direct;
        base*=1.+a*.045*direct;
    }
    float occ=obscurance(P,n,tag,mech);
    float nv=sat(dot(n,v));
    vec3 refl=reflect(-v,n);
    vec3 key=diffuseLight(P,n);
    vec3 fres=mix(vec3(.042),base,metal);
    fres+=max(vec3(0.),vec3(1.-rough*.61)-fres)*pow(1.-nv,5.);
    vec3 lighting=boxes(P,refl,rough);
    vec3 spec=lighting*fres*(1.-rough*.66);
    if(tag==7)spec*=.46;
    if(finish==8 || finish==9 || finish==10)spec*=.77;
    vec3 c=key*base*(1.-.86*metal)+spec;
    c*=occ;
    if(photo.x>.001)c=mix(c,finishMetal(c,rough,metal),photo.x);
    if(finish==12 || finish==13)c+=vec3(.26,.253,.22)*surface.x+vec3(1.,.93,.75)*spring*1.80;
    if(finish==14)c+=vec3(.002,.021,.038)*inside(length(P.xz-vec2(42.32,7.03)),1.02,.16);
    if(finish==16)c+=vec3(.000,.024,.038)*.35;
    if(finish==17){
        float a=TAU*index_/9.+timing.x;
        float steel=.5+.5*cos(a-.61);
        float scan=.5+.5*cos(a*3.+.74);
        float cut=1.-smoothstep(.0,.13,abs(coords.y-3.5));
        float facet=1.-smoothstep(.8,2.1,abs(coords.y-4.3));
        float edge=smoothstep(1.0,3.8,coords.y)*.25;
        c*=.62+.54*steel+.26*sat(radius*.1);
        c+=vec3(.013,.016,.018)*(.14+.69*steel+.57*scan)*occ*(.92+edge);
        c+=vec3(.024,.024,.021)*pow(sat(facet),3.)*occ;
        c*=.96+.04*sin(1.7*coords.x);
        c+=vec3(.0007,.001,.002);
        c*=leafLight;
    }
    if(finish==18)c+=vec3(.0006,.002,.003);
    if(finish==25){
        float on=smoothstep(.05,.45,action.x);
        c=mix(vec3(.018,.021,.022)+spec*.5,c+base*.4,on);
    }
    return toDisplay(c);
}
vec3 clay(int tag,int mat,vec3 n,vec3 v){
    vec3 m=vec3(dot(n,ex),dot(n,ey),dot(n,ez));
    float key=sat((dot(m,normalize(vec3(-.32,.81,.50)))+.32)*.76);
    float fill=sat(dot(m,normalize(vec3(.84,.24,.14))));
    float shadeV=.319+.253*key+.090*fill+.014*sat(m.z);
    if(phase<2.66)shadeV+=.068*sat(-m.x)-.029*sat(m.x);
    vec3 c=vec3(shadeV);
    if(tag!=1 && phase>2.65){
        float shine=pow(sat(dot(normalize(vec3(-.32,.65,1.83)),m)),31.);
        c+=vec3(shine*.078);
        c*=.87+.13*obscurance(P,n,tag,int(info.y+.5));
    }
    if(tag==10){
        float phase=TAU*index_/9.+timing.x;
        c*=.81+.17*cos(phase-.9)+.038*sin(phase*3.1);
        c+=smoothstep(3.2,4.7,coords.y)*.045;
    }
    c=mix(c,toDisplay(palette[mat].rgb)*shadeV*1.58,solidTint);
    if(workflow.y>.01){
        float thick=uiScale*sx;
        vec3 b=abs(abs(P)-size);
        float w=0.,face=0.;
        if(tag==1 && timing.w<.04){
            int axis=int(index_+.5)/2;
            if(axis==0)w=max(edgeAA(b.y,.73*thick),edgeAA(b.z,.73*thick));
            if(axis==1)w=max(edgeAA(b.x,.73*thick),edgeAA(b.z,.73*thick));
            if(axis==2)w=max(edgeAA(b.x,.73*thick),edgeAA(b.y,.73*thick));
            face=.18;
        }
        if(tag==1 && timing.w>=.04 && editLens<.001 && operation.y<.5){
            float a=min(abs(fract(coords.x+.5)-.5)/max(fwidth(coords.x),.0001),
                        abs(fract(coords.y+.5)-.5)/max(fwidth(coords.y),.0001));
            w=inside(a,.45*thick,.54)*.98;
            face=.12;
        }
        if(tag==18 && operation.y>1.5){
            vec2 q=P.xz-MOUNT;
            float a=atan(q.y,q.x)*32./TAU;
            float side=fract(a+.5)-.5;
            float along=abs(side)/max(fwidth(a),.001);
            float corner=side>0.?side-.5:side+.5;
            float edge=length(q)*cos(corner*TAU/32.)/cos(PI/32.);
            float rad=30.35-operation.z*(4.73/cos(PI/32.));
            float dd=max(.00001,fwidth(edge));
            float outEdge=abs(edge-30.35)/dd;
            float inEdge=abs(edge-rad)/dd;
            bool face=index_<1.5;
            bool panel=index_>1.5 && index_<2.5;
            bool wall=index_>2.5 && index_<3.5;
            vec3 black=vec3(.034);
            vec3 orange=vec3(1.,.53,.08);
            if(face)c=mix(c,vec3(1.,.46,.06),.29);
            float rim=panel?inside(outEdge,.64*thick,.60):0.;
            float line=face?0.:inside(along,.56*thick,.51);
            if(wall)line=max(line,edgeAA(P.y+20.45,.64*thick));
            c=mix(c,black,max(line,rim));
            if(face || panel){
                float top=inside(inEdge,.70*thick,.60);
                c=mix(c,orange,top);
            }
            if(face)c=mix(c,orange,inside(length(q),2.16*thick*max(dd,.002),.055));
        }
        if((tag==4 || tag==5 || tag==6 || tag==12 || tag==17) && editLens>.001){
            vec2 q=P.xz-MOUNT;
            float a=atan(q.y,q.x)*32./TAU;
            float along=abs(fract(a+.5)-.5)/max(fwidth(a),.001);
            float h=length(q);
            float rib=abs(fract(coords.y+.5)-.5)/max(fwidth(coords.y),.001);
            float line=inside(along,.52*thick,.55);
            float cap=inside(rib,.39*thick,.51)*inside(fwidth(coords.y),.155,.10);
            float lineWidth=max(line,cap);
            vec3 black=vec3(.047);
            float ring=radians(2.);
            bool chosenPart=(tag==selected || (selected==5 && (tag==6 || tag==12)));
            float sel=chosenPart?1.:0.;
            float accent=chosenPart?smoothstep(26.,29.,-rest.y):0.;
            if(selected==4)accent=1.;
            c=mix(c,vec3(.99,.50,.045),.23*sel*accent);
            c=mix(c,mix(black,vec3(1.,.54,.063),sel*accent),lineWidth*editLens);
        }
        if(tag==1){
            float m=workflow.y;
            vec3 col=selected==1?vec3(1.,.53,.08):vec3(.066);
            c=mix(c,col,face*m*float(selected==1));
            c=mix(c,col,w*m);
        }
    }
    return c;
}
void main(){
    int mat=int(info.x+.5);
    int mech=int(info.y+.5);
    int tag=int(info.w+.5);
    vec3 n=normalize(N);
    vec3 v=normalize(eye-P);
    if(tag==9 && shade>.5){
        float a;
        vec3 film=antireflect(n,v,P,palette[mat].w,a);
        outColor=vec4(film,a);
        return;
    }
    if(dot(n,n)<.08)n=v;
    if(dot(n,v)<0.)n=-n;
    vec3 c=shade<.5?clay(tag,mat,n,v):studio(mat,tag,mech,n,v);
    if(shade>.5 && workflow.x<.999){
        float x=gl_FragCoord.x/res.x;
        float mixv=smoothstep(-.044,.04,workflow.x*1.29-.13-x-.0019*P.z-.002*P.y);
        c=mix(clay(tag,mat,n,v),c,mixv);
    }
    bool chosen=selected!=0 && (tag==selected ||
             (selected==5 && (tag==6 || (tag==12 && phase<6.24))) ||
             (selected==2 && tag==3));
    if(tag==18 && operation.y>1.5)chosen=index_<1.5;
    outColor=vec4(c,chosen?.75:.25);
}
