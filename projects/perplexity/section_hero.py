"""Extend the real plane intersection from the live sphere into the cutaway."""
from pathlib import Path
src=Path('section.glsl').read_text(encoding="utf-8-sig")
def rep(a,b):
    global src
    if a not in src:raise ValueError(a[:80])
    src=src.replace(a,b)
rep('''    vec3 cam=vec3(scr.x,scr.y/c,0.);''','''    float cut=max(0.,extra.w);
    vec3 cam=vec3(scr.x,(scr.y-cut*s)/c,cut);''')
rep('''vec3 terrain(View q,vec3 w,vec3 n,float tongue){''','''vec3 heroLight(View q,vec3 n){
    vec3 ray=reflect(q.v,n);
    vec3 r=vec3(project(ray),-dot(q.v,ray));
    r.xz=rotate(light+.043*sin(time*.47))*r.xz;
    float key=pow(sat(dot(normalize(vec3(-.72,-.44,.38)),r)),2.44);
    float side=pow(sat(dot(normalize(vec3(.82,.07,.45)),r)),3.);
    float base=pow(sat(dot(normalize(vec3(-.16,.83,-.35)),r)),2.);
    float slit=card(r,vec3(-.86,-.4,-.54),vec2(.031,.72),.31,.0078);
    float slit2=card(r,vec3(-.92,-.34,-.67),vec2(.011,.53),.29,.004);
    float panel=card(r,vec3(-.635,-.45,.58),vec2(.319,.17),-.375,.015);
    float rail=card(r,vec3(.89,.01,-.72),vec2(.038,.7),-.34,.026);
    float rail2=card(r,vec3(.82,.14,-.99),vec2(.009,.69),-.36,.004);
    float bank=card(r,vec3(.3,-.67,-.44),vec2(.31,.44),-.74,.28);
    vec3 env=vec3(.042,.083,.115);
    env+=vec3(.91,.97,.99)*key*2.39+vec3(.81,.94,1.)*side*1.17;
    env+=vec3(.73,.88,.97)*base+.76*vec3(.78,.89,.97)*bank;
    env+=vec3(.94,.99,1.)*(slit*10.+slit2*3.1+panel*5.4);
    env+=vec3(.78,.91,.98)*(rail*4.44+rail2*7.71);
    return env;
}
vec3 terrain(View q,vec3 w,vec3 n,float tongue){''')
rep('''    vec2 u=(rotate(.79+shift*.001)*vec2(w.x,w.z))*1.12+vec2(.27,.071*time);''','''    vec2 chart=vec2(w.x,w.z)*(1.12/(.84+.28*abs(n.y)));
    vec2 u=rotate(.79+shift*.001)*chart*1.12+vec2(.27,.071*time);
    u+=vec2(.1*pose,-.064*n.y);''')
rep('''    vec3 lamp=silk(reflect(q.v,n),thin);''','''    vec3 lamp=silk(reflect(q.v,n),thin);
    if(style==1||style==2)lamp=mix(lamp,heroLight(q,n),.87);''')
rep('''    vec3 color=lamp*(R*1.26+.0044*thin)*grad;''','''    vec3 color=lamp*(R*1.26+(style==1||style==2?.019:.0044)*thin)*grad;''')
rep('''    return color*(1.-.24*feather)*extra.x;''','''    float closed=stepSoft(.91,1.04,extra.w);
    vec3 darkKey=vec3(.045,.12,.17)*(.41+.59*thin);
    color+=darkKey*bell((cosAir-.095)/.022);
    return color*(1.-.24*feather)*extra.x;''')
rep('''    float inA=stepSoft(-.84*pr,.84*pr,dist);
    float inB=stepSoft(-.84*pr,.84*pr,below);''','''    float slope=max(.091,length((q.o-C).xy)*(.5+.5*cos(pose)));
    float aa=pr*slope;
    float inA=stepSoft(-.84*aa,.84*aa,dist);
    float inB=stepSoft(-.84*aa,.84*aa,below);''')
rep('''        if(dot(q.o-C,q.v)<0.)color=terrain(q,surf,n,-surf.z)*edge*(1.-inA);''','''        if(dot(q.o-C,q.v)<0.){
            float slip=extra.w-surf.z;
            float visibleLip=stepSoft(1.02,.91,extra.w);
            color=terrain(q,surf,n,mix(.16,slip,visibleLip))*edge*(1.-inA);
        }''')
rep('''    // Live, sharp interfaces bracket the clear portion. A diffuse echo''','''    if(style==1&&inB>0.){
        // The far side is still present through the open half-sphere.
        // Falloff of its reflected light leaves the cut readable.
        float t=roots(q.o,q.v,inner).y;
        vec3 end=q.o+q.v*t;
        vec3 n=normalize(C-end);
        vec2 uv=vec2(-n.x,n.z)*1.17+vec2(.61,.092*time);
        vec2 war=body(uv,.67*time);
        float nm=clamp(control.x+extra.y*(depthNm(uv,war)-481.),4.,1290.);
        float ci=abs(dot(n,q.v));
        vec3 R=lut(nm,ci);
        vec3 lamp=heroLight(q,n);
        float rim=bell((below-.029)/.090);
        float surf=.16+.64*rim;
        vec3 back=(R+.009)*lamp*vec3(.71,.95,1.)*.37*surf;
        back+=vec3(.007,.017,.024)*(.29+.71*rim);
        color+=back*inB*extra.x*(.12+.88*stepSoft(.0,.91,extra.w));
    }
    // Live, sharp interfaces bracket the clear portion. A diffuse echo''')
rep('''    color+=boundary(q,dist,.47+.63*thin,time)*(.57+.43*sat(extra.x));
    color+=boundary(q,below,.42+.14*thin,time+.79)*stepSoft(0.,.003,q.h);
    color+=vec3(.012,.029,.035)*bell((below-.009)/.013)*inB;''','''    float cutActive=1.-stepSoft(.993,1.017,extra.w);
    float bevel=style==1?.7:1.;
    color+=boundary(q,dist,.47+.63*thin,time)*(.57+.43*sat(extra.x))*cutActive*bevel;
    color+=boundary(q,below,.42+.14*thin,time+.79)*stepSoft(0.,.003,q.h)*cutActive*bevel;
    color+=vec3(.012,.029,.035)*bell((below-.009)/.013)*inB*cutActive;''')
rep('''    color+=vec3(.071,.159,.18)*bell(crest/max(pr,.00093))*(.5+.64*thin);''','''    float intact=stepSoft(-3.*pr,3.*pr,dot(C-q.o,q.v));
    color+=vec3(.071,.159,.18)*bell(crest/max(pr,.00093))*(.5+.64*thin)*intact;''')
Path('cutaway.glsl').write_text(src,encoding="utf-8")
