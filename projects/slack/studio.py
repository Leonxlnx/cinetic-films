"""Shared drawing rules. All spatial and time values use 1920 × 1080 at 60 fps."""
from letters import *
from math import *
from contextlib import contextmanager
import numpy as np

W,H=1920,1080
CX,CY=W/2,H/2
PAPER=0xFFFBF4
MILK=0xF9F4EB
INK=0x301032
DEEP=0x25112B
PURPLE=0x48154D
BERRY=0xCE205B
TOMATO=0xFB5939
GOLD=0xFFC638
MINT=0x37B888
BLUE=0x0572C7
SKY=0x6FCCFF
PINK=0xFF92BD
HAY=0xFFE6A5
WHITE=0xFFFFFF
BLACK=0x18161A
UI=0x1D1C1D
SUB=0x616061
ACCENT=0x1264A3
GREEN=0x007A5A
C0=(INK,BLUE,BERRY,GOLD)

def sat(x):return max(0.,min(1.,x))
def u(t,a,b):return sat((t-a)/(b-a))
def prop(x):return x*x*(3-2*x)
def ease(t,a=0,b=1):return prop(u(t,a,b))
def ramp(t,a=0,b=1):
    v=u(t,a,b)
    return v*v*v*(10+v*(-15+v*6))
def power(t,a,b,p=3):return u(t,a,b)**p
def out(t,a,b,p=3):return 1-u(t,b,a)**p
def swing(t,a,b,apex=.47,cut=2.6,turn=3.1):
    v=u(t,a,b)
    at=turn*apex/(turn*apex+cut*(1-apex))
    if v<apex:return at*(v/apex)**cut
    return 1-(1-at)*((1-v)/(1-apex))**turn
def pop(t,a,b,strength=.085):
    p=u(t,a,b)
    return 1-(1-p)**3+strength*2*(1-p)*sin(pi*p)
def oscill(t,start,freq=18,rate=10,offset=0):
    p=max(0.,t-start)
    return sin(tau*p/freq+offset)*exp(-p/rate) if t>=start else 0
def bump(x):return exp(-x*x)
def mix(a,b,x):return a+(b-a)*x
def vblend(a,b,x):return tuple(mix(aa,bb,x) for aa,bb in zip(a,b))
def cubic(a,b,c,d,x):
    return tuple((1-x)**3*p+3*(1-x)**2*x*q+3*(1-x)*x*x*r+x**3*s for p,q,r,s in zip(a,b,c,d))

def rgb(c):
    return ((c>>16)&255,(c>>8)&255,c&255)
def blend(a,b,f):
    if f<=0:return a
    if f>=1:return b
    c=vblend(rgb(a),rgb(b),f)
    return round(c[0])<<16|round(c[1])<<8|round(c[2])
def stops(f,seq):
    i=min(len(seq)-2,int(sat(f)*(len(seq)-1)))
    return blend(seq[i],seq[i+1],(len(seq)-1)*sat(f)-i)
def path(commands,close=False):
    p=sk.Path()
    for i,coords in enumerate(commands):
        if not i:p.moveTo(*coords)
        elif len(coords)==2:p.lineTo(*coords)
        elif len(coords)==4:p.quadTo(*coords)
        else:p.cubicTo(*coords)
    if close:p.close()
    return p
def draw_style(tint,alpha=1,stroke=0,blur=0,rounds=True):
    p=paint(tint,alpha) if isinstance(tint,(int,str)) else sk.Paint(tint)
    if stroke:
        p.setStrokeWidth(stroke);p.setStyle(sk.Paint.kStroke_Style)
        if rounds:p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
    if blur>=.26:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,blur))
    return p
def linear(p,q,colors,positions=None):
    if p==q:return to_paint(colors[-1])
    pp=sk.Paint(AntiAlias=True)
    pp.setShader(sk.GradientShader.MakeLinear([p,q],[color(*c) if isinstance(c,tuple) else color(c) for c in colors],positions))
    return pp
def to_paint(c):return paint(c) if isinstance(c,int) else c
def grad_rad(x,y,r,colors,pos=None):
    p=sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeRadial((x,y),r,[color(*c) if isinstance(c,tuple) else color(c) for c in colors],pos))
    return p
