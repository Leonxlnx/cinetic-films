"""Compare the closer lens, anti-aliased silk and contact footprint."""
from machine import *
root=P/'ref/early-fields'
file=P/'study.glsl'
save=root/'study-precaustic.txt'
if not save.exists():save.write_bytes(file.read_bytes())
x=save.read_text(encoding="utf-8-sig")
def sub(old,new):
    global x
    assert old in x,old
    x=x.replace(old,new)
sub('uniform float azimuth;','''uniform float azimuth,polish;
#define finesse sat(polish)
#define airy sat(polish-1.)''')
sub('''    vec3 R=lut(d,cosAir);
    vec2 roughness=flowA(p*2.7)*.006+flowB(u*.92)*.004;''','''    vec3 R=lut(d,cosAir);
    // Extremely sheared, subpixel contours average optically. The density
    // remains advected. This local footprint limits abrupt color reversal.
    if(style==0&&polish>0.){
        float spread=clamp(fwidth(d)*.313,0.,176.);
        vec3 neighbors=.5*(lut(max(1.,d-spread),cosAir)+lut(min(1394.,d+spread),cosAir));
        R=mix(R,neighbors,.61*finesse);
    }
    vec2 roughness=flowA(p*2.7)*.006+flowB(u*.92)*.004;
    if(style==0&&polish>0.){
        vec2 gentle=flowA(u*1.41+vec2(.031*time,.017*time))*.0052;
        gentle+=flowB(u*.93+vec2(.018*time,.013*time))*.00117;
        gentle+=flowA(p*.97)*.00077*extra.y;
        roughness=mix(roughness,gentle,finesse);
    }''')
sub('''    color+=vec3(.078,.14,.15)*gray*thin;''','''    if(style==0&&polish>0.){
        // Narrow daylight reflection from the flags on the back of the stage.
        float a=bell((tongue-.067)/.052)*bell((q.o.x-.103)/.44);
        vec3 silver=vec3(.77,.951,1.)*luma(color);
        color=mix(color,silver,.087*finesse+.081*airy);
        color*=1.-.154*finesse-.092*airy;
        color+=a*thin*vec3(.029,.042,.046)*(.6+.4*finesse);
    }
    color+=vec3(.078,.14,.15)*gray*thin;''')
sub('''    float lead=stepSoft(-.028,.018,t);''','''    float tight=.47*finesse+.11*airy;
    float lead=stepSoft(-.028*(1.-tight),.018*(1.-tight),t);''')
sub('''    float broad=stepSoft(-.061,.026,t);
    float diff=stepSoft(-.13,.052,t);
    float accent=bell((t-.012)/.031);''','''    float broad=stepSoft(-.061*(1.-tight),.026,t);
    float diff=stepSoft(-.13*(1.-tight),.052,t);
    float accent=bell((t-.012)/(.031*(1.-.38*tight)));''')
sub('''    float roll=.61+.73*accent+1.74*pulse;
    float echo=.54+.73*accent;''','''    core*=1.-.047*finesse;
    // Slit-lit filaments. Focus near each return without widening the path.
    if(polish>0.){
        float edge=bell((m-.87)/.088)+.61*bell((m+.69)/.127);
        float lane=.29*edge+.37*bell(m/.16);
        core+=lane*finesse;
        float modulation=.82+.17*sin(m*7.42+x*2.06-.305*time);
        band=mix(band,.43+.57*modulation,finesse*.63);
    }
    float roll=.61+.73*accent+1.74*pulse;
    float echo=(.54+.73*accent)*(1.-.19*finesse-.23*airy);''')
sub('''vec3 illuminate(View q){''','''float footprint(View q,vec3 spot,vec3 n,float r){
    vec2 toward=normalize(project(vec3(n.y,-n.x,0.)));
    vec2 v=q.scr-project(spot);
    float u=dot(toward,v);
    float w=dot(vec2(-toward.y,toward.x),v)+.42*u*u;
    float inside=bell(u/(r*3.1))*bell(w/(.16*r+q.pix));
    float lobe=bell(u/(5.2*r))*bell(w/(.51*r+q.pix));
    return .69*inside+.18*lobe;
}
vec3 illuminate(View q){''')
sub('''    float width=.0084*pow(2220./radius,.43);''','''    float width=.0084*pow(2220./radius,.43)*(1.-.191*finesse-.089*airy);''')
sub('''    together*=stepSoft(2.,39.,control.x);''','''    if(polish>0.){
        vec3 pathTint=mix(vec3(.638,.897,1.),vec3(.995,.951,.86),
                           sat((first.strength+soft1)/(raw+soft1+soft2+1.e-7)));
        vec3 rays=pathTint*(raw-dot12+soft1+soft2-softDot);
        vec3 overlapping=min(vec3(1.43),R*8.3)*(dot12+softDot);
        together=mix(together,.89*(rays+overlapping),finesse);
    }
    together*=stepSoft(2.,39.,control.x);''')
sub('''    return col*control.w;
}''','''    if(polish>0.){
        float a1=footprint(q,a,n1,.013)*(.12+1.14*k1)*stepSoft(-.014,.004,phi);
        float b1=footprint(q,b,n2,.010)*(.09+1.39*k2)*stepSoft(-.014,.004,phi-L*nWater);
        float c1=footprint(q,c,n3,.011)*(.06+1.24*k3)*stepSoft(-.014,.004,phi-(L+L2)*nWater);
        float sustain=stepSoft(.65,128.,control.x);
        vec3 textureLight=vec3(.89,.94,1.)*a1+vec3(.47,.871,1.)*(b1+c1);
        col+=textureLight*(.59*finesse+.84*airy)*sustain;
    }
    return col*control.w;
}''')
sub('''    vec3 result=vec3(0.);
    int n=(quality>=2)?2:1;''','''    vec3 result=vec3(0.);
    View mainLens=setup(xy);
    float outside=length(mainLens.o-C);
    float chord=length(mainLens.scr-project(C));
    if(style==0&&quality>=2&&polish>0.&&outside>.984&&chord<1.008){
        // Four rotated footprint samples on the upper colored return.
        // The beam and falloff have a larger native spatial bandwidth.
        vec2 dx=vec2(.125,.375)*pixel;
        vec2 dy=vec2(.375,-.125)*pixel;
        vec3 sumOfRays=illuminate(mainLens);
        vec3 c0=shell(setup(xy-dx));
        vec3 c1=shell(setup(xy+dx));
        vec3 c2=shell(setup(xy+dy));
        vec3 c3=shell(setup(xy-dy));
        vec3 c=transfer((c0+c1+c2+c3)*.25+sumOfRays);
        c=abyss(xy)+(1.-abyss(xy))*c;
        fragColor=vec4(dither(c,gl_FragCoord.xy),1.);
        return;
    }
    int n=(quality>=2)?2:1;''')
file.write_text(x,encoding='utf-8')
p=P/'study.py'
v=p.read_text(encoding='utf-8-sig')
if 'POLISH=' not in v:
    v=v.replace('PHI=.814','PHI=.814\nPOLISH=0.')
    v=v.replace('light=cam.level,shift=0.,seed=1,style=0,exposure=.985,','light=cam.level,shift=0.,seed=1,style=0,exposure=.985,polish=POLISH,')
    p.write_text(v,encoding='utf-8')
s=P/'studio.py'
v=s.read_text(encoding='utf-8-sig')
if 'polish=0.' not in v:
    v=v.replace('quality=1,backdrop=1., viewport=', 'quality=1,backdrop=1.,polish=0., viewport=')
    s.write_text(v,encoding='utf-8')
