in vec2 q;
uniform sampler2D guides;
out vec4 color;
float line(vec2 p,vec2 l,vec2 h,float thickness,float w){
    vec2 axis=h-l;
    vec2 u=p-l-axis*sat(dot(p-l,axis)/dot(axis,axis));
    return safe(length(u)-thickness,w);
}
vec3 tool(vec3 c,vec2 p,vec2 l,float w){
    float edge=roundDistance(p,l,l.y-.01);
    float inner=safe(edge,w);
    c=mix(c,vec3(.043,.047,.061),inner*.42);
    c+=vec3(.37,.41,.437)*exp(-sq(edge/(w+.35)))*.24;
    return c;
}
vec3 chrome(vec3 c,vec2 p,float w){
    vec3 white=vec3(1.462,1.428,1.411);
    vec2 top=p-vec2(220.,32.6);
    float slot=safe(roundDistance(top,vec2(70.4,20.36),20.31),w);
    c=mix(c,vec3(.005),slot);
    c=mix(c,vec3(.049,.044,.063),notch(top,vec2(44.,.0),9.2,w));
    c=mix(c,vec3(1.201,.34,.031),notch(top,vec2(23.,.0),4.6,w));
    vec2 exit=p-vec2(42.,90.56);
    c=tool(c,exit,vec2(24.),w);
    float crossA=line(exit,vec2(-8.),vec2(8.),1.18,w);
    float crossB=line(exit,vec2(8.,-8.),vec2(-8.,8.),1.18,w);
    c=mix(c,white,max(crossA,crossB));
    vec2 lyric=p-vec2(273.,90.56);
    c=tool(c,lyric,vec2(24.),w);
    float bubble=safe(abs(roundDistance(lyric+vec2(.0,1.6),vec2(12.,9.),4.34))-1.02,w);
    bubble+=line(lyric,vec2(-4.,7.),vec2(-7.,11.),1.07,w);
    bubble+=notch(abs(lyric),vec2(3.47,1.24),1.96,w);
    c=mix(c,white,sat(bubble));
    vec2 share=p-vec2(367.,90.56);
    c=tool(c,share,vec2(55.,24.),w);
    vec2 box=share+vec2(29.16,.0);
    float arrow=safe(abs(roundDistance(box-vec2(.0,2.77),vec2(9.,8.),2.24))-.94,w);
    arrow*=smoothstep(3.,4.7,abs(box.x)-min(.0,box.y+6.84));
    arrow+=line(box,vec2(.0,-12.),vec2(.0,2.),1.19,w);
    arrow+=line(vec2(abs(box.x),box.y),vec2(.0,-12.),vec2(4.,-8.),1.18,w);
    for(int k=0;k<3;k++)arrow+=notch(share,vec2(22.+8.88*float(k),0.),2.09,w);
    return mix(c,white,sat(arrow));
}
vec3 resultUI(vec2 screen,float w){
    vec2 point=device(screen);
    vec2 uv=point/viewport;
    vec3 mask=smoothstep(vec3(.197),vec3(.83),texture(guides,uv).rgb);
    float y=point.y;
    vec3 white=vec3(1.821,1.818,1.862);
    vec3 text=vec3(.873,.876,.922);
    vec3 blue=vec3(.01,.287,.346);
    vec3 c=vec3(.0099,.0099,.0101);
    vec2 stock=point/440.;
    vec3 card=printed(stock);
    float reveal=marks.z;
    float gradient=smoothstep(316.,464.,y);
    float near=1.-smoothstep(291.,442.,y);
    c=mix(c,card,mix(1.,near,reveal));
    if(y<148.){
        vec3 controls=chrome(c,point,w);
        controls=mix(controls,white,mask.b);
        c=mix(c,controls,marks.z);
    }
    if(y>398.){
        c=mix(c,white,mask.r);
        c=mix(c,text,mask.g*(1.-surge.x));
        // Play action, count and the two actions below the artist.
        vec2 a=point-vec2(389.83,466.9);
        c=mix(c,blue,notch(a,vec2(0.),33.52,w));
        float play=max(-a.x-7.,abs(a.y)-.635*(10.7-a.x));
        c=mix(c,white,safe(play-1.21,w));
        vec2 sh=(point-vec2(27.5,564.))/9.57;
        float mark=safe(length(sh)-1.,w*.105)*(1.-safe(logotype(sh*vec2(1.,-1.)),w*.105));
        c=mix(c,vec3(.155,.156,.159),mark);
        if(y<600.)c=mix(c,vec3(.176,.177,.179),mask.b);
        vec2 action=point-vec2(188.,636.);
        c=tool(c,action,vec2(131.77,26.76),w);
        vec2 add=point-vec2(358.,636.);
        c=tool(c,add,vec2(26.55),w);
        float plus=line(add,vec2(-8.,-5.),vec2(-1.,-5.),.91,w);
        plus+=line(add,vec2(-4.5,-8.5),vec2(-4.5,-1.5),.91,w);
        for(int k=0;k<3;k++){
            float y=5.*float(k)-4.;
            plus+=line(add,vec2(k==0?2.:-8.,y),vec2(8.,y),.97,w);
        }
        c=mix(c,blue,sat(plus));
        if(y>=600.)c=mix(c,y<722.?blue:white,mask.b);
    }
    return c;
}
vec3 rail(vec3 behind,vec2 p,vec3 ray,float d,float width){
    vec2 back=p-.357*ray.xy/ray.z;
    float tail=screenDistance(back);
    float cover=safe(tail-.173,width);
    float f=sat((d-.176)/max(.001,d-tail));
    vec2 touch=mix(p,back,f);
    float bright=exp(-sq((f-.097)*22.))+.55*exp(-sq((f-.936)*18.));
    float glow=.6+.4*sin(dot(touch,vec2(.21,1.13))+1.64);
    vec3 surface=vec3(.021,.017,.024)+(.19+.15*bright)*glow*vec3(.77,.691,.813);
    float power=roundDistance(vec2((touch.y-.336)*.73,f-.517),vec2(.318,.127),.077);
    if(touch.x>.0)surface*=mix(.42,1.,smoothstep(.0,.033,abs(power)));
    float seam=abs(abs(touch.y+.413)-3.36);
    surface*=mix(.18,1.,smoothstep(.007,.027,seam));
    return mix(behind,surface,cover);
}
vec3 set(vec2 p,vec3 r){
    float turn=chorus.y;
    vec2 uv=p-vec2(3.89,-.893);
    vec3 base=mix(vec3(.034,.009,.021),vec3(.413,.037,.014),sat(.75+.046*p.y));
    float radius=length(uv);
    float disc=safe(radius-6.2,.007);
    base=mix(base,vinyl(uv/6.2,turn,r),disc);
    vec2 sub=p+vec2(4.291,1.34);
    base=mix(base,vinyl(sub/6.78,turn+.99,r),safe(length(sub)-6.78,.008));
    float shadow=screenDistance(p-vec2(.45,-.4));
    base*=.16+.84*smoothstep(-.11,1.7,shadow);
    return base;
}
float credit(vec2 point){
    vec2 p=point-vec2(-1.10185185,-1.00833333);
    vec2 base=p-vec2(.0,-1.216);
    vec2 tangent=vec2(atan(base.x,base.y)*1.26,length(base)-1.26);
    vec2 local=mix(p-vec2(.0,.044),tangent,surge.w)/vec2(1.078,1.);
    vec2 uv=(vec2(101.,528.4)+local*vec2(108.,-108.))/viewport;
    return textureLod(guides,uv,3.8).g;
}
vec3 backdrop(vec2 p){
    vec2 st=p+vec2(.018,-.012)*progress;
    vec3 printRed=vec3(.895,.031,.011);
    vec3 paper=vec3(1.414,1.31,1.046);
    float crest=p.y+.223*p.x+.046*sin(p.x*3.1+progress*.93)+.71;
    float halfSky=smoothstep(-.05,.05,crest);
    vec3 c=mix(printRed,paper,halfSky);
    float ink=texture(fields,st*.997).r-.5;
    c*=.81+.22*ink;
    return c;
}
void main(){
    vec3 r=gaze();
    vec2 p=eye.xy-r.xy*(eye.z/min(-.0001,r.z));
    float d=screenDistance(p);
    float width=max(.00001,.84*max(length(dFdx(p)),length(dFdy(p))));
    vec3 c;
    if(d>.176+width){
        c=rail(set(p-.83*r.xy/r.z,r),p,r,d,width);
    }else{
        vec3 body=rim(p,max(.0,d),r);
        if(d>width)c=body;
        else{
            c=resultUI(p,width*108.);
            vec3 R=reflect(r,vec3(.0,.0,1.));
            c+=glass(R)*(.003+.37*pow(1.-abs(r.z),3.))*marks.z;
            c=mix(c,body,safe(-d,width));
        }
        c=mix(c,rail(set(p-.83*r.xy/r.z,r),p,r,d,width),smoothstep(.176-width,.176+width,d));
    }
    if(surge.y>.0){
        vec2 center=vec2(-1.10185185,-1.0083333);
        float crest=p.x-center.x-.24*(p.y-center.y)+.018*sin(p.y*8.+progress*2.);
        float sweep=1.-smoothstep(-.108,.091,crest+1.371-2.84*surge.y);
        vec3 paper=backdrop(p);
        float fade=smoothstep(.059,.433,surge.y);
        float glint=exp(-sq((crest+1.092-3.1*surge.y)*9.1));
        c=mix(c,paper,fade);
        c+=vec3(.39,.17,.08)*glint*(1.-fade);
        float h=surge.z*.204;
        vec2 p=eye.xy-r.xy*(eye.z-h)/min(-.0001,r.z);
        vec2 origin=center+vec2(.0,-1.214-1.281*(1.-surge.z));
        vec2 uv=(p-origin)/1.681;
        float plate=safe(length(uv)-1.,width*.5);
        vec3 disc=vinyl(uv,progress*.727,r);
        float contact=credit(p-vec2(.023,-.046));
        float upright=credit(p+vec2(.009,-.002));
        float reflection=credit(p-r.xy*(.102/r.z));
        float edgeLight=exp(-sq((length(uv)-.993)*342.));
        float rim=smoothstep(.998,1.021,length(uv))*exp(-sq((length(uv)-1.)*7.9));
        c*=1.-rim*.66;
        disc*=1.-.84*contact;
        disc+=vec3(.016,.012,.019)*reflection*surge.w;
        disc+=edgeLight*.081;
        c=mix(c,disc,plate*smoothstep(.04,.44,surge.z));
        c*=1.-surge.y*.33*upright;
    }
    color=vec4(c,1.);
}
