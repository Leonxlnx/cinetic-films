// Two photographic studies of a lotus blade. Both retain the petal's
// original width envelope, pigmentation, venation and material coordinates.
// The first unrolls about its midrib. The second isolates two free margins.
vec3 specimen(vec2 q,float id){
    float a=2.*q.x-1.,t=q.y;
    float phase=id*5.+.562*pose.w;
    float textureRipple=.0073*sin(a*7.+t*2.7+phase)*(.21+.63*abs(a));
    textureRipple+=.0045*cos(a*15.+t*5.+phase)*sq(a);
    textureRipple+=.0062*sin(17.*t+7.*a+phase)*sq(a*a);
    float shape=widthAt(t,7.+id);
    vec3 surface;
    if(exhibit.x<1.5){
        float release=exhibit.y;
        float len=2.88;
        float width=.923*shape;
        // The chord grows out of an arc. The unclasping edge trails the
        // centerline and the far tip makes its own smaller return.
        // Before the bud cut its base relaxes through the shoulder while
        // the tip keeps its curl. Keep transverse arc length unchanged.
        float shoulder=.545*ink.z*(1.-smoothstep(.376,.903,t));
        float k=.391+2.67*(1.-release-shoulder)*(.72+.38*t);
        float bend=width*a*k;
        float y=sin(bend)/k;
        float z=(1.-cos(bend))/k;
        z+=textureRipple*shape*1.94;
        z+=.055*sin(4.94*t-2.67*a+phase)*a*shape;
        float curl=.36+.66*release;
        float x=(t-.5)*len+.087*(t-.23)*a*shape;
        float roll=smoothstep(.72+.06*release,1.,t);
        x-=.107*roll*curl;
        z-=.267*roll*curl;
        z+=.154*sq(2.*t-1.)+.097*sin(TAU*t+.5)*(.61+.39*(1.-release));
        y+=.029*sin(TAU*t+phase)+.013*shape*sin(t*12.);
        vec2 face=turn(exhibit.z+.76*(.55-t)+.137*sq(a))*vec2(y,z);
        surface=vec3(x,face);
    }else{
        float side=id<.5?-1.:1.;
        float along=side*((t-.5)*6.92+exhibit.z);
        float rim=.039*sin(2.449*along+phase)-.077*along+.068*sq(along);
        rim+=.012*sin(6.7*along+id*4.)+.0038*sin(19.*along+id*3.);
        rim*=(.197+.803*smoothstep(.01,.536,exhibit.y))*(1.-smoothstep(.72,1.58,exhibit.y));
        float width=1.89*shape;
        float travel=width*(a+1.);
        float arc=.461*travel;
        float x=along+.083*sin(3.6*t+.22*phase)*travel;
        float y=exhibit.y+rim+sin(arc)/.461;
        float z=.246*cos(arc*1.667+1.53)+.245*cos(1.134*along+.33*phase);
        z+=.124*sq(a)*sin(2.337*along+id);
        z+=.188*exp(-7.3*travel)*(.8+.41*cos(5.228*along+phase));
        z+=textureRipple*shape*2.36;
        z+=side*.273*(1.-smoothstep(.028,.417,exhibit.y));
        surface=vec3(x,side*y,z);
    }
    surface.xy=turn(exhibit.w)*surface.xy;
    return surface;
}

vec3 exhibitPoint(vec2 q,float id){
    if(organ==0)return specimen(q,id);
    float blade=exhibit.x<1.5?0.:mod(id,2.);
    float a=q.x*TAU,t=q.y*PI;
    float across=exhibit.x<1.5?.083+.817*h1(id+2.07):.009+.369*h1(id+2.07);
    // The central ink is readable beneath the thinner, clear strip.
    if(exhibit.x<1.5&&abs(across-.5)<.136)across=across<.5?across-.153:across+.177;
    vec2 uv=vec2(across,.136+.753*h1(id+14.37));
    float size=.0034+.024*pow(h1(id+2.7),3.);
    if(exhibit.x>1.5)size*=1.44;
    vec3 p=specimen(uv,blade);
    vec3 d=normalize(specimen(uv+vec2(.001,0.),blade)-p);
    vec3 v=normalize(specimen(uv+vec2(0.,.001),blade)-p);
    vec3 n=normalize(cross(d,v));
    if(n.z<0.)n=-n;
    return p+n*.47*size+(radial(a)*sin(t)+UP*cos(t))*size;
}