@lru_cache(maxsize=24)
def diffuse(w,h,tint,r,alpha,blur):
    # A stationary Gaussian in the application's own coordinates. As its
    # camera scales it, the light falloff scales too. Blur once on transparent
    # material. Two or more source samples per sigma are retained even on
    # the narrowest of these large, soft contacts.
    scale=1. if blur>7. else 1.5
    pad=ceil(4.*blur+2.)
    wi=ceil((w+pad*2.)*scale)
    he=ceil((h+pad*2.)*scale)
    layer=sk.Surface(wi,he)
    g=layer.getCanvas()
    g.clear(sk.ColorTRANSPARENT)
    g.scale(scale,scale)
    q=sk.Rect.MakeXYWH(pad,pad,w,h)
    f=draw_style(tint,alpha,0,blur)
    if r:g.drawRoundRect(q,r,r,f)
    else:g.drawRect(q,f)
    return layer.makeImageSnapshot(),pad,wi/scale,he/scale

def box(c,x,y,w,h,tint,r=0,a=1,s=0,blur=0):
    if a<.002 or w<=0 or h<=0:return
    if blur>=3.2 and w*h>=1500. and not s and isinstance(tint,int):
        img,margin,width,height=diffuse(w,h,tint,r,a,blur)
        target=sk.Rect.MakeXYWH(x-margin,y-margin,width,height)
        c.drawImageRect(img,target,sk.SamplingOptions(sk.FilterMode.kLinear))
        return
    q=sk.Rect.MakeXYWH(x,y,w,h)
    f=draw_style(tint,a,s,blur)
    if r:c.drawRoundRect(q,r,r,f)
    else:c.drawRect(q,f)
def disc(c,x,y,r,tint,a=1,s=0,blur=0):
    if r<=0 or a<.002:return
    c.drawCircle(float(x),float(y),float(r),draw_style(tint,a,s,blur))
def mark(c,points,tint,s=0,a=1,blur=0):
    if a<.002:return
    p=path(points,s==0) if isinstance(points,(tuple,list)) else points
    c.drawPath(p,draw_style(tint,a,s,blur))
def line(c,p,q,tint,s,a=1,blur=0,rounds=True):
    if a<.002 or s<.01:return
    c.drawLine(*p,*q,draw_style(tint,a,s,blur,rounds))
def crop(c,x,y,w,h,r=0,aa=True):
    rect=sk.Rect.MakeXYWH(x,y,w,h)
    if r:c.clipRRect(sk.RRect.MakeRectXY(rect,r,r),doAntiAlias=aa)
    else:c.clipRect(rect,doAntiAlias=aa)
def rec(x,y,w,h,r=0):
    p=sk.Path()
    return p.addRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r)
@contextmanager
def save(c,x=0,y=0,z=1,angle=0,origin=(0,0),zy=None):
    c.save()
    if x or y:c.translate(x,y)
    if angle:c.rotate(angle)
    if z!=1 or zy is not None:c.scale(z,z if zy is None else zy)
    if origin!=(0,0):c.translate(-origin[0],-origin[1])
    try:yield c
    finally:c.restore()

def page(w=W,h=H,scale=.5,paper=PAPER):
    s=sk.Surface(max(1,round(w*scale)),max(1,round(h*scale)))
    c=s.getCanvas();c.scale(scale,scale)
    if paper is None:c.clear(sk.ColorTRANSPARENT)
    else:c.clear(color(paper))
    return s,c
def export(s,file):
    target=Path(file)
    target.parent.mkdir(parents=True,exist_ok=True)
    s.makeImageSnapshot().save(str(target),sk.kPNG)
    return target
def printline(c,l,x,y,tint=INK,a=1,z=1,angle=0,blur=0,base='middle',align='center',zy=None):
    if a<.002 or z<=0:return
    with save(c,x,y,z,angle,zy=zy):
        c.translate(*l.offset(0,0,align,base))
        mark(c,l.path,tint,a=a,blur=blur)
def title(t,size=127,weight=511,face='onest',tracking=-.033,word=.008):
    return shape(t,size,weight,face,tracking,36,word)
def ui(c,text,x,y,size=15,weight=400,tint=UI,align='left',base='middle',a=1):
    l=interface(text,size,weight)
    printline(c,l,x,y,tint,a,base=base,align=align)
    return l
