"""Two frequency bands solve two independent contour deformations.

The camera can reframe a working instrument, but its transfer function remains
the same across the full performance, including the resumed take.
"""
from motion import *
import duet

def camera(f):
    b=smooth(f,1391,1432)
    cut=smooth(f,1471,1506)
    pass_=smooth(f,1543,1578)
    inside=smooth(f,1627,1667)
    reset=smooth(f,1694,1754)
    h=mix(619.44,672,b)
    h=mix(h,2370,cut)
    x=mix(975.16,397,b)-1720*350/960*cut
    y=mix(602,CY,b)
    x=mix(x,1506,pass_)
    h=mix(h,676,pass_)
    x=mix(x,CX,inside)
    h=mix(h,2154,inside)
    x=mix(x,CX,reset);y=mix(y,642,reset);h=mix(h,577,reset)
    gap=183*inside*(1-reset)
    return x,y,h,gap
def opposing(c,f,v,x,y,h):
    """Ink printed on two sides of the wings, with a clear register at every crossing."""
    if 1398<=f<1553:
        bass=Type('The bass pushes out.',110,1280,CY)
        leave=smooth(f,1540,1553)
        p0=mapxy(folds(v,1),x,y,h/960) if f>1470 else None
        for j,k in enumerate(('The bass','pushes out.')):
            p=bass.part(k)
            u=out(f,1399+j*9,1437+j*9)
            # The tracking shot pre-opens enough space for the widest
            # possible bass face. The wording never follows the beat.
            shift=(1-u)*136
            if f<1432:
                shift=max(shift,x+518*h/960+26-bass.left)
            p=mapxy(p,shift+113*leave,0)
            a=s(f,1401+j*9,1421+j*9)*(1-leave)
            if p0 is not None:
                with masked(c,p0,True):fill(c,p,INK,a)
                with masked(c,p0):fill(c,p,WHITE,a)
            else:
                partial(c,p,u,INK,a)
    if 1561<=f<1718:
        pin=Type('The highs pinch in.',123,mix(603,CX,smooth(f,1627,1667)),CY)
        t=out(f,1561,1584)
        pin.draw(c,INK,s(f,1562,1576)*(1-s(f,1709,1718)),dx=-102*(1-t))

@memo(1)
def titlecase_anchors():
    h=Type('h',190,0,0,align='r',baseline=0).p
    # Matched curves keep stem weight and counters open as the right stem
    # grows out of the shoulder. The two endpoints are genuine Inter outlines.
    stem=[(-89.53,-62),(-89.53,0),(-109.38,0),(-109.38,-138.23),
          (-89.53,-138.23),(-89.53,-79.41),(-89.53,-79.41)]
    up=[(-54,-79.41),(-19.85,-79.41),(-19.85,-138.23),(0,-138.23),(0,-99)]
    down=[(0,0),(-19.85,0),(-19.85,-62)]
    cross=[(-19.85-69.68*(i+1)/5,-62) for i in range(5)]
    target=stem+up+down+cross
    rows=[]
    for i,(verb,pts) in enumerate(h):
        if i>=len(target):break
        to=np.array(target[i])
        if verb==sk.Path.kQuad_Verb:
            start=np.array(target[i-1])
            rows.append((0,np.array([pts[1].x(),pts[1].y()]),(start+to)/2))
        rows.append((int(verb),np.array([pts[-1].x(),pts[-1].y()]),to))
    return rows
def titlecase(t):
    if t<.0001:return Type('h',190,0,0,align='r',baseline=0).p
    if t>.9999:return Type('H',190,0,0,align='r',baseline=0).p
    p=sk.Path()
    for i,(verb,frm,to) in enumerate(titlecase_anchors()):
        pt=mix(frm,to,t)
        if i==0:p.moveTo(*pt)
        elif verb==sk.Path.kLine_Verb:p.lineTo(*pt)
        elif verb==sk.Path.kQuad_Verb:p.quadTo(*handle,*pt)
        else:handle=pt
    p.close()
    return p
