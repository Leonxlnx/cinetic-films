#version 430
in vec3 pos,N;
in vec2 pixel;
flat in int mat;
uniform sampler2D plate,labels,music;
uniform int optics;
uniform float age,slide,push,now,light;
out vec4 outColor;
const vec2 ref=vec2(640.,1320.);
float sat(float v){return clamp(v,0.,1.);}
float inside(float d,float w){return 1.-smoothstep(-w,w,d);}
float pill(vec2 p,float width,float radius){return length(vec2(max(0.,abs(p.x)-(width-radius)),p.y))-radius;}
vec3 linear(vec3 x){return mix(pow(max(vec3(.0),(x+.055)/1.055),vec3(2.4)),x/12.92,lessThanEqual(x,vec3(.04045)));}
vec3 samplePlate(vec2 px){
    float background=smoothstep(942.,948.,px.y);
    vec3 platePixel=texture(plate,px/ref).rgb;
    return mix(platePixel,textureLod(plate,px/ref,1.2).rgb,background*.84);
}
vec3 monoNote(vec2 p,vec3 raw,float aa){
    vec2 q=p-vec2(319.62,963.5);
    vec2 k=abs(q)-vec2(8.13);
    float d=length(max(k,vec2(.0)))+min(max(k.x,k.y),.0)-6.41;
    vec3 tile=vec3(.067,.064,.08)-q.y*.0016;
    tile+=vec3(.094,.087,.11)*exp(-abs(d+.36)*2.9)*sat(-.04*q.y+.5);
    vec2 m=(q-vec2(.96,-.24))/27.55+.5;
    float alpha=texture(music,clamp(m,.0,1.)).r;
    tile=mix(tile,vec3(1.,.017,.22),alpha);
    return mix(raw,tile,inside(d,aa));
}
float person(vec2 p,float aa){
    float head=length((p+vec2(.0,4.87))*vec2(1.071,.981))-7.36;
    vec2 body=p-vec2(0.,17.43);
    float sphere=length(body*vec2(.796,1.))-11.46;
    float low=body.y-1.42;
    float bend=max(.0,4.-abs(sphere-low));
    float shape=max(sphere,low)+bend*bend/16.;
    float d=min(head,shape);
    return inside(d,aa);
}
float spark(vec2 q,float r,float aa){
    // Circular shoulders meet small, rounded terminal strokes.
    q=abs(q);
    float a=max(q.x,q.y),b=min(q.x,q.y);
    float h=max(.52,r*.116);
    float k=r-h;
    float d=length(vec2(a-k,b))-h;
    if(a<k)d=k-h-length(q-k);
    return inside(d,aa);
}
float adaptive(vec2 q,float aa){
    float mark=person(q+vec2(0.,1.62),aa);
    mark=max(mark,spark(q-vec2(14.98,-12.89),7.46,aa));
    return max(mark,spark(q-vec2(8.36,-18.96),3.79,aa));
}
float cancel(vec2 p,float aa){
    float mark=person(p,aa);
    p.y+=4.87;
    p.x*=1.025;
    float angle=atan(abs(p.x),-p.y);
    float arc=abs(length(p)-13.54)-1.53;
    vec2 c=vec2(11.13,7.71);
    if(angle>2.177)arc=length(vec2(abs(p.x),p.y)-c)-1.53;
    return max(mark,inside(arc,aa));
}
vec3 glass(vec2 p,vec3 base,float aa){
    vec2 q=p-vec2(320.,1067.);
    float shell=pill(q,217.68,39.12);
    if(shell>7.5)return base;
    // Full replacement at the reference edge. Mipmap filtering otherwise
    // magnifies the old one-pixel highlight around the animated selector.
    if(shell>-.95){
        vec2 contact=q-vec2(clamp(q.x,-178.56,178.56),.0);
        vec2 outward=normalize(contact);
        vec3 behind=textureLod(plate,(p+outward*(7.5-shell))/ref,1.62).rgb;
        base=mix(behind,base,smoothstep(2.4,7.5,shell));
        base*=1.-.39*exp(-abs(shell)*.49);
    }
    float tap=length(q-vec2(166.,0.));
    float wave=age*470.;
    float ripple=exp(-abs(tap-wave)/6.)*smoothstep(.0,.06,age)*(1.-smoothstep(.17,.65,age));
    if(optics>0)ripple=.0;
    q.x+=ripple*1.94;
    vec3 pane=mix(vec3(.317,.304,.363),vec3(.437,.424,.419),sat((q.x+202.)/420.));
    pane+=.019*sin(q.y*.103+2.)+.013*sin(q.x*.033)-.03;
    vec2 force=q-vec2(166.,-4.87);
    float contact=push*exp(-dot(force,force)*.00096);
    float travel=smoothstep(-.067,.32,age);
    float release=smoothstep(.03,.153,age)*(1.-smoothstep(.177,.37,age));
    float field=smoothstep(-.126,-.019,age)*(1.-smoothstep(.14,.352,age));
    float flex=optics>0?contact:.0;
    float surface=shell+flex*2.39;
    pane+=(.11+.31*abs(q.y)/39.12)*exp(-abs(surface+.56)*2.12);
    if(optics>0){
        // Local glass compression under the listening-mode icon. The rail
        // and specular movement stay entirely within the moving control.
        pane=mix(pane,vec3(.243,.668,.963),.47*contact);
        float lean=force.x-.43*force.y;
        float lamp=lean+20.-63.*travel;
        float ridge=exp(-abs(lamp)*.46)*exp(-abs(force.y+23.)*.135);
        float soft=exp(-abs(lamp-1.6)*.13)*exp(-abs(force.y+19.)*.087);
        pane+=vec3(.53,.76,1.)*field*(.46*ridge+.14*soft);
        pane+=vec3(.37,.74,1.)*contact*exp(-abs(surface+1.23)*1.12);
        pane*=1.-.097*contact*smoothstep(-5.,31.,force.y);
    }
    // The opening mode is Transparency. Only Adaptive would expose the
    // two extra ambient-noise dial ends in the reference plate.
    float k=4.*slide*(1.-slide);
    float x=mix(-166.,166.,slide);
    float lens=pill(q-vec2(x,0.),47.+k*22.,34.8+k*1.51);
    pane*=1.-.26*exp(-abs(lens)*.48);
    vec3 ios=mix(vec3(.152,.69,1.),vec3(.227,.606,.991),sat(.5+q.y*.013));
    ios+=vec3(.13,.25,.24)*exp(-abs(lens+.89)*1.8);
    ios+=.045*push*slide+.02*ripple;
    if(optics>0){
        float dx=(q.x-x)/65.;
        float skim=exp(-abs(dx-.32+.63*slide+q.y*.008)*15.);
        float bevel=exp(-abs(lens+.97)*1.08);
        ios+=vec3(.46,.79,1.)*skim*bevel*(.67*field+.26*release);
    }
    pane=mix(pane,ios,inside(lens,aa));
    vec2 pA=q;
    pA.y*=1.+.037*k;
    vec2 pN=(q-vec2(166.,0.))*(1.+push*.12-.023*k-(optics>0?.025*release:.0));
    float icons=max(adaptive(pA,aa),cancel(pN,aa));
    vec2 h=q+vec2(166.,4.87);
    float th=clamp(atan(h.x,-h.y),-2.177,2.177);
    float arc=round(th*5./2.177)*2.177/5.;
    float transparent=max(person(h-vec2(0.,4.87),aa),inside(length(h-vec2(sin(arc),-cos(arc))*12.78)-1.77,aa));
    pane=mix(pane,vec3(.999),transparent);
    pane=mix(pane,vec3(.999),icons);
    return mix(base,pane,inside(surface,aa));
}
void main(){
    vec3 v=normalize(-pos),n=normalize(N);
    vec3 r=reflect(-v,n);
    float k=pow(1.-sat(dot(v,n)),4.);
    vec3 col=vec3(.0002,.0003,.00043);
    float t=.15*sin(now*1.85);
    float silver=pow(sat(dot(normalize(vec3(-.72,.44,.67)),r)),35.);
    float spec=pow(sat(dot(normalize(vec3(1.,-.06,-.3)),r)),25.);
    float glow=pow(sat(dot(normalize(vec3(-.91,-.16,-.45)),r)),11.);
    if(mat==0){
        vec2 p=pixel;
        vec2 q=p-vec2(486.,1067.);
        float d=length(q),aa=max(.15,fwidth(p.y)*.71);
        vec3 raw=samplePlate(p);
        float detail=1.;
        if(p.y>944.&&p.y<982.&&p.x>300.&&p.x<340.)raw=monoNote(p,raw,aa);
        if(p.y>1020.&&p.y<1114.)raw=glass(p,raw,aa);
        if(p.y>983.&&p.y<1175. && p.x>42.&&p.x<590.){
            float top=p.y<1040.?986.:1114.;
            float end=p.y<1040.?1010.:1165.;
            float blend=smoothstep(top,top+4.,p.y)*(1.-smoothstep(end-4.,end,p.y))*detail;
            blend*=smoothstep(42.,65.,p.x)*(1.-smoothstep(561.,590.,p.x));
            if(p.y<1040.)blend*=1.-smoothstep(34.,50.,abs(p.x-320.));
            float charAlpha=texture(labels,vec2(p.x/640.,(p.y-980.)/200.)).r;
            vec3 bg=mix(textureLod(plate,vec2(p.x,top)/ref,1.3).rgb,
                        textureLod(plate,vec2(p.x,end)/ref,1.3).rgb,sat((p.y-top)/(end-top)));
            raw=mix(raw,mix(bg,vec3(1.),charAlpha),blend);
        }
        col=linear(raw);
        float contact=(1.-smoothstep(.009,.186,age))*smoothstep(-.148,-.025,age);
        float travel=smoothstep(.0,.46,age);
        float radius=21.+124.*(1.-pow(1.-travel,2.));
        float pressure=exp(-abs(d-radius)*.16)*smoothstep(.0,.036,age)*(1.-smoothstep(.044,.336,age));
        if(optics==0){
            col=mix(col,vec3(1.),.181*contact*inside(d-27.4+push*3.9,aa));
            col+=vec3(.72,.86,1.)*(contact*.51*inside(abs(d-27.4+push*3.9)-.65,aa)+.112*pressure);
            col+=vec3(.02,.42,1.)*(.171*push*exp(-d*.021));
        }
    }else if(mat>=2){
        float band=sat(n.z*.5+.5);
        col=vec3(.19,.21,.23)*(.27+.67*pow(band,18.));
        col+=.4*silver+vec3(1.,.75,.41)*spec*light+.28*glow;
        col+=vec3(.54,.61,.78)*(.06+.55*pow(sat(n.x*n.x),14.));
        if(mat==2)col*=.09;
        if(mat==4)col*=.52;
    }
    float sweep=exp(-abs(r.x-.285*r.y+t+.03)*16.);
    col+=light*vec3(1.,.655,.38)*sweep*(.006+k*.2);
    col+=light*vec3(.79,.83,1.)*pow(sat(r.y),12.)*.044;
    outColor=vec4(col,-pos.z);
}
