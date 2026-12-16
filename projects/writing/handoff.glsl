uniform sampler2D read;
uniform float widths[7];
const float HAND=15.533333;
vec3 handoff(vec3 room){
    // Key Points has exactly three dots and three horizontal marks. Every
    // sentence begins with one of those marks and ends in its own period.
    float now=at-HAND;
    vec2 p=uv*vec2(1920.,1080.);
    float aa=.6*1920./size.x;
    // Start in exactly the same transfer function, colors and projected
    // dimensions as the selected Key Points button on the previous frame.
    vec3 neutral=mix(power(vec3(.98,.985,.99)),vec3(.982,.985,.99),ease(.0,.256,now));
    vec3 previous=mix(room,neutral,ease(.0,.256,now));
    vec3 original=power(vec3(.02,.031,.064));
    float bars=.0;
    float ink=.0;
    float colorGate=.0;
    vec3 inkColor=power(vec3(.139,.15,.166));
    float mask=texture(read,uv).r;
    float line0=540.-3.*138.72;
    for(int j=0;j<7;j++){
        float row=float(j);
        float lane=j<3?.0:j<5?1.:2.;
        float startY=540.+151.38*(lane-1.);
        float endY=line0+row*138.72;
        float expand=ease(.107+.02*lane,.726+.031*lane,now);
        float stretch=ease(.072+.025*lane,.624+.021*lane,now);
        float width=mix(353.8,widths[j],stretch);
        float height=mix(75.748,23.,ease(.076,.624,now));
        float a=ease(.54+.03*row,1.323+.032*row,now);
        float end=195.+widths[j];
        float markX=mix(-375.,end+392.,a);
        float sweep=ease(-133.,133.,markX-p.x);
        float flare=bell((markX-p.x)/165.);
        vec2 center=vec2(mix(1022.06,195.+.5*widths[j],stretch),
                         mix(startY,endY,expand));
        vec2 delta=p-center;
        float compression=bell((now-.368-lane*.026)/.172);
        delta.y-=compression*(.39*(p.x-960.)*.24*sin((p.x-416.)*.002+lane*1.52));
        float distance=rounded(delta,vec2(width,height+13.*flare),mix(21.34,11.5,stretch));
        float hit=1.-smoothstep(-aa,aa,distance);
        bars=max(bars,hit*(1.-sweep));
        float pane=1.-step(69.36,abs(endY-p.y));
        ink=max(ink,mask*sweep*pane);
        colorGate=max(colorGate,flare*max(pane,hit));
    }
    vec3 base=mix(neutral,original,bars);
    vec3 pigment=spectrum(clamp((p.x-.17*p.y)/1540.,.04,.98));
    base=mix(base,inkColor,ink);
    base=mix(base,pigment,colorGate*sat(ink+bars));
    vec2 sizeIcon=vec2(696.,749.36)+2.*now*vec2(1410.);
    float frame=1.-smoothstep(-aa,aa,rounded(p-vec2(960.,540.),sizeIcon,87.));
    base=mix(previous,base,frame);
    for(int j=0;j<3;j++){
        float lane=float(j);
        float row=2.+2.*lane;
        float startY=540.+151.38*(lane-1.);
        vec2 pos=vec2(758.74,startY);
        vec2 left=vec2(113.,line0+row*138.72);
        vec2 finish=vec2(j==0?687.75:j==1?765.3:601.2,left.y+24.1);
        float pull=ease(.057+.036*lane,.639+.02*lane,now);
        float print=ease(.699+.039*lane,.997+.046*lane,now);
        pos=mix(mix(pos,left,pull),finish,print);
        pos.y-=7.3*sin(3.141592*print);
        float r=mix(31.9,22.7,pull);
        r=mix(r,7.8,print);
        float d=distance(p,pos)-r;
        vec3 hue=spectrum(.5+.39*(lane-1.));
        vec3 marked=power(mix(vec3(.02,.031,.064),pow(hue,vec3(1./2.2)),.77));
        vec3 mark=mix(marked,hue,pull);
        mark=mix(mark,inkColor,ease(.77,1.,print));
        float blob=(1.-smoothstep(-aa,aa,d))*(1.-ease(.986,1.,print));
        base=mix(base,mark,blob);
    }
    return base;
}
