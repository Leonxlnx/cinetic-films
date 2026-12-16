"""Vector drawing, real HarfBuzz advances and optically positioned brand assets."""
from machine import *
from dataclasses import dataclass
from functools import lru_cache, cached_property
from contextlib import contextmanager
import math
from math import sin,cos,pi,sqrt,exp,log
import numpy as np
from PIL import Image
import skia as sk
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path

PAPER='#fcfbf9'
TILE='#f5f4f2'
HAIR='#e7e5e2'
INK='#282620'
MUTE='#787772'
FAINT='#9b9a96'
LINK='#146d73'
LINKFILL='#dbe9e8'
SNOW='#faf8f5'
WHITE='#ffffff'
FONT='hankengrotesk'

def sat(x):return max(0.,min(1.,x))
def mix(a,b,x):return a+(b-a)*x
def norm(f,a,b):return sat((f-a)/(b-a))
def smooth(f,a=0,b=1):
    x=norm(f,a,b)
    return x*x*(3-2*x)
def ease(f,a=0,b=1,k=2.15):
    x=norm(f,a,b)
    return x**k/(x**k+(1-x)**k)
def out(f,a=0,b=1,k=3):return 1-(1-norm(f,a,b))**k
def enter(f,a=0,b=1,k=3):return norm(f,a,b)**k
def geol(a,b,t):return a*(b/a)**t
def triangle(f,a,b,c):return smooth(f,a,b)*(1-smooth(f,b,c))
def bez2(a,b,c,t):return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def bez3(a,b,c,d,t):return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
def pulse(f,start,mid,end):
    return triangle(f,start,mid,end)
def step_at(f,pairs,func=smooth):
    value=pairs[0][1]
    for i, (start,s) in enumerate(pairs[:-1]):
        end,e=pairs[i+1]
        if f<=end:return mix(s,e,func(f,start,end))
    return pairs[-1][1]
@lru_cache(maxsize=256)
def rgb(code):
    if isinstance(code,str):
        h=code.lstrip('#')
        n=int(h if len(h)>3 else ''.join(c+c for c in h),16)
        return (n>>16)&255,(n>>8)&255,n&255
    return code
def color(code,a=1):
    r,g,b=rgb(code)
    return sk.ColorSetARGB(int(sat(a)*255+.5),int(r),int(g),int(b))
def tint(A,B,v):return tuple(round(mix(x,y,v)) for x,y in zip(rgb(A),rgb(B)))
def paint(code=INK,a=1,stroke=0,blur=0):
    p=sk.Paint(Color=color(code,a),AntiAlias=True)
    if stroke>0:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    if blur>0:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
    return p
def xywh(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rr(x,y,w,h,r=0):return sk.RRect.MakeRectXY(xywh(x,y,w,h),r,r)
@lru_cache(maxsize=10)
def penumbra(w,h,r,col,b):
    # The only low-frequency raster here is a blurred shadow mask.
    # A 4 px sigma on this auxiliary plate is over Nyquist even for the
    # reduced shoulder. Actual type, rules and corners remain vectors.
    z=min(1.,4.18/b)
    pad=3.41*b+1./z
    U=math.ceil((w+2.*pad)*z)
    V=math.ceil((h+2.*pad)*z)
    ss=sk.Surface(U,V)
    cc=ss.getCanvas()
    cc.clear(sk.ColorTRANSPARENT)
    cc.scale(z,z)
    q=paint(col,1.,0.,b)
    cc.drawRoundRect(xywh(pad,pad,w,h),r,r,q)
    return ss.makeImageSnapshot(),pad,U/z,V/z
def rect(c,x,y,w,h,col=INK,r=0,a=1,s=0,b=0):
    if a<=0 or h<=0 or w<=0:return
    if b>=4. and not s:
        mask,pad,w0,h0=penumbra(float(w),float(h),float(r),col,float(b))
        brush=sk.Paint(Alphaf=sat(a))
        c.drawImageRect(mask,xywh(x-pad,y-pad,w0,h0),sk.SamplingOptions(sk.FilterMode.kLinear),brush)
        return
    q=paint(col,a,s,b)
    if r:c.drawRoundRect(xywh(x,y,w,h),r,r,q)
    else:c.drawRect(xywh(x,y,w,h),q)
def disc(c,x,y,r,col=INK,a=1,s=0,b=0):
    if a>0 and r>0:c.drawCircle(x,y,r,paint(col,a,s,b))
def line(c,x,y,u,v,col=INK,s=1,a=1):
    if a>0:c.drawLine(x,y,u,v,paint(col,a,s))
def poly(c,points,col=INK,s=1,a=1,close=False):
    if a<=0:return
    p=sk.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:p.lineTo(*pt)
    if close:p.close()
    c.drawPath(p,paint(col,a,s))
def grad(c,x,y,w,h,p0,p1,colors,pos=None,r=0):
    p=sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeLinear([p0,p1],[color(co,al) if isinstance(co,str) else color(co,al) for co,al in colors],pos))
    c.drawRoundRect(xywh(x,y,w,h),r,r,p)
@contextmanager
def local(c,x=0,y=0,z=1,ang=0,sx=1,sy=1):
    c.save()
    c.translate(x,y)
    if ang:c.rotate(ang)
    c.scale(z*sx,z*sy)
    try:yield
    finally:c.restore()
@contextmanager
def crop(c,x,y,w,h,r=0):
    c.save()
    if r:c.clipRRect(rr(x,y,w,h,r),doAntiAlias=True)
    else:c.clipRect(xywh(x,y,w,h),doAntiAlias=True)
    try:yield
    finally:c.restore()
