/* At the click we look through the three facets of the real icon. In this
   optical insert only, the folds are dark, the graph carries the light. */
uniform float negative;
vec3 electrode(float k){
    return k<.5?red:k<1.5?green:blue;
}
vec3 apertureRoom(vec3 base,vec2 q,vec2 a,vec2 b,float az,float bz,float t){
    float on=ease(16.731,17.503,t);
    float off=ease(18.121,19.273,t);
    float turn=pi*(on-off);
    float near=sin(turn);
    vec2 shift=mix(mix(a,vec2(0.),on),b,off);
    float sizeX=mix(mix(az,962.,on),bz,off);
    float zoom=mix(mix(az,867.,on),bz,off);
    float roll=sin(1.38*turn+.4)*near;
    vec2 p=rotate(q-shift,.88*roll)/vec2(sizeX,zoom);
    float j=clamp(floor(p.x+1.5),0.,2.);
    float x=p.x+1.-j;
    float dy=.31*(2.*mod(j,2.)-1.);
    float y=p.y-x*dy;
    float seam=max(abs(y)-1.39,abs(p.x)-1.5);
    float aa=.84*(1920./size.x)/zoom;
    float lift=ease(16.727,16.851,t)*ease(19.273,19.194,t);
    float iris=soft(aa,-aa,seam)*lift;
    vec3 channel=electrode(j);
    vec3 shade=ink+.006*near+.025*(.8-.4*x)*channel;
    vec3 light=channel*exp(-abs(seam)*36.)+.81*line(seam,.011,aa);
    vec3 print=shade+.22*light;
    return mix(base,print,iris);
}
vec3 blackfold(vec3 color,vec2 q,vec2 shot,float zoom,float t){
    if(t<16.695 || t>19.381)return color;
    vec2 a=(vec2(1025.486,520.)-shot)*zoom;
    vec2 b=(vec2(1281.,560.)-shot)*zoom;
    float za=zoom*15.3*1.35*.25;
    float zb=zoom*20.5*.25;
    float flight=sat((t-16.76)/2.62);
    float turn=pi*flight;
    color=apertureRoom(color,q,a,b,za,zb,t);
    vec3 purple=vec3(.569,.184,.91);
    vec3 arc=vec3(.715,.472,1.);
    vec3 steel=vec3(.119,.135,.18);
    float hero=soft(16.826,17.176,t)*soft(19.066,18.678,t);
    float closeup=step(1.5,negative);
    float rise=soft(16.701,16.828,t)*soft(19.363,19.147,t);
    int layers=closeup>.5?9:13;
    for(int it=layers;it>=0;it--){
        float n=float(it)/float(layers);
        float delay=n*.196;
        float on=ease(16.734+delay,17.81+delay,t);
        float off=ease(17.998+delay,19.18+delay,t);
        float height=sat(on-off);
        float visible=it==0?1.:soft(.075,.4,height);
        if(visible<=0.)continue;
        float front=it==0?1.:0.;
        float theta=turn-n*.305;
        float tilt=height*(.84*sin(theta*2.)+.07*cos(theta*5.));
        float depth=height*(.21+.865*cos(theta*3.));
        float spin=height*(1.106*cos(theta+.31)+n*.73);
        float reach=mix(367.,794.,closeup)+sin(theta*3.)*mix(63.,145.,closeup);
        float scale=mix(mix(za,zb,off),reach,pow(height,1.66));
        scale*=1.-n*.26*height;
        vec2 pivot=mix(mix(a,vec2(52.,-36.),on),b,off);
        pivot+=n*height*vec2(444.*sin(4.7*theta),-728.*cos(3.*theta+.47));
        vec2 p=rotate(q-pivot,spin)/scale;
        float aa=.82*(1920./size.x)/scale;
        if(abs(p.x)>2.6 || abs(p.y)>4.4)continue;
        vec3 h0=foldEdge(0.,depth,tilt,height);
        vec3 h1=foldEdge(1.,depth,tilt,height);
        vec3 h2=foldEdge(2.,depth,tilt,height);
        vec3 h3=foldEdge(3.,depth,tilt,height);
        float j=p.x<h1.x?0.:p.x<h2.x?1.:2.;
        vec3 l=j==0.?h0:j==1.?h1:h2;
        vec3 r=j==0.?h1:j==1.?h2:h3;
        float tx=(p.x-l.x)/(r.x-l.x);
        vec3 mid=mix(l,r,tx);
        float dy=abs(p.y-mid.y)-mid.z;
        float dx=max(h0.x-p.x,p.x-h3.x);
        float d=max(dx,dy);
        float crease=min(abs(p.x-h1.x),abs(p.x-h2.x));
        float darkStrip=exp(-abs(crease)*4.7);
        float rim=mix(.15,mix(.014,.007,closeup),hero);
        float distance=min(crease,abs(d));
        float border=soft(aa,-aa,distance-rim);
        float outline=soft(aa,-aa,d-rim);
        float shine=exp(-abs(distance)*15.9);
        float shadow=exp(-max(0.,d)*11.)*.24*height;
        vec3 parent=electrode(j);
        float rake=sat(.71-.32*depth*(2.*mod(j,2.)-1.)+.24*tx);
        vec3 dye=electrode(mod(float(it),3.));
        vec3 stem=mix(dye*.27,dye,1.-.63*n);
        stem=mix(stem,arc,front);
        vec3 plane=(ink+steel*.28+parent*.041)*(.71+.69*rake);
        plane=mix(plane*.84+dye*.275,plane,front);
        plane*=1.-.385*darkStrip;
        plane+=.134*shine*stem;
        vec3 tone=mix(vec3(1),plane,hero);
        float m=sat((p.x-h0.x)/(h3.x-h0.x));
        float y=(p.y-mid.y)/mid.z;
        // Splitting the light on the surface casts a very narrow wash on
        // each fold. The three short strips reuse the opening apertures.
        vec3 split=vec3(0.);
        float halo=0.;
        for(int i=0;i<3;i++){
            float z=float(i)-1.;
            float bend=ease(.214,.741,m);
            float stripe=y-z*.609*bend;
            float end=.809+.049*z;
            float path=mix(8.,abs(stripe)-.0095,soft(end,end-.003,m));
            path=max(path,.129-m);
            vec2 cell=vec2((m-end)*2.1,stripe);
            float head=rectDist(cell,vec2(.058,.155),.046);
            float sdf=min(path,head);
            float route=soft(17.117+.94*m+.059*z,17.312+.94*m+.059*z,t);
            route*=soft(18.061+.688*m+.019*z,17.904+.688*m+.019*z,t);
            float sharp=soft(aa*.77,-aa*.77,sdf);
            float glow=.34*exp(-abs(sdf)*16.);
            float fuse=route*(sharp+glow*.84);
            split[i]=fuse;
            halo+=glow*route;
        }
        float launch=length(vec2((m-.129)*2.1,y))-.074;
        float core=soft(aa,-aa,launch);
        float pulse=soft(17.051,17.379,t)*soft(18.32,18.017,t);
        vec3 path=split.r*red+split.g*green+split.b*blue;
        path+=vec3(core+.471*exp(-abs(launch)*23.))*pulse;
        float light=dot(split,vec3(.333));
        tone+=hero*front*(path+vec3(.069*halo));
        float edgeFlash=pulse*line(tx-.5,.04,.32);
        vec3 edge=mix(purple,stem+.106*rake,hero);
        tone=mix(tone,edge,border);
        vec3 edgeLight=.091*hero*shine*stem;
        color=color*(1.-shadow)+edgeLight;
        color=mix(color,tone,outline*visible*rise);
    }
    return color;
}