def hinge(c,f,old):
    r=Type('Hit play.',190,CX,169)
    e=smooth(f,1952,1982)
    j=smooth(f,1955,1972)
    release=smooth(f,2030,2066)
    if e>=1:
        r.draw(c,PAPER,dy=-285*release)
        return
    if e<=0:
        old.draw(c,PAPER)
        return
    head0=old.part((13,14))
    head1=r.part('H')
    x=mix(bounds(head0)[2],bounds(head1)[2],e)
    scale=mix(137/190,1,e)
    base=mix(old.base,r.base,e)
    h=mapxy(titlecase(j),x,base,scale)
    fill(c,h,PAPER)
    full=old.part((14,18))
    matched=r.part('it p')
    X=mix(bounds(full)[0],bounds(matched)[0],e)
    dx=X-bounds(matched)[0]*scale
    p=mapxy(matched,dx,base-r.base*scale,scale)
    fill(c,p,PAPER)
    left=old.part('And when you')
    right=old.part('ause?')
    old_gap=bounds(head0)[0]-bounds(left)[2]
    off=unit(f,1952,1966)**1.85
    p0=mapxy(left,bounds(h)[0]-bounds(left)[2]-old_gap-164*off,-38*off)
    fill(c,p0,PAPER,1-s(f,1952,1965))
    off=smooth(f,1952,1965)
    dx=bounds(p)[2]+bounds(right)[0]-bounds(full)[2]
    p1=mapxy(right,dx-bounds(right)[0]+16*off,-136*off)
    fill(c,p1,PAPER,1-off)
    on=out(f,1961,1983,2.4)
    dy=base-r.base*scale+122*(1-on)
    dx=bounds(p)[2]-bounds(matched)[2]*scale
    p2=mapxy(r.part('lay.'),dx,dy,scale)
    fill(c,p2,PAPER,s(f,1961,1974))
def question(c,f):
    one=Type('And when you hit pause?',137,CX,168)
    if f>=1952:
        hinge(c,f,one)
        return
    for j,k in enumerate(('And when','you hit','pause?')):
        u=out(f,1722+j*9,1766+j*8)
        sx=1-.12*(1-u)
        color1=PAPER if j<2 else color('#FF9772',PAPER,s(f,1911,1919))
        p=one.part(k)
        stretch(c,p,color1,CX,168,sx,sx,dy=-116*(1-u),a=s(f,1722+j*9,1746+j*8))
def strike(f,release=False):
    if not release:return tri(f,1901,1911,1925)
    return tri(f,1989,1998,2011)
def played(f):
    if f<1911:
        return replace(live(f),squash=.7*strike(f)),CX,642+22*strike(f),577
    if f<1998:
        t=smooth(f,1911,1924)
        depression=strike(f)+strike(f,True)
        v=Voice(play=1-t,skin=2,squash=.70*depression,open=.14*t)
        return v,CX+14*t,642+22*depression,mix(577,518,t)
    press=strike(f,True)
    level=live(f)
    t=smooth(f,1998,2007)
    v=replace(level,play=t,squash=.7*press-.09*tri(f,1998,2008,2020))
    h=knots(f,(1998,518),(2009,646,rushout),(2028,586),(2044,597),(2080,817,q))
    return v,CX+14*(1-t),642+22*press-102*smooth(f,2030,2073),h
def player(c,f):
    field(c,INK)
    if f<2068:question(c,f)
    v,x,y,h=played(f)
    if 1921<=f<=1998:
        stage(c,v,x,y,h,custom=PAPER)
    else:
        stage(c,v,x,y,h)
        # One short, contour-local ink switch. Nothing moves in the hold.
        if 1911<=f<1921 or 1998<f<2011:
            edge=s(f,1911,1921) if f<1980 else 1-s(f,1998,2011)
            with masked(c,front(mix(458,1499,edge),102)):
                stage(c,v,x,y,h,custom=PAPER)
    if 1792<=f<2046:
        t=smooth(f,1792,1873)
        p0=arc((1658,1146),(1567,703),(1057,657),t)
        n=s(f,1957,1980)
        k=s(f,2006,2046)
        a=hold(f,1792,1820,2008,2046)
        down=strike(f)+strike(f,True)
        cursor(c,p0[0]+18*n+127*k,p0[1]+13*n+192*k+11*down,1.58,a,down)
def show(c,f):
    if f<1391:duet.show(c,f);return
    if f>=1754:player(c,f);return
    field(c,PAPER if f<1718 else INK)
    if f<1410:duet.header(c,f)
    x,y,h,gap=camera(f)
    v=replace(live(f),spread=gap)
    stage(c,v,x,y,h)
    if f<1718:opposing(c,f,v,x,y,h)
    if f>=1718:question(c,f)