@contextmanager
def alpha(c,v,bounds=None):
    if v>=1:
        yield
        return
    if v<=0.:
        c.save()
        c.clipRect(xywh(0,0,0,0))
    else:
        box=xywh(*bounds) if bounds is not None else None
        c.saveLayerAlpha(box,round(255*sat(v)))
    try:yield
    finally:c.restore()
def image(a,copy=True):
    return sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kUnpremul_AlphaType,copy=copy)
def readpic(p):
    return sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(p)))
@lru_cache(maxsize=36)
def picture(filename):
    return readpic(P/filename)
def place(c,img,x,y,w,h,r=0,a=1,linear=False):
    if a<=0 or w<=0 or h<=0:return
    p=sk.Paint(AntiAlias=True,Alphaf=sat(a))
    sampler=sk.SamplingOptions(sk.FilterMode.kLinear) if linear else sk.SamplingOptions(sk.CubicResampler.Mitchell())
    if r:c.save();c.clipRRect(rr(x,y,w,h,r),doAntiAlias=True)
    c.drawImageRect(img,xywh(x,y,w,h),sampler,p)
    if r:c.restore()
class Pen(BasePen):
    def __init__(self):
        super().__init__(None)
        self.path=sk.Path()
    def _moveTo(self,p):self.path.moveTo(*p)
    def _lineTo(self,p):self.path.lineTo(*p)
    def _curveToOne(self,p,q,r):self.path.cubicTo(*p,*q,*r)
    def _qCurveToOne(self,p,q):self.path.quadTo(*p,*q)
    def _closePath(self):self.path.close()
    def _endPath(self):pass
@lru_cache(maxsize=128)
def vector(d):
    p=Pen();parse_path(d,p);return p.path
def drawpath(c,d,col=INK,a=1,s=0):
    if a>0:c.drawPath(vector(d) if isinstance(d,str) else d,paint(col,a,s))
@lru_cache(maxsize=6)
def actual_logo(part):
    from xml.etree import ElementTree as ET
    name='assets/perplexity-'+part+'-offwhite.svg'
    tags=ET.parse(name).getroot()
    path=sk.Path()
    for el in tags.iter():
        if el.tag.endswith('path'):path.addPath(vector(el.attrib['d']))
    return path,path.computeTightBounds()
def mark(c,x,y,width,part="symbol",col=INK,a=1):
    if a<=0:return
    path,bbox=actual_logo(part)
    with local(c,x,y,width/bbox.width()):
        c.translate(-bbox.centerX(),-bbox.centerY())
        drawpath(c,path,col,a)
@lru_cache(maxsize=32)
def face(name,wght):
    raw=Path('assets/'+name+'.ttf').read_bytes()
    face=hb.Face(raw)
    f=hb.Font(face)
    f.scale=(face.upem,face.upem)
    f.set_variations({"wght":wght,"opsz":18})
    return f,face.upem
@lru_cache(maxsize=3000)
def glyph(name,wght,index):
    f,u=face(name,wght)
    assert index
    pen=Pen();f.draw_glyph_with_pen(index,pen);return pen.path
@lru_cache(maxsize=1100)
def run(t,wght=440,name=FONT,ls=0):
    f,u=face(name,wght)
    b=hb.Buffer();b.add_str(t);b.guess_segment_properties()
    hb.shape(f,b,{'kern':True})
    x=0.;p=sk.Path()
    for g,pt in zip(b.glyph_infos,b.glyph_positions):
        p.addPath(glyph(name,wght,g.codepoint),x+pt.x_offset,pt.y_offset)
        x+=pt.x_advance+u*ls
    p.transform(sk.Matrix.Scale(1/u,-1/u))
    return p,(x/u-ls if len(t) else 0.)
def width(t,sz=16,wt=440,ls=0,font=FONT):
    if not t:return 0.
    return run(t,wt,font,ls)[1]*sz
def txt(c,t,x,y,sz=16,col=INK,wt=440,align='l',a=1,ls=0,font=FONT,base=False):
    if not t:return 0.
    path,w=run(t,wt,font,ls)
    w*=sz
    if a<=0:return w
    x-=w*(.5 if align=='c' else 1. if align=='r' else 0.)
    baseline=y if base else y+.342*sz
    with local(c,x,baseline,sz):
        c.drawPath(path,paint(col,a))
    return w
def plate(w=1920,h=1080,fill=PAPER):
    a=np.empty((h,w,4),np.uint8)
    s=sk.Surface(a,colorType=sk.ColorType.kRGBA_8888_ColorType)
    c=s.getCanvas()
    if fill:c.clear(color(fill))
    return a,s,c

def compare():
    a,s,c=plate(1390,870)
    c.drawImage(readpic('ref/toolbar.png'),10,0)
    for i,fn in enumerate(['hankengrotesk','onest','dmsans']):
        y=248+i*198
        rect(c,32,y-37,1217,163,'#fff',26)
        line(c,38,y+148,1300,y+148,HAIR)
        txt(c,'Ask a follow-up',68,y+13,28,FAINT,438,font=fn)
        txt(c,'Search',179,y+77,25,INK,496,font=fn)
        txt(c,'Computer',368,y+77,25,INK,496,font=fn)
        txt(c,'Model',977,y+77,25,MUTE,450,font=fn)
        txt(c,'Why do these colors move?',484,y+13,28,INK,435,font=fn)
        txt(c,fn,1250,y+77,19,LINK,440,font=fn)
        mark(c,1124,y+12,32)
        mark(c,776,y+77,203,'wordmark')
        print(fn,width('Search',25,496,font=fn),width('Computer',25,496,font=fn),width('Ask a follow-up',28,438,font=fn))
    Image.fromarray(a).save("proofs/letters.png")
if __name__=="__main__":compare()

