"""Optical comparison of punctuation as it leaves the text."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import incipit,recall,crossing
from paper import *

@lru_cache(None)
def punctuation(s,k):
    # Inter's question and full stop both end with eight quadratics,
    # beginning at the lower cardinal point. Retain the individual
    # controls of the glyph even after it starts to move.
    q=textshape(s,k)
    if q.getVerbs()[-10:]!=[sk.Path.kMove_Verb]+[sk.Path.kQuad_Verb]*8+[sk.Path.kClose_Verb]:
        raise ValueError(f'Unexpected punctuation outline in {k}')
    v=q.getPoints(q.countPoints())[-17:]
    x0=min(p.x() for p in v);x1=max(p.x() for p in v)
    y0=min(p.y() for p in v);y1=max(p.y() for p in v)
    cx=.5*(x0+x1);cy=.5*(y0+y1)
    co=tuple(((q.x()-cx)/(x1-cx),(q.y()-cy)/(y1-cy)) for q in v)
    return co,cx,cy,x1-cx,y1-cy
def roundmark(s,k,x,y,w,h,r=1.):
    # Same eight arcs. Adjacent pairs separate to admit the four
    # straight portions of the new shape.
    co,*_=punctuation(s,k)
    a=.5*w;b=.5*h
    d=r*min(a,b)
    if d<=.000001:
        q=sk.Path();q.addRect(rect(x-a,y-b,w,h))
        return q
    q=sk.Path()
    for j,(sx,sy) in enumerate([(-1,1),(-1,-1),(1,-1),(1,1)]):
        ox=x+(a-d)*sx;oy=y+(b-d)*sy
        def at(i):
            u,v=co[4*j+i]
            return ox+u*d,oy+v*d
        if not j:q.moveTo(*at(0))
        else:q.lineTo(*at(0))
        q.quadTo(*at(1),*at(2))
        q.quadTo(*at(3),*at(4))
    q.close()
    return q
def period(c,t,ton):
    rise=arrival(t,.27,.54)
    if rise<=.00001:return
    q=ease(t,1.076,1.327,1.635)
    x,y,h=crossing.punctuation(t)
    xf(c,x,y,rise)
    w=mix(132.,h,q)
    r=ramp(q,.55,1.)
    p=roundmark('.','Strong',0.,0.,w,h,r)
    if q<1.:p.addPath(roundmark('.','Strong',0.,0.,h,w,r))
    c.drawPath(p,paint(ton))
    c.restore()
def mark(c,t):
    x,y,k,theta,v=incipit.lens(t)
    a=incipit.DOT_X+.8*v
    b=incipit.DOT_Y+.6*v
    diameter=incipit.RADIUS*2.
    p=ease(t,3.115,incipit.UI_CUT,1.634)
    w=mix(diameter,incipit.ENTRANCE[2]*5./k,p)
    h=mix(diameter,incipit.ENTRANCE[2]*76./k,p)
    dot=roundmark('?','Semibold',0.,0.,w,h,1.-p)
    r=-atan2(4.,3.)*(1.-ramp(t,2.73,3.115))
    dot.transform(sk.Matrix.MakeAll(cos(r),-sin(r),a,sin(r),cos(r),b,0.,0.,1.))
    c.drawPath(dot,paint(WHITE))
    setclip(c,polygon(incipit.COUNTER))
    c.drawPath(dot,paint(0x0D0D0D))
    c.restore()
def pieces(c,t,shift):
    c.clear(color(PAPER))
    xf(c,2.,-36.,1.95)
    c.translate(-18.,-237.)
    old=crossing.PIECES
    crossing.PIECES=(old[0]+shift,*old[1:])
    try:
        if t<1.53:crossing.equation(c,t)
        if 1.18<t<6.228:crossing.comment(c,t)
        if shift<0.:crossing.join(c,t,BLACK)
        else:period(c,t,BLACK)
    finally:crossing.PIECES=old
    c.restore()
def comparison(c,val):
    t,style=val
    if t<0.:
        return pieces(c,-t,style)
    prior=incipit.pointmark
    if style:incipit.pointmark=mark
    try:incipit.incipit(c,t)
    finally:incipit.pointmark=prior
def period_sizes(c,val):
    t,focus,style=val
    c.clear(color(PAPER))
    x,y,h=crossing.punctuation(t)
    frame(c,960.,540.,focus,(x,y))
    if style:period(c,t,BLACK)
    else:crossing.join(c,t,BLACK)
    c.restore()
