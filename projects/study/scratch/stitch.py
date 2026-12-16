"""A sentence can reuse the same dark spot that began as a plus."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import crossing as old
from paper import *
from ledger import rectclip
import types
def act(c,t,ton,style=1):
    if t<-.16:return
    rise=arrival(t,.27,.54)
    a=ease(t,.872,1.399,2.38)
    if style==1:
        xf(c,472.,539.,max(.01,rise*(1.-a)))
        rr(c,-66.,-15.,132.,30.,0,ton)
        rr(c,-15.,-66.,30.,132.,0,ton)
        c.restore()
        return
    if rise<=.00001:return
    fold=ease(t,.991,1.305,1.653)
    first=(686.18769,667.27694,34.32066)
    second=(790.48517,691.43297,59.09058)
    if style==2:
        x,y,h=hermite(t,[
           (.92,472.,539.,30.),(1.181,472.,573.,32.),(1.316,514.,591.,42.),
           (1.478,649.,592.,39.),(1.594,686.,639.,36.),(1.687,*first),
           (3.943,*first),(4.409,776.,656.,49.),(4.693,*second)])
    elif style==3:
        x,y,h=hermite(t,[
           (1.121,472.,539.,30.),(1.346,552.,587.,38.),
           (1.538,704.,618.,41.),(1.738,*first),
           (3.943,*first),(4.184,747.,628.,39.),(4.409,792.,651.,55.),(4.636,*second)])
    elif style==4:
        x,y,h=hermite(t,[
           (1.091,472.,539.,30.),(1.296,542.,612.,34.5),
           (1.519,686.,654.,36.),(1.686,*first),
           (3.981,*first),(4.312,755.,679.,49.),(4.607,*second)])
    elif style==5:
        x,y,h=hermite(t,[
           (1.09,472.,539.,30.),(1.26,523.,554.,34.5),
           (1.482,688.,580.,35.),(1.741,*first),
           (3.981,*first),(4.312,752.,584.,44.),(4.629,*second)])
    elif style>=6:
        fold=ease(t,1.076,1.327,1.635)
        if t<3.901:
            x,y,h=hermite(t,[
               (1.115,472.,539.,30.),(1.333,558.,572.,34.),
               (1.538,699.,632.,36.),(1.708,*first)])
        else:
            z=ease(t,3.901,4.797,1.7)
            p=step(z,.183,.82)
            x=mix(first[0]+80.*z,second[0]-82.*(1.-z),p)
            y=mix(first[1]-65.*z,second[1]+74.*(1.-z),p)
            h=mix(first[2],second[2],p)
    dx=-1003.*ease(t,5.51,6.206,2.21)
    xf(c,x+dx,y,max(.01,rise))
    h=.5*h
    w=mix(66.,h,fold)
    r=h*(ramp(fold,.55,1.) if style>=6 else fold)
    if fold>=1.:disk(c,0.,0.,h,ton)
    else:
        rr(c,-w,-h,2*w,2*h,r,ton)
        rr(c,-h,-w,2*h,2*w,r,ton)
    c.restore()
@lru_cache(None)
def edit(i):
    if i==0:return old
    code=(PROJECT/'crossing.py').read_text(encoding='utf-8')
    pre=code.index('    xf(c,472.')
    post=code.index('def comment(',pre)
    code=code[:pre]+code[post:]
    if i>1:
        code=code.replace("'pieces.'","'pieces'").replace("'area.'","'area'")
    code=code.replace('    else:lateral(c,t,ink)',f'        act(c,t,ink,{i})\n    else:lateral(c,t,ink)')
    m=types.ModuleType(f'crossing{i}')
    exec(code,m.__dict__)
    m.act=act
    return m
def render(c,event):
    i,t=event
    frame(c,960.,540.,1.92,(490.,540.))
    edit(i).turn(c,t)
    c.restore()
