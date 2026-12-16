"""The two artboards. The same geometry drives canvas, interaction and presentation."""
from common import *

WIDTH=1920.
HEIGHT=1080.
ORB=(1476.,477.,352.)
DROP=(384.,602.,297.)
OFFSET=(2730.,382.)
FIRST=(18.,39.,-9.)
LAST=(18.,39.,121.)

def badge(c,x,y,sz,ink):
    # A two-panel ball cut through three speeding lanes.
    xf(c,x,y,sz/100.)
    c.skew(-.19,0.)
    for j in range(3):
        path(c,[(-68+j%2*14,-31+25*j),(-41+j%2*12,-31+25*j),(-45+j%2*12,-18+25*j),(-72+j%2*14,-18+25*j)],0,ink,closed=True)
    p=sk.Path().moveTo(-32,2).cubicTo(-32,-26,-13,-43,12,-43).cubicTo(32,-43,47,-31,51,-13).cubicTo(6,-41,18,40,-32,7).close()
    c.drawPath(p,paint(ink))
    p=sk.Path().moveTo(53,-2).cubicTo(53,26,34,43,9,43).cubicTo(-11,43,-26,31,-30,17).cubicTo(15,41,4,-40,53,-5).close()
    c.drawPath(p,paint(ink));c.restore()

def court_layers(p):
    """Geometric source shared by the film and optional matched SVG files."""
    base=tint(COURT,CLAY,p)
    stops=[(tint(0x037AFF,0xFF9161,p),.57),(base,.25),(tint(0x090CA2,0xD51C14,p),.6)]
    ruleX=mix(1508,413,p)
    rules=[('Lower',-20-1960.*p,915,1960,24,1.-p),
           ('Upper',1940.-1960.*p,145,1960,24,p),
           ('Vertical',ruleX-12,mix(-7,157,p),24,mix(936,940,p),1.)]
    return base,stops,rules

def headings(p,open_up=1.):
    return [('SERVE',mix(58,2070,p)-(1.-open_up)*728.,170,1082,646,CHALK,-.010,.084),
            ('ACE',mix(-1390,709,p),255,1097,646,CHALK,-.008,.09)]

def imprint(c):
    badge(c,126.,86.,75,CHALK)
    txt(c,'Open Court',198.,86.,62,CHALK,'Heavy',-.053,0)
    txt(c,'Sunday Singles',1842.,988.,46,CHALK,'Semibold',-.039,1.)

def score(c,j,o=1.):
    x,y,num=[(73,988,'01'),(1646,82,'02')][j]
    txt(c,num,x,y,52,CHALK,'Heavy',-.047,0,o=o)
    line(c,x+91,y+18,x+106,y-18,3,CHALK,o)
    txt(c,'02',x+135,y,52,CHALK,'Text',-.039,0,o=o)

def cloth(c,p,open_up=1.):
    """Fixed structure and a sliding strip with two overscale type layers."""
    base,stops,rules=court_layers(p)
    rr(c,0,0,1920,1080,i=base)
    gradient(c,0,0,1920,1080,stops,(300,-120),(1450,1250))
    for _,x,y,w,h,o in rules:rr(c,x,y,w,h,i=CHALK,o=o)
    if open_up>0:
        for value in headings(p,open_up):stamp(c,*value)
        imprint(c)
        score(c,0,1.-p)
        score(c,1,p)

def halos(x,y,r,blue=1.,opacity=1.,hover=1.):
    ink=tint(0x4C0500,0x000634,blue)
    d=mix(.16,.27,hover)
    return [('Cast',x+r*d,y+r*(d+.1),r*1.52,r*1.18,ink,.42*opacity,24,[(0,1),(.26,.86),(.51,.56),(.79,.12),(1,0)]),
            ('Core',x+r*d*.7,y+r*(d+.08),r*1.08,r*1.04,ink,.43*opacity,24,[(0,1),(.48,.98),(.72,.93),(.9,.6),(1,.05)])]
def shade(c,x,y,r,blue=1.,opacity=1.,hover=1.):
    for _,*args in halos(x,y,r,blue,opacity,hover):oval(c,*args)

def poster(g,p,cx,cy,z,transition=None,body=True,open_up=1.,shadow=1.,clip_art=True,base_only=False):
    """Place top-left of artboard at (cx,cy). All units are 1920x1080 gate units."""
    if cx>1921 or cy>1081 or cx+1920*z<0 or cy+1080*z<0:return
    c=g.c
    xf(c,cx,cy,z)
    if clip_art:box(c,0,0,1920,1080)
    cloth(c,p,open_up=open_up)
    g.paper(cx,cy,z)
    x,y,r=(mix(i,j,p) for i,j in zip(ORB,DROP))
    u,v,w=(mix(i,j,p) for i,j in zip(FIRST,LAST))
    if transition is not None:
        x,y,r,u,v,w=transition
    if shadow:shade(c,x,y,r,1-p,shadow)
    c.restore()
    if body:
        crop=(cx,cy,cx+1920*z,cy+1080*z) if clip_art else (-4000.,-4000.,4000.,4000.)
        g.ball(cx+x*z,cy+y*z,r*z,ax=u,ay=v,az=w,crop=crop,blue=1-p)

def study(g,b):
    if b<2:poster(g,b,0,0,1.)
    else:
        g.c.clear(color(PAPER))
        z=.385
        x=(1920-(1920+OFFSET[0])*z)*.5
        y=(1080-(1080+OFFSET[1])*z)*.5
        poster(g,0,x,y,z)
        poster(g,1,x+z*OFFSET[0],y+z*OFFSET[1],z)
