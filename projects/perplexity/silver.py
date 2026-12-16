"""Three thickness profiles for the back of the ruptured film."""
from machine import *
src=P/'orb.glsl'
save=P/'ref/tear-b.txt'
if not save.exists():save.write_bytes(src.read_bytes())
x=save.read_text(encoding="utf-8-sig")
x=x.replace('''backD=clamp(depthNm(uv,z)-26.+47.*h2.border+26.*n2.y,4.,1300.);''','''float rearNm=depthNm(uv,z)-26.+47.*h2.border+26.*n2.y;
        float glaze=sat(extra.y);
        float nearBlack=sat(extra.y-1.);
        float local=124.+(rearNm-448.)*.288;
        local+=10.*sin(4.6*z.x+1.3*z.y+.19*tt);
        float cool=92.+(rearNm-448.)*.195+7.*z.y;
        cool+=32.*sin(5.*z.y+4.*z.x);
        cool+=52.*h2.border;
        backD=clamp(mix(rearNm,mix(local,cool,nearBlack),glaze),4.,1300.);''')
x=x.replace('''        wet+=vec3(.027,.031,.034)*key;''','''        wet+=vec3(.027,.031,.034)*key;
        wet*=mix(vec3(1.),vec3(.69,.907,1.116),sat(extra.y));
        wet*=1.-.19*sat(extra.y-1.);
        wet=mix(wet,luma(wet)*vec3(.74,.97,1.128),.29*sat(extra.y));''')
src.write_text(x,encoding='utf-8')
ff=P/'finale.py'
c=ff.read_text(encoding='utf-8-sig')
if 'REAR=' not in c:
    c=c.replace('SYMBOL_W=194.','SYMBOL_W=194.\nREAR=0.')
    c=c.replace('smooth(f,2382.,2480.),0.,0.,0.','smooth(f,2382.,2480.),REAR,0.,0.')
    ff.write_text(c,encoding='utf-8')
