"""Hand-composed transitions from the same S-seam as the two control halves."""
from reed import *
from dataclasses import replace
from rhythm import *

HI='#FFB340'
MELON='#FF4B36'
EMBERS='#C4105E'
def getpal(i):return TONE[i]
def solid(c,v):c.clear(ink(v))
def brandheat(x0,y0,x1,y1):
    return linear((x0,y0),(x1,y1),[HONEY,'#FF7030',RED,RUBY],[0,.24,.53,1])
def warm(path):
    l,t,r,b=bounds(path)
    return brandheat(l,t,r,b)
def folds(v,side):
    return rawpath(points(v,side))
def triangle(scale=1,x=0,y=0):
    a=sidepath(L0[:25])
    b=sidepath(R0[:25])
    a.reverseAddPath(b);a.close()
    # reverseAddPath starts a new contour. Use a single contour for interior masks.
    a=sidepath(np.r_[L0[:25],R0[23::-1]])
    a.close()
    return mapxy(a,x-18.5*scale,y,scale)
@memo(1)
def contours():
    parts=[];p=sk.Path()
    for verb,args in Type('p',144).p:
        pts=[(pt.x(),pt.y()) for pt in args]
        if verb==sk.Path.kMove_Verb:p.moveTo(*pts[0])
        if verb==sk.Path.kLine_Verb:p.lineTo(*pts[1])
        if verb==sk.Path.kQuad_Verb:p.quadTo(*pts[1],*pts[2])
        if verb==sk.Path.kCubic_Verb:p.cubicTo(*pts[1],*pts[2],*pts[3])
        if verb==sk.Path.kClose_Verb:
            p.close();parts.append(p);p=sk.Path()
    return sorted(parts,key=lambda p:-size(p)[0])
def tapped_p(text):
    """Build a deliberate play counter; leave every other glyph as shaped."""
    p=text.part('p')
    target=middle(p)
    outer,hole=contours()[:2]
    h=text.em/144
    u0,v0=middle(outer)
    u1,v1=middle(hole)
    x=target[0]+h*(u1-u0)+2*h
    y=target[1]+h*(v1-v0)
    aperture=triangle(48*h/960,x,y)
    parent=centered(outer,*target,h)
    return diff(parent,aperture),aperture,x,y
def s_curve(x,extent=145,phase=0,height=1080):
    p=sk.Path();mx=x+phase*extent*.4
    p.moveTo(x-extent*.18,-90)
    p.cubicTo(x-extent*1.35,height*.16,mx-extent*.67,height*.32,mx,height*.5)
    p.cubicTo(mx+extent*.66,height*.68,x+extent*1.3,height*.83,x+extent*.3,height+90)
    return p
def front(x,extent=145,phase=0,height=1080):
    p=s_curve(x,extent,phase,height)
    p.lineTo(-9000,height+90);p.lineTo(-9000,-90);p.close()
    return p
def bare(c,x,em,y,text,v=WHITE,a=1):
    r=Type(text,em,x,y);r.draw(c,v,a);return r
def travel(c,p,x,y,sc=1,sy=None,angle=0,invert=False):
    return masked(c,mapxy(p,x,y,sc,sy),invert)
def partial(c,path,t,v,a=1,direction=1,edge=28):
    """Mask a cluster as if cut open by the leading lip of the larger crease."""
    t=sat(t)
    if t<.001 or a<.002:return
    if t>.998:fill(c,path,v,a);return
    l,_,r,_=bounds(path)
    line=mix(l-edge*1.24,r+edge*1.24,t if direction>0 else 1-t)
    with masked(c,front(line,edge),direction<0):fill(c,path,v,a)
def swatch(c,t,base=PAPER,high=RUBY,grain=1,phase=0):
    """Draw a curved seam across screen, with two broad papers on its edge."""
    x=mix(-770,2420,t)
    if t<=0:return
    if t>=1:field(c,base);return
    s0=sin(pi*t)
    wipe(c,front(x+270*s0,247+phase*40),high)
    wipe(c,front(x+168*s0,218),linear((x-140,0),(x+380,1080),[HONEY,RED,RUBY]))
    wipe(c,front(x+93*s0,190),HONEY)
    wipe(c,front(x,164),base)
def stretch(c,path,v,x,y=CY,sx=1,sy=1,dx=0,dy=0,a=1):
    if sx<.0005 or sy<.0005:return
    with tx(c,x+dx,y+dy,sx,sy):
        c.translate(-x,-y);fill(c,path,v,a)
def signature_path():
    return Type('Rive',172,weight=490,tracking=-.021).p
@memo(1)
def ptr():
    return svg('M 0 0 L 1 36.2 L 9.3 28.1 L 16.9 44.1 L 23.4 41 L 15.9 25.6 L 28.5 25.6 Z')
def cursor(c,x,y,sc=1,a=1,press=0,light=False):
    if a<.002 or sc<.002:return
    with tx(c,x,y,sc*(1-.094*press)):
        p=ptr()
        fill(c,mapxy(p,0,2),'#000000',.24*a,5,3.8)
        fill(c,p,INK if light else WHITE,a,3)
        fill(c,p,PAPER if light else INK,a)
@memo(4)
def processed(variant):
    return np.load(M/f'feeds-{variant}.npy')
def feed(f,variant='A'):
    t=max(0,min(22498,f/60*500))
    i=int(t)
    fields=processed(variant)
    return tuple(map(float,mix(fields[:,1,i],fields[:,1,i+1],t-i)))
def live(f,weight=1,detail=1,mode='A'):
    """The same mapping is used in each scaled presentation of playback."""
    low,high=feed(f,mode)
    return Voice(play=1,bass=.70*low*weight,highs=.62*high*weight,open=.58*high*weight,
         sheen=(.22*high-.18*low)*weight,skin=2,detail=detail)
def combine(v1,v2,t):
    attrs={k:mix(val,v2.__dict__[k],t) for k,val in v1.__dict__.items() if k not in ('skin','mood')}
    return Voice(**attrs,skin=v1.skin if t<.5 else v2.skin,mood=v1.mood if t<.5 else v2.mood)
def pathgrad(c,shape,swatch,a=1):
    fill(c,shape,linear(tuple(bounds(shape)[:2]),tuple(bounds(shape)[2:]),swatch),a)
def matte(c,first,second,x,amp=126):
    first()
    with masked(c,front(x,amp)):second()
