/* The aperture at the left of the o is the same point used for the first
   dive. Pull back until the shutters are too fine to pick out by eye. */
uniform float cadence;
vec2 projected(vec2 q,float phase,float dir,float roll,float turns){
    vec2 p=rotate(q,phase*phase*turns*dir);
    p/=1.+phase*roll*.4;
    p.x-=phase*dir*440.;
    p.y-=phase*dir*(594.+sin(phase*4.)*102.);
    p.y+=phase*phase*roll*p.x*.67;
    p.x+=phase*phase*roll*p.y*.31;
    return p;
}
float leaves(vec2 q,float dir,float offset,float spread,float lens,float twist,float roll){
    float aa=.81*1920./size.x/lens;
    float density=0.;
    const int steps=27;
    for(int i=steps;i>=0;i--){
        float k=float(i);
        float u=k/float(steps);
        float z=u*(.68+u*.36);
        float depth=spread*(z+offset);
        vec2 p=projected(q,depth,dir,roll,twist);
        float d=letter(p);
        float opacity=soft(-aa,aa,d);
        float amount=pow(sat(1.-u),.55);
        float light=sin(7.*u-spread*3.+.84*sin(4.62*time))*.28+.73;
        float edge=line(d,1.3,aa);
        float glow=.19*exp(-abs(d)*.085);
        float w=amount*(.22+.78*light);
        float shine=mix(.56,1.,exp(-abs(d)*.05));
        float near=i==0?1.:0.;
        float strength=mix(w,1.,near);
        density=mix(density,shine*(.5+.5*edge)*w,opacity);
        density+=edge*.14*w+glow*.38*strength;
        if(i==0)density=mix(density,1.,opacity);
    }
    return sat(density);
}
void main(){
    float t=time;
    float aa=.84*1920./size.x;
    vec2 q=paper();
    float arrive=ease(46.64,48.091,t);
    float punch=pulse(48.033,.207,t);
    float start=ease(47.837,48.701,t);
    float stop=ease(51.146,52.763,t);
    float inPlace=soft(47.872,48.236,t)*soft(52.689,52.16,t);
    if(cadence>.5){
        start=ease(47.635,48.575,t);
        stop=ease(51.247,53.991,t);
        inPlace=soft(47.704,48.206,t)*soft(54.055,53.634,t);
    }
    float spread=(start-stop)*(.85+.062*sin(4.36*t)+.113*pulse(48.58,.34,t));
    float lens=exp(mix(log(24.),log(.964),arrive))*(1.-.058*punch+.052*start);
    lens*=1.-.051*soft(51.75,54.2,t);
    vec2 anchor=vec2(126.,-24.)*(1.-ease(47.265,47.958,t));
    float tilt=sin((t-47.83)*3.11)*.047*inPlace;
    vec2 p=rotate(q,tilt)/lens+anchor;
    float d=letter(p);
    vec3 pigment=gold;
    if(t<47.913){
        float px=aa/max(.1,lens);
        vec3 cells=apertureMatch((p.x-126.)*lens,lens/24.,aa);
        pigment=mix(cells,gold,soft(6.6,2.1,lens));
    }
    vec3 col=mix(ink,pigment,soft(-aa/lens,aa/lens,d));
    if(inPlace>.0){
        float twist=1.03+.292*sin(2.31*t+.3);
        float roll=.72+.242*cos(2.121*t);
        p.y+=p.x*.02*(cadence>.5?soft(.0,.14,spread):1.);
        float offset=.013+.0027*sin(6.51*t);
        float shift=0.;
        if(cadence>1.5){
            // A final flute answer before the two colors lock into one.
            shift=.071*pulse(52.582,.614,t);
        }
        float r=offset+shift;
        float g=offset+shift*(1.+.466*sin((t-52.712)*6.21));
        vec2 a=vec2(leaves(p,-1.,r,spread,lens,twist,roll),leaves(p,1.,g,spread,lens,twist,roll));
        col=mix(col,screen(a),inPlace);
    }
    expose(col);
}

