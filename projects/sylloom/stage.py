"""Drawing and timing helpers for Sylloom. All coordinates in a fixed film field."""
from lettering import *
from timing import *
import numpy as np
from math import hypot,atan2,pi,sin,cos,exp,sqrt,floor,ceil
from contextlib import contextmanager

W,H=1920,1080
PAPER='f7f5f2'
SNOW='fffefa'
INK='261931'
MULBERRY='482064'
PURPLE='6735c7'
VIOLET='885be2'
LILAC='c6afff'
# The same deep violet reads on both the lilac stage and pale paper.
LILAC_INK='5729ae'
MIST='e9dfff'
YOLK='ffce55'
BUTTER='ffe49f'
CLAY='e67534'
SOFT='8b7b90'
GRID='dcd6df'
DEEP='1d1228'

def clamp(q,a=0,b=1):return a if q<a else b if q>b else q
def unit(t,a,b):return clamp((t-a)/(b-a))
def u(t,a=0,b=1):
    q=unit(t,a,b);return q*q*(3-2*q)
def ease5(t,a=0,b=1):
    q=unit(t,a,b);return q*q*q*(10+q*(-15+6*q))
def press(t,a,b,p=3):return unit(t,a,b)**p
def land(t,a,b,p=3):return 1-(1-unit(t,a,b))**p
def biased(t,a,b,h=.16):
    q=unit(t,a,b)
    if q<=h: return q*q/h
    return 1-((1-q)/(1-h))**2*(1-h)
def lerp(a,b,q):return a+q*(b-a)
def tween(t,a,b,x,y):return lerp(x,y,u(t,a,b))
def knots(t,*values):
    if t<values[0][0]:return values[0][1]
    for (a,x),(b,y) in zip(values,values[1:]):
        if t<b:return tween(t,a,b,x,y)
    return values[-1][1]
def plateau(t,a,b,c,d):
    return u(t,a,b)*(1-u(t,c,d))
def beat(t,hit,b=7,d=17):
    return u(t,hit-b,hit)*(1-u(t,hit,hit+d))
def hop(t,a,b):return sin(pi*unit(t,a,b))
def rgb(c):
    c=color(c)
    return ((c>>16)&255,(c>>8)&255,c&255)
def blend(a,b,q):
    if q<=0:return a
    if q>=1:return b
    x,y,z=[round(lerp(i,j,q)) for i,j in zip(rgb(a),rgb(b))]
    return (255<<24)+(x<<16)+(y<<8)+z
def grad(c,a,b,colors,stops=None,alpha=1):
    p=ink('fffefa',alpha)
    shader=sk.GradientShader.MakeLinear([a,b],[color(v)for v in colors],stops)
    p.setShader(shader)
    return p

def curve(*coords):
    p=sk.Path()
    for arg in coords:
        if arg is None:p.close()
        elif len(arg)==2:
            if p.isEmpty():p.moveTo(*arg)
            else:p.lineTo(*arg)
        elif len(arg)==4:p.quadTo(*arg)
        elif len(arg)==6:p.cubicTo(*arg)
    return p

def line(c,p,col,width=2,a=1,cap='round',join='round'):
    if a<.0009 or width<.02:return
    q=ink(col,a,Style=sk.Paint.kStroke_Style,StrokeWidth=width)
    q.setStrokeCap({'round':sk.Paint.kRound_Cap,'butt':sk.Paint.kButt_Cap,'square':sk.Paint.kSquare_Cap}[cap])
    q.setStrokeJoin({'round':sk.Paint.kRound_Join,'miter':sk.Paint.kMiter_Join,'bevel':sk.Paint.kBevel_Join}[join])
    c.drawPath(p,q)
def segment(c,l,t,r,b,col,width=2,a=1,cap='round'):
    line(c,curve((l,t),(r,b)),col,width,a,cap)
def dot(c,x,y,r,col,a=1):
    if r>.002 and a>.001:c.drawCircle(x,y,r,ink(col,a))
def disk(c,x,y,w,h,col,a=1):
    if min(w,h)>.002 and a>.001:c.drawOval(sk.Rect.MakeXYWH(x-w/2,y-h/2,w,h),ink(col,a))
def square(l,t,r,b,rad=0):
    p=sk.Path()
    if rad>0:p.addRoundRect(sk.Rect.MakeLTRB(l,t,r,b),rad,rad)
    else:p.addRect(sk.Rect.MakeLTRB(l,t,r,b))
    return p
def rect(c,l,t,r,b,col,rad=0,a=1):
    if min(r-l,b-t)>.002 and a>.001:
        if rad>0:c.drawRoundRect(sk.Rect.MakeLTRB(l,t,r,b),rad,rad,ink(col,a))
        else:c.drawRect(sk.Rect.MakeLTRB(l,t,r,b),ink(col,a))

def wash(c,col,a=1):rect(c,-20,-20,W+20,H+20,col,0,a)
def cut(p,other): return sk.Op(p,other,sk.PathOp.kDifference_PathOp)
def join(p,other): return sk.Op(p,other,sk.PathOp.kUnion_PathOp)
def meet(p,other): return sk.Op(p,other,sk.PathOp.kIntersect_PathOp)

@contextmanager
def local(c,x=0,y=0,s=1,z=None,angle=0):
    c.save()
    c.translate(x,y)
    if angle:c.rotate(angle)
    c.scale(s,s if z is None else z)
    try:yield c
    finally:c.restore()

@contextmanager
def mask(c,p,invert=False):
    c.save()
    c.clipPath(p,sk.ClipOp.kDifference if invert else sk.ClipOp.kIntersect,True)
    try:yield c
    finally:c.restore()
@contextmanager
def crop(c,l,t,r,b,aa=False):
    c.save()
    c.clipRect(sk.Rect.MakeLTRB(l,t,r,b),sk.ClipOp.kIntersect,aa)
    try:yield c
    finally:c.restore()

def mod(c,path,x=0,y=0,s=1,z=None,angle=0,alpha=1,col=INK):
    b=path.computeTightBounds()
    with local(c,b.centerX()+x,b.centerY()+y,s,z,angle): 
        c.translate(-b.centerX(),-b.centerY())
        paint(c,path,col,alpha)
def pivot(c,path,cx,cy,x=0,y=0,s=1,z=None,angle=0,alpha=1,col=INK):
    with local(c,cx+x,cy+y,s,z,angle):
        c.translate(-cx,-cy);paint(c,path,col,alpha)
def arcseg(p,a=0,b=1):
    m=sk.PathMeasure(p,False,4)
    d=m.getLength()
    out=sk.Path()
    if b>a:m.getSegment(a*d,b*d,out,True)
    return out

def still(draw,name,size=1,w=W,h=H):
    guard.budget(P,10)
    s=sk.Surface(round(w*size),round(h*size))
    c=s.getCanvas();c.scale(size,size)
    draw(c)
    img=s.makeImageSnapshot()
    path=P/'proof'/name
    img.save(str(path),sk.kPNG)
    return path
