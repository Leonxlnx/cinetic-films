#version 330
uniform mat3 rot;
uniform float lamp, phase;
uniform sampler2DShadow shadeMap;
uniform mat3 toLamp;
uniform float shadeWeight;
centroid in vec3 vNorm;
centroid in vec3 vBase;
centroid in vec3 vLocal;
centroid in vec3 vView;
centroid in vec3 vOrig;
flat in float vCode;
flat in float vExtra;
flat in float vSide;
out vec4 outColor;
#define PI 3.14159265
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float gauss(float x){return exp(-x*x);}
float slope(float a,float b,float x){return sat((x-a)/(b-a));}
float noise(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float smoothNoise(vec2 p){
    vec2 f=fract(p);
    vec2 i=floor(p);
    f=f*f*(3.-2.*f);
    return mix(mix(noise(i),noise(i+vec2(1.,0.)),f.x),mix(noise(i+vec2(0.,1.)),noise(i+1.),f.x),f.y);
}
float threads(float f){
    float strength=1.-smoothstep(.14,.57,fwidth(f));
    return cos(f*6.283185)*strength;
}
float oval(vec2 p,vec2 c,vec2 scale){
    float d=length((p-c)/scale);
    float a=max(.002,.56*fwidth(d));
    return 1.-smoothstep(1.-a,1.+a,d);
}
vec3 FLAX=vec3(.881,.865,.786);
vec3 WHITE=vec3(.998,.986,.914);
vec3 GOLD=vec3(.992,.411,.050);
vec3 ORANGE=vec3(.956,.266,.017);
vec3 NAVY=vec3(.017,.068,.151);
float wingShadow(vec3 at,float key){
    // The full breast and the coverts sit in the same cast shadow. Small
    // differences in subpixel feather coverage do not move the key light.
    vec3 p=toLamp*at;
    vec2 uv=p.xy/272.+.5;
    float z=.5-(p.z+.28+.46*(1.-key))/302.;
    vec2 u=vec2(.00113,.00048);
    vec2 v=vec2(-u.y,u.x);
    float light=2.*texture(shadeMap,vec3(uv,z));
    light+=texture(shadeMap,vec3(uv+u,z))+texture(shadeMap,vec3(uv-u,z));
    light+=texture(shadeMap,vec3(uv+v,z))+texture(shadeMap,vec3(uv-v,z));
    light+=texture(shadeMap,vec3(uv+u+v,z))+texture(shadeMap,vec3(uv-u-v,z));
    light+=texture(shadeMap,vec3(uv+u-v,z))+texture(shadeMap,vec3(uv-u+v,z));
    return clamp(1.-light*.1,.0,1.)*shadeWeight;
}
vec3 IRIS=vec3(.012,.139,.385);
vec3 BLUE=vec3(.018,.330,.677);
vec3 AZURE=vec3(.018,.697,.961);
vec3 MINT=vec3(.085,.825,.936);
vec3 SAPPHIRE=vec3(.016,.256,.52);
vec3 BLACK=vec3(.008,.015,.025);
vec3 bodyColor(vec3 p,float seed,float tip,float width){
    float x=p.x,y=p.y,z=abs(p.z);
    float angle=atan(y-4.,z);
    float thread=smoothNoise(vec2(x+.38*seed,angle*35.));
    float shift=.44*seed+.29*(thread-.47);
    vec3 c=mix(ORANGE,GOLD,sat(.60+seed*.25+.16*sin(.54*x+.18*y)));
    c+=vec3(.115,.076,.044)*smoothstep(.27,1.,tip);
    float side=y+.78+.054*x+shift;
    float blue=smoothstep(-.5,1.7,side);
    c=mix(c,mix(IRIS,SAPPHIRE,.64+.34*seed),blue);
    if(x>9.){
        // Post-ocular cheek, white neck flash, black eye stripe, blue malar streak.
        float f=x+.16*seed,s=y+shift;
        float t=smoothstep(1.67,2.38,s)*(1.-smoothstep(11.57,12.11,s+.123*(f-20.)));
        float cheek=t*smoothstep(14.3,15.2,f)*(1.-smoothstep(40.9,42.4,f));
        c=mix(c,mix(ORANGE,GOLD,.66+.24*seed+.12*tip),cheek);
        float throat=slope(16.,28.,f)*slope(1.42,-.57,s);
        c=mix(c,WHITE,throat);
        float neckW=2.42+1.71*sat((s-2.85)/7.);
        float neck=(1.-smoothstep(neckW-.34,neckW+.72,abs(f-(16.66-.72*s))))*smoothstep(1.62,2.44,s)*(1.-smoothstep(10.68,11.76,s));
        c=mix(c,WHITE,neck);
        float cheekEdge=step(11.,f)*step(f,21.6)*step(-1.,s)*step(s,3.);
        c=mix(c,IRIS,.6*cheekEdge*(1.-neck));
        float m=slope(2.2,.83,abs(s-(.14*f-2.07)))*step(14.,f)*step(f,42.);
        c=mix(c,mix(IRIS,AZURE,sat(.44+.42*seed+.32*tip)),m);
        float eye=slope(3.21,1.25,abs(s-8.30+.24*(f-29.)))*slope(22.7,30.4,f);
        c=mix(c,BLACK,.93*eye);
        float brow=smoothstep(34.,36.,f)*smoothstep(6.85,7.36,s)*(1.-smoothstep(9.23,9.64,s-.085*(40.-f)));
        c=mix(c,mix(ORANGE,GOLD,.74+.25*seed),brow);
    }
    float crown=smoothstep(10.3,12.9,y+seed*.7)*smoothstep(3.,16.,x);
    float back=smoothstep(2.6,8.5,y+5.)*(1.-smoothstep(-2.,12.,x));
    float spine=1.-smoothstep(5.2,12.5,z+.84*seed);
    vec3 cyan=mix(SAPPHIRE,MINT,.61+.30*seed+.23*tip);
    c=mix(c,cyan,back*spine);
    vec3 head=mix(IRIS,BLUE,sat(.22+.20*seed+.24*tip));
    float dotting=smoothstep(.18,.84,tip)*slope(1.,.14,abs(width));
    float fleck=slope(-.95,-.47,seed)*sat(dotting*1.17)*(.69+.31*sin(.82*x-.18*z+.22*thread));
    head=mix(head,mix(AZURE,MINT,.53+.26*thread),.91*fleck);
    c=mix(c,head,crown);
    c=mix(c,IRIS,.68*(1.-smoothstep(1.,2.9,abs(x-10.)))*(1.-step(11.,y))*step(1.7,y));
    return c;
}
void main(){
    int code=int(vCode+.49);
    vec3 n=normalize(vNorm);
    vec3 N=normalize(rot*n);
    vec3 V=normalize(vView);
    vec3 ray=transpose(rot)*V;
    vec3 L=normalize(vec3(.71+.16*lamp,.88,.68));
    vec3 B=normalize(vec3(-.84,.63,-.69));
    vec3 H=normalize(V+L);
    float key=sat(dot(N,L));
    float fill=sat(dot(N,normalize(vec3(-.47,-.37,.78))));
    float rim=sat(dot(N,B));
    float nd=sat(abs(dot(N,V)));
    float fr=pow(1.-nd,3.);
    vec3 c=vec3(.7);
    vec3 p=vOrig;
    vec2 uv=vLocal.xy;
    float lineNoise=noise(gl_FragCoord.xy)-.5;
    float spec=pow(sat(dot(N,H)),45.);
    float speck=0.;
    float ao=1.;
    if(code==0||code==1){
        float seed=code==1?vLocal.z:0.;
        float tip=code==1?uv.x:.0;
        float side=code==1?uv.y:.0;
        float pos=uv.y*4.74+abs(uv.x-.22)*.92;
        float thread=threads(pos);
        float grain=smoothNoise(vec2(uv.x*2.7,uv.y*14.-uv.x*2.)+seed);
        if(code==1){
            float sdf=abs(side)+.14*pow(max(0.,uv.x),5.);
            float bias=.082*threads(uv.y*5.7+uv.x*.19);
            if(sdf>1.066+bias||tip>1.0-.12*grain*grain)discard;
        }
        c=bodyColor(p,seed,tip,side);
        float spine=1.-smoothstep(.012,.119,abs(side));
        float b=.862+.112*tip+.079*grain+.071*seed+.082*thread-.055*abs(side);
        if(code==0)b=.839;
        c*=b;
        c+=vec3(.014,.019,.027)*spine*tip;
        float eye=length((p.xy-vec2(31.43,7.66))/vec2(4.35,3.68));
        c*=.858+.142*smoothstep(.91,1.48,eye);
        float sideShade=smoothstep(7.,15.,abs(p.z))*slope(16.,-8.,p.x)*slope(13.,6.,p.y);
        ao-=.24*sideShade;
        speck=.046*spec;
    }else if(code==2){
        float seam=sin(uv.y);
        float highlight=gauss((uv.y-.63)*12.);
        float thread=threads(uv.y*7.+.12*sin(uv.x*9.));
        c=mix(vec3(.019,.032,.051),vec3(.099,.159,.246),.43+.42*seam);
        c+=vec3(.021,.069,.128)*highlight+.009*thread;
        c*=.57+.43*smoothstep(.02,.19,seam);
        c*=1.-.51*smoothstep(.92,1.,uv.x);
        speck=.205*spec;
    }else if(code==3){
        c=vec3(.099,.054,.014)*(.76+.22*key);
        c+=.129*fr;
    }else if(code==4){
        vec2 u=vLocal.xy;
        float r=length(u);
        float a=atan(u.y,u.x);
        vec3 color=vec3(.014,.014,.017);
        vec3 iris=mix(vec3(.092,.042,.013),vec3(.247,.103,.015),.36+.44*cos(a-1.2));
        color=mix(color,iris,smoothstep(.67,.70,r));
        color+=vec3(.032,.026,.004)*threads(a*15.3)*smoothstep(.54,.75,r);
        color*=1.-.71*smoothstep(.84,.97,r);
        vec2 q=u+vec2(.13,-.31);
        vec3 ref=vec3(.086,.126,.184)*gauss(length(q)*1.84);
        ref+=vec3(.13,.21,.31)*gauss((r-.891)*21.)*smoothstep(-.3,.52,u.y);
        ref+=vec3(.036,.073,.098)*gauss((q.y+.73)*14.4)*gauss(q.x*1.91);
        ref+=.93*oval(u,vec2(.31,.41),vec2(.112,.107));
        ref+=.49*oval(u,vec2(.078,.452),vec2(.052,.059));
        ref+=.172*oval(u,vec2(-.52,-.65),vec2(.072,.048));
        c=color+ref;
        speck=.13*spec;
    }else if(code==5)c=BLACK;
    else if(code==7){
        c=mix(ORANGE,GOLD,key*.63)+.048*fr;
        ao=.78;
    }else if(code==11){
        float grain=smoothNoise(vec2(vOrig.x*1.7,vOrig.z*1.83));
        float shade=.52+.26*cos(vOrig.x*1.75+vOrig.z*.70)*.55+.28*grain;
        c=mix(IRIS,BLUE,shade);
        if(sin(uv.y)<-.01)c=mix(GOLD,FLAX,.36);
        c+=.04*grain;
    }else if(code==17){
        float seed=vLocal.z;
        float u=uv.x,w=uv.y;
        float f=smoothNoise(vec2(u*6.,w*11.-u*1.04)+seed);
        if(u>.916+.088*f)discard;
        float tip=smoothstep(.31,.91,u);
        float edge=smoothstep(.46,1.02,abs(w));
        float barbs=threads(w*7.9+u*1.4);
        c=mix(IRIS,BLUE,sat(.47+.28*seed+.36*f));
        c+=vec3(.01,.36,.33)*tip*(1.-edge)*(.58+.42*seed);
        if(vExtra<0.)c=mix(GOLD,FLAX,sat(.19+.11*seed+.43*tip));
        c*=.84+.13*tip+.083*f+.073*barbs-.14*edge;
        ao=.83+.17*tip;
    }else{
        float u=uv.x,w=uv.y,idx=vLocal.z;
        float side=abs(w);
        float root=smoothstep(.18,.94,u);
        float ridge=sq(max(0.,1.-side));
        float under=vNorm.y<0.?1.:0.;
        if(code>=10){
            float nV=dot(N,V);
            if(nV<0.){N=-N;key=sat(dot(N,L));rim=sat(dot(N,B));fill=sat(dot(N,normalize(vec3(-.59,-.34,.77))));}
            under=nV<0.?1.:0.;
        }
        float seed=noise(vec2(idx,vExtra+17.));
        float freq=code==6?73.:(code==10?102.:36.);
        float thread=threads((u-.102*side-.023*w*w)*freq+.53*sin(u*8.13));
        float fine=smoothNoise(vec2(u*freq*.68,2.4*w)+idx);
        float notch=smoothNoise(vec2(idx*17.,u*52.));
        float opacity=.963+.033*thread-.109*notch*smoothstep(.811,1.,side);
        if(side>opacity)discard;
        float edge=smoothstep(.70,1.,side);
        float gleam=pow(sat(dot(normalize(N+vec3(-.24,w*.17,.08)),H)),12.);
        if(code==6){
            c=mix(SAPPHIRE,AZURE,.39+.47*ridge+.23*seed);
            c=mix(c,IRIS,.84*edge+.23*u);
        }else if(code==10){
            vec3 indigo=mix(vec3(.022,.069,.133),vec3(.185,.273,.355),ridge*.75+.18*seed+.18*root);
            float flash=.52*gauss((w-.40)*2.1)+.09*u;
            c=mix(indigo,BLUE,flash*.72);
            c+=vec3(.047,.128,.176)*gleam;
            c*=1.-.54*edge-.10*root;
            c+=vec3(.041,.125,.253)*(1.-root);
            vec3 belly=mix(vec3(.595,.542,.461),vec3(.40,.48,.56),u);
            c=mix(c,belly,.84*under*(1.-edge*.48));
        }else if(code==16){
            c=mix(GOLD,FLAX,.14+.59*root+.18*seed);
            c*=1.-.18*edge;
        }else{
            float spots=smoothstep(.73,.93,u)*gauss((w-.13)*1.98);
            float t=.18+.116*(float(code)-12.)+.29*ridge+.08*seed;
            c=mix(IRIS,BLUE,sat(t));
            c+=vec3(.006,.17,.28)*root;
            c=mix(c,MINT,sat(spots*(.73+.39*seed)));
            c+=vec3(.041,.116,.147)*gleam;
            c*=1.-.32*edge;
        }
        float shaft=1.-smoothstep(.006,.051,side);
        float seam=gauss((side-.062)*28.);
        c*=.818+.158*root+.091*fine+.107*thread-.122*shaft;
        c+=vec3(.095,.106,.133)*seam*root;
        c+=vec3(.028,.073,.098)*fr;
        ao=.884+.116*root;
    }
    float shade=wingShadow(vBase,key);
    key*=1.-.73*shade;
    ao*=1.-.047*shade;
    speck*=1.-.62*shade;
    float light=.667+.337*key+.107*fill+.108*rim+.067*max(0.,N.y);
    vec3 specColor=vec3(.82,.93,1.)*speck;
    c=c*light*ao+specColor;
    c+=vec3(.143,.208,.261)*rim*fr;
    c+=(lineNoise*.0042);
    outColor=vec4(clamp(c,0.,1.),1.);
}
