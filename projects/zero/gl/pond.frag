// Distant peltate leaves in shallow focus. The stem joins the middle,
// ridges fork from that join and the undulating rim rolls toward the sky.
vec3 leaf(vec3 under,vec2 p,vec2 pivot,vec2 span,float a,float seed,float blur,float time){
    vec2 s=turn(a)*(p-pivot);
    s/=span;
    float phi=atan(s.y,s.x);
    float depth=length(s);
    float wav=.058*sin(phi*5.+seed+time*.28)+.023*sin(phi*12.+seed)+.014*cos(phi*7.);
    float d=depth*(1.+wav);
    float alpha=1.-smoothstep(1.-blur,1.+blur,d);
    if(alpha<.0001)return under;
    float fold=cos(phi*11.+seed+.41*(1.-d)*sin(phi*4.));
    float ribAmount=pow(sat(.5+.5*fold),4.)*.14;
    float ref=pow(abs(s.y*.35+s.x*.53),2.);
    float edge=smoothstep(.639,.99,d);
    float n=fog2(s*5.+seed);
    float rain=fog2(s*13.+seed);
    float towardLight=sat(-s.x*.31+s.y*.38+.48);
    vec3 core=vec3(.019,.066,.049);
    vec3 mint=vec3(.091,.256,.153);
    vec3 c=mix(core,mint,.32*towardLight+.68*edge);
    c*=.738+.451*towardLight+.109*n+.071*rain;
    c+=vec3(.067,.153,.099)*ribAmount*smoothstep(.168,.59,d);
    c*=.83+(.16*cos(phi*3.+seed)+.068*sin(5.*phi))*smoothstep(.06,.81,d);
    c+=vec3(.006,.013,.003)*ref;
    c*=.104+.404*fract(seed*.729);
    c+=vec3(.033,.055,.022)*exp(-45.*sq(d-.94))*towardLight;
    c+=vec3(.011,.026,.015)*pow(sat(1.-d),3.);
    float curl=smoothstep(.29,.98,d)*(.5+.5*cos(phi*7.+seed+d*.74));
    c+=vec3(.008,.025,.014)*curl*towardLight;
    return mix(under,c,alpha);
}

vec3 pondColor(vec2 uv){
    vec2 q=uv-.5;
    q.x*=lens.w;
    float tt=pose.w;
    float yaw=pose.y;
    float level=sin(pose.z)-.48;
    // The distant shore falls out of view as the lens descends into
    // the flower. This motion is slower than the specimen's orbit.
    vec2 p=q*pow(lens.x/1.26,.54)+vec2(.058*sin(yaw),-.175*level);
    float waterline=-.068+.08*p.x;
    vec2 trail=vec2(p.x*3.,p.y*39.+.16*sin(p.x*28.-tt*1.03))+.23*vec2(sin(tt*.62),cos(tt*.37));
    float wet=fog2(trail+2.7*fog2(trail*.418));
    float moving=fog2(p*vec2(4.,2.)+.05*vec2(sin(tt*.27),cos(tt*.58)));
    vec3 low=vec3(.0026,.0102,.0097);
    vec3 high=vec3(.019,.082,.056);
    vec3 c=mix(low,high,sat(.29+.94*p.y+.19*moving));
    float distance=length((p-vec2(-.3,.24))*vec2(.73,1.3));
    c+=vec3(.081,.154,.11)*exp(-6.48*distance*distance)*(.51+.84*moving);
    c+=(vec3(.011,.022,.013)*wet)*sat(.55-2.*p.y);
    // Folded discs of foliage farther down the pond.
    c=leaf(c,p,vec2(.714,.345),vec2(.279,.449),-.79,9.,.311,tt);
    c=leaf(c,p,vec2(-.657,.37),vec2(.298,.565),.531,7.3,.241,tt);
    c=leaf(c,p,vec2(-.475,-.324),vec2(.326,.155),-.21,14.4,.193,tt);
    c=leaf(c,p,vec2(.451,-.263),vec2(.354,.174),.191,3.8,.222,tt);
    c=leaf(c,p,vec2(.752,-.22),vec2(.347,.259),.42,3.,.249,tt);
    c=leaf(c,p,vec2(-.75,-.16),vec2(.399,.257),-.376,2.1,.232,tt);
    c=leaf(c,p,vec2(.356,-.58),vec2(.612,.317),.185,19.,.18,tt);
    c=leaf(c,p,vec2(-.47,-.666),vec2(.49,.311),-.02,15.2,.246,tt);
    float haze=exp(-19.*sq(p.y-.34)-2.4*sq(p.x+.44));
    c+=vec3(.026,.062,.047)*haze*(.63+.38*moving);
    float near=exp(-38.*sq(p.y-waterline))*smoothstep(-.40,-.06,p.y);
    near*=exp(-1.6*sq(p.x+.54));
    c+=vec3(.008,.026,.017)*near*(.3+.64*wet);
    float shine=smoothstep(.53,1.09,wet);
    c+=vec3(.035,.089,.059)*near*shine;
    float highLight=pow(sat(wet),6.)*sat(near);
    c+=vec3(.044,.076,.056)*highLight;
    float lightwell=exp(-19.*sq(p.y-.38)-8.*sq(p.x+.51));
    c+=vec3(.033,.073,.042)*lightwell*(.54+.46*moving);
    // Scattered, very soft reflected sunlight among the leaves.
    for(int k=0;k<16;k++){
        float i=float(k);
        float b=h1(i+1.9);
        vec2 point=vec2(h1(i+2.5)*1.6-.81,.56*h1(i+2.4)-.11);
        point+=vec2(.013*sin(tt*.26+i),.016*cos(.5*i+tt*.31));
        float r=.009+.039*sq(b);
        float eye=length(point-p)/r;
        float lensDisk=1.-smoothstep(.54,1.31,eye);
        lensDisk+=.239*exp(-19.*sq(eye-.91));
        c+=vec3(.106,.151,.093)*lensDisk*(.057+.33*b)*(.7+.3*sin(tt*.94+i));
    }
    float shade=exp(-1.85*(.7*q.x*q.x+q.y*q.y));
    shade*=.47+.53*smoothstep(-.55,-.25,q.y);
    c*=.21+.846*shade;
    c+=vec3(.0019,.0042,.0027);
    c*=vec3(.926,.988,.911);
    // Falloff above the brightest reflected leaves keeps the white
    // lettering separated from the pond during the viewport change.
    float incoming=dot(c,vec3(.2126,.7152,.0722));
    c*=1.-.171*smoothstep(.226,.425,q.y)*smoothstep(.049,.135,incoming);
    c=mix(vec3(.941,.955,.934),c,smoothstep(.18,.84,reveal.x));
    return c;
}
