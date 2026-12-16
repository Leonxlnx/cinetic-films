"""Shared low-priority render environment and basic path operations."""
import os, sys, json, math, hashlib, random
from pathlib import Path
from functools import lru_cache, cached_property
from contextlib import contextmanager
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent))
import guard
guard.gentle()
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
import skia as sk
from math import sin,cos,pi,exp,log,sqrt,hypot,floor,ceil
R=sk.Rect.MakeXYWH
A=sk.Paint
SAMPLING=sk.SamplingOptions(sk.FilterMode.kLinear)
CUBIC=sk.SamplingOptions(sk.CubicResampler.Mitchell())
def clamp(t,a=0.,b=1.): return min(b,max(a,t))
def lerp(a,b,p): return a+(b-a)*p
def seq(a,b,t): return clamp((t-a)/(b-a))
def smooth(a,b,t):
    p=seq(a,b,t)
    return p*p*(3-2*p)
def out(a,b,t,n=4.):return 1.-(1.-seq(a,b,t))**n
def ease(a,b,t,n=2.):
    p=seq(a,b,t)
    return p**n/(p**n+(1-p)**n)
def remap(t,i,j,a,b):return lerp(a,b,seq(i,j,t))
def mix(a,b,t):
    return sum(int(lerp((a>>k)&255,(b>>k)&255,t)+.5)<<k for k in (0,8,16))
@contextmanager
def save(c):
    c.save()
    try:yield c
    finally:c.restore()
def new_canvas(w,h,native=False):
    arr=np.zeros((h,w,4),np.uint8)
    color=sk.ColorType.kBGRA_8888_ColorType if native else sk.ColorType.kRGBA_8888_ColorType
    c=sk.Canvas(arr,colorType=color,alphaType=sk.AlphaType.kPremul_AlphaType)
    return c,arr
def rgba(k,a=1.):return int(clamp(a)*255+.5)<<24|int(k)
def ink(k=0xffffff,a=1.,w=None,cap=sk.Paint.kRound_Cap,aa=True):
    p=A(AntiAlias=aa)
    if isinstance(k,sk.Shader):p.setShader(k);p.setAlphaf(clamp(a))
    elif isinstance(k,sk.Paint):p=A(k);p.setAlphaf(clamp(a*p.getAlphaf()))
    else:p.setColor(rgba(k,a))
    if w is not None:
        p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w)
        p.setStrokeCap(cap);p.setStrokeJoin(sk.Paint.kRound_Join)
    return p
def collist(cols):
    return [rgba(*k) if isinstance(k,tuple) else rgba(k) for k in cols]
def linear(p1,p2,cols,stops=None):
    return sk.GradientShader.MakeLinear([p1,p2],collist(cols),stops)
def radial(x,y,r,cols,stops=None):
    return sk.GradientShader.MakeRadial((x,y),r,collist(cols),stops)
def box(c,x,y,w,h,k,a=1.,r=0.,sw=None):
    if a<=0:return
    if r:c.drawRoundRect(R(x,y,w,h),r,r,ink(k,a,sw))
    else:c.drawRect(R(x,y,w,h),ink(k,a,sw))
def oval(c,x,y,rx,ry,k,a=1.,sw=None):
    if a>0 and rx>0 and ry>0:c.drawOval(R(x-rx,y-ry,rx*2,ry*2),ink(k,a,sw))
def dot(c,x,y,r,k,a=1.,sw=None):
    if a>0 and r>0:c.drawCircle(x,y,r,ink(k,a,sw))
def line(c,x,y,xx,yy,k,w,a=1.,cap=sk.Paint.kRound_Cap):
    if a>0:c.drawLine(x,y,xx,yy,ink(k,a,w,cap))
def path(pts,close=False):
    p=sk.Path()
    for i,pt in enumerate(pts):
        if i==0:p.moveTo(*pt)
        elif len(pt)==6:p.cubicTo(*pt)
        elif len(pt)==4:p.quadTo(*pt)
        elif len(pt)==2:p.lineTo(*pt)
    return p.close() if close else p
def poly(c,pts,k,a=1.,w=None,cap=sk.Paint.kRound_Cap):
    if a>0:c.drawPath(path(pts,w is None),ink(k,a,w,cap))
def photo(c,m,x,y,w,h,a=1.,r=0.,sampling=SAMPLING):
    if a<=0:return
    c.save()
    if r:
        c.clipRRect(sk.RRect.MakeRectXY(R(x,y,w,h),r,r),doAntiAlias=True)
    c.drawImageRect(m,R(x,y,w,h),sampling,paint=ink(0xffffff,a))
    c.restore()
@lru_cache(maxsize=24)
def src(name):
    p=H/'media'/name
    return sk.Image.open(str(p)).makeRasterImage()
def write(path,a,jpg=96):
    p=Path(path)
    if not p.is_absolute():p=H/p
    p.parent.mkdir(exist_ok=True,parents=True)
    if a.shape[2]==4:
        a=cv.cvtColor(a,cv.COLOR_RGBA2BGR)
    else:a=cv.cvtColor(a,cv.COLOR_RGB2BGR)
    if not cv.imwrite(str(p),a,[int(cv.IMWRITE_JPEG_QUALITY),jpg] if p.suffix.lower() in ['.jpg','.jpeg'] else []):
        raise RuntimeError(f'Could not write {p}')
