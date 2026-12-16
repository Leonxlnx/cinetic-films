"""Spare, imperfect printed shapes. Every path is original."""
from press import *
import re

@lru_cache(1024)
def trace(d):
    """Absolute M L C Q Z paths. Repeated coordinate sets omit the command."""
    tok=re.findall(r'[MLCQZ]|[-+]?(?:\d+(?:\.\d*)?|\.\d+)',d)
    q=sk.Path()
    j=0;cmd=''
    while j<len(tok):
        if tok[j] in 'MLCQZ':
            cmd=tok[j];j+=1
        if cmd=='Z':
            q.close();cmd=''
            continue
        n={'M':2,'L':2,'C':6,'Q':4}[cmd]
        {'M':q.moveTo,'L':q.lineTo,'C':q.cubicTo,'Q':q.quadTo}[cmd](*map(float,tok[j:j+n]))
        if cmd=='M':cmd='L'
        j+=n
    return q
@lru_cache(128)
def rough(amount):
    return sk.DiscretePathEffect.Make(max(2,amount*5),amount,1967)
def daub(c,d,col=INK,r=.44,w=0,o=1):
    p=paint(col,o,w)
    if r:p.setPathEffect(rough(r))
    c.drawPath(trace(d) if isinstance(d,str) else d,p)
def print_path(c,d,fill=BONE,line=INK,w=5,r=.46):
    daub(c,d,fill,r)
    if w:daub(c,d,line,r,w)
def nib(c,d,w=4,col=INK,r=.32):
    daub(c,d,col,r,w)
def oval(c,x,y,rx,ry,col=INK,deg=0):
    xf(c,x,y,1,deg)
    c.drawOval(rect(-rx,-ry,2*rx,2*ry),paint(col))
    c.restore()
def tuft(c,x,y,w,h,ang,col=INK):
    xf(c,x,y,w,ang,h)
    daub(c,'M 0 0 Q -1 -.5 .05 -1 Q 1 -.4 0 0Z',col,0)
    c.restore()
def speckle(c,d,bounds,count,col,width=1.4,seed=52):
    rng=np.random.default_rng(seed)
    q=trace(d)
    x,y,a,b=bounds
    c.save();c.clipPath(q)
    p=paint(col)
    for X,Y,r in rng.random((count,3)):
        c.drawCircle(float(mix(x,a,X)),float(mix(y,b,Y)),float((r+.13)*width),p)
    c.restore()
def local_plate(s,name,box,draw,scale=2.,refresh=False):
    x,y,w,h=box
    def origin(c):
        c.translate(-x,-y)
        draw(c)
    return s.plate(name,w,h,origin,scale=scale,refresh=refresh)
def cut(s,name,box,draw,z,scale=2.,refresh=False,**kw):
    p=local_plate(s,name,box,draw,scale,refresh=refresh)
    s.card(p,box[0],box[1],z,anchor=(0,0),**kw)
    return p

