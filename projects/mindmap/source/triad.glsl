/* Abstract macro only. The hinge passes through solid ink. Three pairs of
   subpixel strips follow the actual map splines until the UI takes over. */
uniform float twist;
uniform float unfold;
uniform float fan;
uniform vec2 lens;
uniform vec2 camera;
uniform float design;
uniform float panorama;
uniform float splay;
const float span=229.304;
const float first=627.696;
vec3 gamut(vec3 c){
    // Luminous primaries with separate 709 print colors for each overlap.
    vec3 same=min(c,c.yzx);
    float white=min(same.r,c.b);
    vec3 p=c-max(same,same.zxy);
    vec3 m=same-vec3(white);
    return ink*(1.-max(max(c.r,c.g),c.b))+
       p.r*red+p.g*green+p.b*blue+
       m.r*gold+m.g*vec3(.075,.93,.966)+m.b*vec3(.953,.164,.875)+
       white*vec3(.998,.987,.966);
}
vec3 silk(vec2 q,float t,float z,float cx,vec3 under,vec2 raw){
    if(t<27.68 || t>30.712)return under;
    // The ink under the arrow grows outward, leading each primary by one
    // subpixel. The next stroke sweeps a white page from left to right.
    float fade=ease(27.69,28.185,t);
    // The camera is accelerating down the branch as the iris opens. Its
    // source travels more than a frame-width. Cover the far corner even
    // when the original arrow is already well out of shot on the left.
    float retreat=abs((cx-612.696)*z);
    float gate=mix(1.37*z,length(vec2(960.+retreat,540.))+7.*z+52.,fade);
    float border=chevron(raw-vec2(612.696,0.),-1.)*z-gate;
    float aa=.84*1920./size.x;
    float close=panorama<.5?ease(29.72,30.70,t):ease(29.996,30.709,t);
    float after=soft(q.x+243.,q.x-243.,-1240.+2520.*close);
    float iris=soft(aa,-aa,border)*after;
    if(iris<=0.)return under;
    vec2 v=rotate(q,lens.x);
    float depth=1.+lens.y*v.x/960.;
    vec2 p=v/(depth*z);
    p.y*=1.+1.06*splay;
    float a=aa/(z*depth);
    float x=(p.x+cx-first)/span;
    float u=sat(x);
    float bend=u*u*(3.-2.*u);
    float advance=mix(.53,1.,ease(27.81,29.21,t));
    float sweep=soft(.0,.09,u)*soft(1.,.81,u)*soft(advance,advance-.05,u);
    vec3 band=vec3(0.);
    float beam=0.;
    for(int j=0;j<3;j++){
        float k=float(j);
        float h=119.*(k-1.);
        float slope=h*6.*u*(1.-u)/span;
        float d=(p.y-h*bend)*inversesqrt(1.+slope*slope);
        float wave=(x-.13)*12.7-twist*.49+k*.461;
        float flare=sweep*unfold;
        float gap=119.*bend*inversesqrt(1.+.3969*slope*slope);
        float gauge=min((.81+.41*gap)/(1.+flare*(6.78+fan*10.15)),1.);
        for(int i=0;i<2;i++){
            int channel=(j+i)%3;
            float hand=2.*float(i)-1.;
            float phase=cos(wave);
            float hScale=flare*gauge;
            float height=.78+hScale*(3.52+fan*5.61)*(.08+.92*sqrt(phase*phase+.046));
            float y=hand*hScale*(2.+fan*4.6)*sin(wave);
            float stripe=d-y;
            float normal=clamp(stripe/height,-1.,1.);
            float angle=hand*phase;
            float dist=abs(stripe)-height;
            float mesh=.77+.13*normal+.13*angle;
            float lineWidth=.257;
            float detail=0.;
            float cellLight=0.;
            float cellEdge=0.;
            if(design<.5 || design>2.5){
                // Both colors turn around the same 31 axes as the later
                // duet. Separate axes make a pair of receding hairlines
                // that disappear at phone width. Pair the cut instead.
                float pitch=design>2.5?38.:31.;
                float shaft=clamp(d/(height+abs(y)),-1.,1.);
                float slot=fract((x+.012*shaft*sin(wave))*pitch)-.5;
                float period=span/pitch;
                float projected=period*z*depth;
                float clearance=.436-.029*soft(55.,20.,projected);
                float notch=(abs(slot)-clearance)*period;
                float radius=min(.89,min(.64*height,.17*period));
                vec2 rim=vec2(notch,dist)+radius;
                float sd=min(max(rim.x,rim.y),0.)+length(max(rim,vec2(0.)))-radius;
                float mask=soft(.11,.47,hScale)*soft(16.,32.,projected);
                float body=soft(a,-a,sd);
                cellEdge=soft(a,-a,abs(sd)-.071);
                float lip=exp(-abs(sd)*3.3);
                float glint=.098*exp(-pow(abs((slot+.367)/.078),2.));
                mesh=.804+.186*angle+.051*normal;
                cellLight=body*(mesh+glint)+cellEdge*.11+lip*(.066+.122*max(0.,angle));
                detail=mask;
                lineWidth=.112;
            }else if(design>1.5){
                float pitch=48.;
                float lf=fract((x+.014*normal*sin(wave))*pitch);
                float notch=(abs(lf-.5)-.452)*span/pitch;
                float beveled=max(dist,notch)+clamp(.29+min(notch,dist),0.,.29)*.65;
                float mask=soft(.32,.68,hScale)*soft(.45,.17,a);
                dist=mix(dist,beveled,mask);
                mesh=.804+.186*angle+.051*normal;
                lineWidth=.112;
            }else{
                float depth2=height*.077;
                float ring=cos((.5+.5*normal+angle*.048)*2.*pi*10.);
                mesh+=.135*ring*soft(.39,.066,a)*soft(.14,.46,depth2);
            }
            float surface=soft(a,-a,dist);
            float edge=soft(a,-a,abs(dist)-lineWidth);
            float glint=max(0.,angle)*exp(-abs(dist)*1.8);
            float glow=.156*exp(-abs(dist)*1.06);
            float spec=surface*mesh+edge*.25+glint*.33+glow*.63;
            spec=mix(spec,cellLight,detail);
            edge=mix(edge,cellEdge,detail);
            float exposure=sat(spec)*soft(-.014,.011,x)*soft(advance,advance-.03,x);
            band[channel]=max(band[channel],exposure);
            beam+=edge*.045*flare*angle;
        }
    }
    vec3 color=gamut(band)+vec3(beam);
    if(t>29.55 && panorama>1.5){
        // Only inside the black optical insert. The three overlaps
        // arrive at their own branches before the mint software nodes.
        for(int i=0;i<3;i++){
            float k=float(i);
            float hit=29.813+.139*k;
            float on=soft(hit-.261,hit+.031,t)*soft(30.615,30.261,t);
            float surge=pulse(hit,.149,t);
            vec3 tint=i==0?gold:i==1?vec3(.075,.93,.966):vec3(.953,.164,.875);
            vec2 uv=vec2((x-1.)*span-3.*on,p.y-119.*(k-1.));
            vec2 radii=on*vec2(5.96*(1.+.26*surge),20.42*(1.+.19*surge));
            float sd=rectDist(uv,radii,4.76*on);
            float edge=a*(1.+.53*splay);
            float body=soft(edge,-edge,sd);
            float glow=exp(-abs(sd)*.237)*(.169+.172*surge);
            color+=tint*glow*on;
            color=mix(color,tint+.028+.083*surge,body*on);
        }
    }
    return mix(under,color,iris);
}

