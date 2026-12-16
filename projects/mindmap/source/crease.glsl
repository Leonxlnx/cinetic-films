/* The three leaves of the actual purple folded-map icon expand as one
   accordion. Four shared projected hinge positions keep adjacent edges joined. */
vec3 foldEdge(float i,float depth,float tilt,float amt){
    float high=mod(i,2.)-.5;
    float x=i-1.5;
    float z=high*depth+x*tilt;
    float y=-high*.312+z*.66;
    float w=1./max(.56,1.-z*.081*amt);
    return vec3(x*w,y*w,1.39*w);
}
vec3 folds(vec3 color,vec2 q,vec2 shot,float zoom,float t){
    if(t<16.44 || t>19.47)return color;
    float up=ease(16.73,17.844,t);
    float down=ease(17.91,19.37,t);
    float power=up-down;
    float flight=sat((t-16.76)/2.62);
    float turn=pi*flight;
    vec2 start=(vec2(1025.486,520.)-shot)*zoom;
    vec2 end=(vec2(1281.,560.)-shot)*zoom;
    float raw0=zoom*15.3*1.35*.25;
    float raw1=zoom*20.5*.25;
    vec3 purple=vec3(.569,.184,.91);
    vec3 violet=vec3(.298,.038,.714);
    vec3 bluegray=vec3(.797,.853,.994);
    vec3 mint=vec3(.619,.956,.845);
    vec3 sand=vec3(.91,.853,1.);
    for(int it=12;it>=0;it--){
        float n=float(it)/12.;
        float delay=n*.225;
        float a=ease(16.72+delay,17.807+delay,t);
        float b=ease(17.804+delay,19.112+delay,t);
        float grow=sat(a-b);
        float reveal=it==0?1.:soft(.075,.4,grow);
        if(reveal<.001)continue;
        float theta=turn-n*.36;
        float tilt=grow*.89*sin(theta*2.);
        float depth=grow*(.13+.85*cos(theta*3.));
        float angle=grow*(1.106*cos(theta+.31)+n*.65);
        float scale=mix(mix(raw0,raw1,b),780.+sin(theta*3.)*142.,grow*grow);
        scale*=1.-n*.22*grow;
        vec2 pivot=mix(mix(start,vec2(114.,-52.),a),end,b);
        pivot+=n*grow*vec2(460.*sin(4.7*theta),-724.*cos(3.*theta+.47));
        vec2 p=rotate(q-pivot,angle)/scale;
        float aa=1.1*(1920./size.x)/scale;
        if(abs(p.x)>2.6 || abs(p.y)>5.)continue;
        vec3 h0=foldEdge(0.,depth,tilt,grow);
        vec3 h1=foldEdge(1.,depth,tilt,grow);
        vec3 h2=foldEdge(2.,depth,tilt,grow);
        vec3 h3=foldEdge(3.,depth,tilt,grow);
        float j=p.x<h1.x?0.:p.x<h2.x?1.:2.;
        vec3 l=j==0.?h0:j==1.?h1:h2;
        vec3 r=j==0.?h1:j==1.?h2:h3;
        float tx=(p.x-l.x)/(r.x-l.x);
        vec3 mid=mix(l,r,tx);
        float dy=abs(p.y-mid.y)-mid.z;
        float dx=max(h0.x-p.x,p.x-h3.x);
        float d=max(dx,dy);
        float crease=min(abs(p.x-h1.x),abs(p.x-h2.x));
        float outline=mix(.15,.021,grow);
        float outside=soft(aa,-aa,d-outline);
        float internal=1.-soft(-aa,aa,d);
        vec3 base=j==0.?sand:j==1.?bluegray:mint;
        float glare=sat(.87-.36*depth*(2.*mod(j,2.)-1.)+.15*tx);
        float shade=exp(-abs(crease)*6.)*.205;
        base*=.81+.22*glare-shade;
        vec3 tone=it==0?mix(vec3(1),base,grow):mix(violet,purple,.63*n);
        float border=soft(aa,-aa,min(crease,abs(d))-outline);
        vec3 edge=it==0?mix(purple,violet,grow):mix(sand,mint,n);
        float m=sat((p.x-h0.x)/(h3.x-h0.x));
        float y=(p.y-mid.y)/mid.z;
        float path=100.;
        for(int i=0;i<3;i++){
            float z=float(i)-1.;
            float rung=z*.64*ease(.24,.75,m);
            float stripe=abs(y-rung);
            float nX=.79+z*.072;
            float circle=length(vec2((m-nX)*2.1,y-rung));
            float cut=soft(nX+.003,nX,m);
            float rope=mix(8.,stripe-.012,cut);
            float ring=circle-.086;
            path=min(path,min(rope,ring));
        }
        path=min(path,length(vec2((m-.142)*2.1,y))-.086);
        float walk=soft(a*1.6-.01,a*1.6-.18,m)*soft(b*1.9-.04,b*1.9+.08,m);
        vec3 wires=it==0?mix(violet,vec3(.308,.225,.848),m):vec3(1.);
        tone=mix(tone,wires,walk*soft(aa,-aa,path)*grow);
        tone=mix(tone,edge,border);
        float shadow=exp(-max(0.,d)*11.)*.19*grow;
        color*=1.-shadow;
        color=mix(color,tone,outside*reveal*soft(16.48,16.757,t)*soft(19.47,19.18,t));
    }
    return color;
}

