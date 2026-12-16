in vec2 fiber;
uniform sampler2D code;
uniform vec4 tension;
uniform vec4 treatment;
in vec2 uv0;
in vec3 localN;
in vec3 place;
in vec4 state;
out vec4 outPixel;
float lookup(float r){return max(.0,log2(max(.36,r*size.x/1920.)));}
void main(){
    float open=tension.x;
    float twist=tension.y;
    float going=tension.z;
    float edge=tension.w;
    float j=state.x,dist=state.y,x=state.z;
    vec3 n=normalize(localN);
    n*=sign(n.z);
    if(fiber.x>1.5){
        float t=clamp(fiber.y,.0,1.);
        float sweep=tension.y;
        float pulse=bell((x+sweep*.86+.17*j)/.613);
        float slide=bell((x-.87*sweep-.43*j)/.65);
        float wide=bell((t-.21+.057*j)/.368);
        float band=bell((t-.274+.033*slide)/.099);
        float shaft=bell((t-.351+.074*pulse)/.103);
        float profile=wide*(.062+.069*pulse)+band*.19;
        vec3 dark=vec3(.039,.108,.423);
        vec3 light=vec3(.223,.517,.987);
        vec3 bright=vec3(.764,.955,1.);
        vec3 body=mix(dark,light,.04+.62*slide);
        vec3 mixLight=mix(body,bright,shaft*(.35+.63*pulse));
        float outPower=profile*(1.-smoothstep(.75,.981,t))*smoothstep(.671,.889,tension.x);
        outPixel=vec4(mixLight,outPower*0.96);
        return;
    }

    if(fiber.x>.5){
        if(tension.x<.0001)discard;
        float t=clamp(fiber.y,.0,1.);
        float sweep=tension.y;
        float across=smoothstep(.04,.96,t);
        float span=sin(x*2.7+.47*j+sweep*.89);
        vec2 st=vec2(uv0.x,.416666667);
        st+=vec2(.023*sin(pi*t+.43*x+.27*sweep)+.054*n.x,
            j*(.014+.053*t+.006*span));
        vec2 mid=st*vec2(textureSize(code,0));
        float blur=log2(max(length(dFdx(mid)),length(dFdy(mid)))+.28);
        vec3 printThrough=textureLod(code,st,max(1.81+.74*t,blur)).rgb;
        float ridged=bell((t-.36+.1*span)/.19);
        float line=bell((t-.132)/.051)+.64*bell((t-.837)/.048);
        float turn=bell((x+sweep*.79+.164*j+.162*t)/.32);
        float vein=bell((x-.48*sweep-.911*j+.25*t)/.172);
        float glimmer=bell((t-.23-.18*span)/.127);
        float plinth=bell((t-.82)/.238);
        float internal=1.-.527*plinth;
        vec3 ink=vec3(.036,.103,.621);
        vec3 white=vec3(.762,.913,.999);
        vec3 clear=vec3(.254,.538,.973);
        vec3 body=mix(ink,clear,.42+.37*span);
        vec3 crystal=printThrough*body*(.41+.34*ridged+.37*turn);
        crystal+=vec3(.033,.185,.59)*(.39*vein+.26*turn);
        crystal+=body*.164*glimmer;
        crystal*=internal;
        crystal=mix(crystal,vec3(.537,.754,1.)*(.46+.47*printThrough),0.34);
        crystal+=white*(line*.77*(.74+.36*turn)+.48*vein*glimmer);
        crystal+=white*(.18+.53*turn)*bell((t-.662+.18*span)/.11)*(.31+.49*turn);
        crystal+=vec3(.59,.81,1.)*turn*(.211+.37*glimmer);
        crystal+=vec3(.45,.71,1.)*(.06+.19*vein)*glimmer;
        outPixel=vec4(exposure(crystal),smoothstep(.0,.13,tension.x));
        return;
    }

    float delta=abs(dist-45.);
    float front=bell((x+twist*.5-.22*j)/.55);
    float blur=open*(1.36+.037*dist+1.36*abs(x)+2.73*(1.-front));
    blur+=going*(1.-bell((place.y+7.)/98.))*(5.32+8.*smoothstep(122.,561.,abs(place.y)));
    float lod=lookup(blur);
    vec2 ds=vec2(blur)/vec2(1920.,1080.);
    vec3 c;
    if(lod>.015){
        c=.3*textureLod(code,uv0,lod).rgb;
        vec2 s=vec2(.66,.09);
        for(int i=0;i<5;i++){
            c+=.14*textureLod(code,uv0+s*ds,lod).rgb;
            s=vec2(.30901699*s.x-.9510565*s.y,.9510565*s.x+.30901699*s.y);
        }
    }else c=texture(code,uv0).rgb;
    float taper=smoothstep(.15,.83,open);
    float glint=bell((x-.71*twist-.122*j)/.418);
    float trough=bell((x+1.24*twist+.23*j)/.336);
    float sheen=bell((n.y-.269*j)/.105);
    vec3 tint1=vec3(.142,.37,.897);
    vec3 ice=vec3(.698,.823,1.);
    vec3 room=mix(ice,tint1,.22+.44*trough+.12*sin(2.4*x+twist));
    room=mix(room,vec3(.73,.774,1.),sheen*.36);
    float rim=exp(-dist/22.);
    float silhouette=exp(-dist*.7);
    float impact=.28+.38*glint+.22*n.z;
    vec3 product=mix(c,c*room*.886,taper*(.48+.362*rim));
    product+=vec3(.112,.118,.238)*taper*(glint*impact+sheen*.51);
    product+=ice*(.086*rim+.191*silhouette)*taper;
    product=mix(product,vec3(.72,.832,1.),.19*rim*taper);
    float power=treatment.z;
    vec3 reflected=reflect(vec3(.0,.0,-1.),n);
    vec2 window=rot(reflected.xy,.075*j-.32*twist);
    float band=bell((window.y+.278*window.x-.115*j)/.191);
    float door=bell((window.x+.16*window.y-.171)/.089);
    float ledge=bell((window.y-.456*j-.15*window.x)/.049);
    float etch=bell((dist-2.85)/.57);
    float seam=bell((dist-7.11)/1.62);
    float slant=bell((x+.765*twist+.12*j)/.253);
    float slate=sat((.87-c.g)*1.571);
    float tint=smoothstep(.014,.54,state.w);
    vec3 line=mix(vec3(.08,.27,.87),vec3(.426,.774,1.),.41+.34*glint+.21*n.z);
    vec3 glass=product*vec3(.322,.531,.883)+line*.066;
    glass*=.65+.35*n.z;
    glass+=vec3(.137,.32,.61)*(.31*band+.36*door+.17*ledge);
    glass+=vec3(.466,.611,.994)*(.24*slant+.17*tint);
    glass+=vec3(.5,.71,.99)*rim*(.258+.38*slant);
    glass+=vec3(.89,.97,1.)*(etch*.64+seam*.22+silhouette*.43);
    glass-=vec3(.115,.114,.171)*slate*(.44+.56*n.z);
    glass+=line*.144*bell((dist-44.)/8.3)*slant;
    product=mix(product,glass,power*taper);
    float horizon=exp(-dist/114.);
    float backlight=bell((window.y-.381*window.x-.174*j)/.104);
    float focusRim=bell((dist-8.)/16.);
    vec3 edgeTone=vec3(.537,.749,.979);
    vec3 dipped=product*mix(vec3(1.),edgeTone,horizon*.82);
    dipped+=vec3(.17,.38,.76)*(.227*backlight+.164*slant)*(.3+.63*glint);
    dipped+=vec3(.28,.73,1.)*focusRim*(.104+.158*sheen);
    dipped+=vec3(.51,.81,1.)*exp(-dist*1.17)*(.41+.31*glint);
    product=mix(product,exposure(dipped),taper*0.96);

    float rank=bell((place.y-5.)/110.);
    float flare=bell((x-edge)/.431);
    product=mix(product,product*vec3(.876,.926,.992),.73*going*(1.-rank));
    product+=vec3(.034,.079,.186)*going*flare*rank;
    product*=1.-slate*going*rank*(.36+.5*flare);
    product=mix(product,vec3(.04,.278,.735),going*rank*slate*flare*.671);
    outPixel=vec4(max(product,vec3(.0)),1.);
}
