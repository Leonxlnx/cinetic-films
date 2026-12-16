"""Keep this proof branch reproducible from the first art."""
from pathlib import Path
p=Path("orb.glsl")
s=p.read_text(encoding="utf-8-sig")
def rep(x,y):
    global s
    if x not in s:raise ValueError(x)
    s=s.replace(x,y)
rep('float d=depthNm(u,p)+shift;', '''float d=depthNm(u,p)+shift;
    float grade=control.y;
    d+=grade*(14.+15.*u.y+12.*(p.x-u.x));''')
rep('vec2 v=vec2(n.x-aim.x,n.y-aim.y);','''vec2 v=vec2(n.x-aim.x,n.y-aim.y);
        vec2 wet=flowA(u*.82+vec2(.02*time,.015*time));
        vec2 hair=flowB(.81*p+vec2(.08,-.13));
        // A cap spreading along the local shear, plus an eccentric black
        // domain carried upwards by the same incompressible film.
        vec2 z=v+grade*(wet*.036+hair*.008+vec2(.031*sin(v.y*14.1+.63*time),.014*sin(v.x*12.7-.41*time)));''')
rep('float radial=length(v*vec2(.83,.93));','float radial=length(z*vec2(.83,.93));')
rep('float patchRadius=radial-(.014+.264*bl);','''float fold=.011*sin(2.4*time+7.*v.y)*(2.*hair.x+.4);
        float patchRadius=radial-(.014+.264*bl+grade*fold);''')
rep('float front=min(band+.48-.31*bl,patchRadius);','''float front=min(band+.48-.31*bl+grade*.028*wet.x,patchRadius);''')
rep('float reveal=stepSoft(-.016,.163,front);','''float reveal=stepSoft(-.016,.163+.031*grade,front);''')
rep('vec3 result=(front+vec3(.013*thin*thin))*lamp.irradiance;','''float grade=control.y;
    vec3 neutralColor=vec3(.75,.91,1.);
    vec3 whiteScatter=mix(vec3(.013),vec3(.018,.026,.032),grade);
    vec3 result=(front+whiteScatter*thin*thin)*lamp.irradiance;
    vec3 thinFilmLamp=reflect(vec3(0.,0.,-1.),n);
    thinFilmLamp.xz=rotate(light+.06*sin(tt*.24))*thinFilmLamp.xz;
    float kick=pow(sat(dot(normalize(vec3(.052,.95,-.57)),thinFilmLamp)),11.);
    float crown=pow(sat(dot(normalize(vec3(.052,-.52,-.72)),thinFilmLamp)),14.);
    float shearShade=pow(sat(dot(normalize(vec3(.032,.59,.79)),thinFilmLamp)),6.);
    result+=grade*(kick*(front*.34+neutralColor*.014)+crown*(front*.153+neutralColor*.002))*thin;
    result*=1.-.56*grade*shearShade;
    float reflectEdge=pow(sat(dot(normalize(vec3(-.72,-.44,.44)),thinFilmLamp)),14.);
    result+=grade*reflectEdge*(vec3(.94,.97,.99)*front*.82+neutralColor*.018)*thin;''')
rep('result+=vec3(.091,.141,.182)*bell((grazing-.935)*37.)*thin;', '''result+=mix(vec3(.091,.141,.182),vec3(.34,.48,.56),grade)*bell((grazing-.935)*37.)*(.46+.54*thin);''')
rep('vec3 rear=back*rearLight;', '''vec3 rear=back*rearLight;
    rear*=1.-.51*grade*shearShade;''')
rep('vec3 rgb=transfer(result*1.38);','''vec3 k=(vec3(.91,.97,.995)*luma(result));
    vec3 rgb=transfer(mix(result,k,.092*grade)*1.38);''')
rep('float top=bell((dist+.5*width)/max(.21*width,haze));','''float top=bell((dist+.5*width)/max(.21*width,haze));''')
p.write_text(s,encoding="utf-8")
p=Path("section.glsl")
s=p.read_text(encoding="utf-8-sig")
rep('float width=W*(1.+.27*abs(x));','float width=W*(1.+.068*abs(x));')
rep('float dt=.00072+q.pix;', '''float dt=width+.00065+q.pix;
    float dtH=width*3.+q.pix;
    float dtL=width*9.+q.pix;''')
rep('float t=age-signT*idx*x;', '''float end2=stepSoft(-dtH,dtH,x)*stepSoft(rayLen+dtH,rayLen-dtH,x);
    float end3=stepSoft(-dtL,dtL,x)*stepSoft(rayLen+dtL,rayLen-dtL,x);
    float t=age-signT*idx*x;''')
rep('float front=stepSoft(-.06,.043,t)*endMask;', '''float lead=stepSoft(-.028,.018,t);
    float front=lead*endMask;
    float pulse=bell((t-.003)/.011);
    float broad=stepSoft(-.061,.026,t);
    float diff=stepSoft(-.13,.052,t);''')
rep('float roll=.61+1.41*accent;','''float roll=.61+.73*accent+1.74*pulse;
    float echo=.54+.73*accent;
    float peak=bell(m*3.2)*pulse;
    float onaxis=bell(m*.78)*accent;''')
rep('return Lobe(core*front*roll*band,apron*front*roll,front*bell(m*.14)*.033,x);', '''return Lobe(core*front*roll*band+endMask*(peak+onaxis),apron*broad*end2*echo,diff*end3*bell(m*.137)*.019,x);''')
rep('float width=.012;', '''float width=.0084;''')
rep('vec3 together=vec3(.82,.94,1.)*(raw-dot12+soft1+soft2-softDot)+min(vec3(2.),R*11.6)*(dot12+softDot);', '''vec3 together=vec3(.74,.91,1.)*(raw-dot12+soft1+soft2-softDot)+min(vec3(1.43),R*8.3)*(dot12+softDot);''')
rep('vec3 col=incidentC*(incident.strength*2.1+incident.halo+incident.large);','''vec3 col=incidentC*(incident.strength*1.36+incident.halo*.92+incident.large*.87);''')
rep('col+=.91*together;', '''col+=.88*together;''')
rep('float m1=glimmer(q,a,.011)*stepSoft(-.027,.007,phi);','''float m1=glimmer(q,a,.008)*stepSoft(-.027,.007,phi);''')
rep('float m2=glimmer(q,b,.009)*stepSoft(-.027,.007,phi-L*nWater);','''float m2=glimmer(q,b,.007)*stepSoft(-.027,.007,phi-L*nWater);''')
rep('float m3=glimmer(q,c,.009)*stepSoft(-.027,.007,phi-(L+L2)*nWater);', '''float m3=glimmer(q,c,.007)*stepSoft(-.027,.007,phi-(L+L2)*nWater);''')
rep('col+=glintC*(1.9*m1+1.34*m2+1.01*m3)*(.24+.76*stepSoft(1.,97.,control.x));', '''float k1=bell(phi/.023),k2=bell((phi-L*nWater)/.023),k3=bell((phi-(L+L2)*nWater)/.023);
    col+=glintC*((1.+2.8*k1)*m1+(.84+1.94*k2)*m2+(.71+1.81*k3)*m3)*(.24+.76*stepSoft(1.,97.,control.x));''')
p.write_text(s,encoding="utf-8")
