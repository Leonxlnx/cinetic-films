"""First light. CPU cinematography and vector UI on a 1920 x 1080 stage."""
from pathlib import Path
import math,sys,functools,contextlib
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT.parent),str(ROOT.parents[1]/'cinetic-studio'/'scripts')]
import guard
guard.gentle()
import skia as sk
import numpy as np
import lettering
from math import sin,cos,pi
from functools import lru_cache

SANS=ROOT/'fonts'/'GoogleSans.ttf'
SYMBOL=ROOT/'fonts'/'Symbols.ttf'
GLYPH={l.split()[0]:int(l.split()[1],16) for l in (ROOT/'fonts'/'Symbols.codepoints').read_text('utf-8').splitlines() if l.strip()}
WHITE=0xffffff
INK=0x1f1f1f
SUB=0x444746
BLUE=0x0b57d0
WASH=0xd3e3fd
PALE=0xe9eef6
SKY=0xc2e7ff
ONSKY=0x004a77
NIGHT=0x111318
DUSK=0xf8fafd
SRGB=sk.ColorSpace.MakeSRGB()
SMOOTH=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)
LINEAR=sk.SamplingOptions(sk.FilterMode.kLinear)
MIP=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kNearest)
FAST=sk.Canvas.kFast_SrcRectConstraint
CUBIC=sk.SamplingOptions(sk.CubicResampler.Mitchell())
def clamp(t,a=0,b=1):return min(b,max(a,t))
def lerp(a,b,p):return a+(b-a)*p
def expo(a,b,p):return math.exp(lerp(math.log(a),math.log(b),p))
def linear(f,a,b):return clamp((f-a)/(b-a))
def smooth(x):return x*x*(3-2*x)
def ease(f,a,b):return smooth(linear(f,a,b))
def quint(f,a,b):
    v=linear(f,a,b)
    return v*v*v*(10+v*(-15+v*6))
def glide(f,a,b,p=3.0):
    v=linear(f,a,b)
    return v**p/(v**p+(1-v)**p)
def out(f,a,b,p=3):return 1-(1-linear(f,a,b))**p
def into(f,a,b,p=3):return linear(f,a,b)**p
def mix(a,b,t):
    return sum((round(lerp((a>>j)&255,(b>>j)&255,t))<<j) for j in (0,8,16))
def rgba(rgb,a=1):return (int(clamp(a)*255+.5)<<24)|int(rgb)
def paint(c,a=1,stroke=0):
    z=sk.Paint(Color=rgba(c,a),AntiAlias=True)
    if stroke:
        z.setStyle(sk.Paint.kStroke_Style)
        z.setStrokeWidth(stroke)
        z.setStrokeCap(sk.Paint.kRound_Cap)
        z.setStrokeJoin(sk.Paint.kRound_Join)
    return z
def R(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def RR(x,y,w,h,r):return sk.RRect.MakeRectXY(R(x,y,w,h),r,r)
def C(x,y,w,h):return (x-w/2,y-h/2,w,h)
def interpolate(old,new,p):return tuple(lerp(a,b,p) for a,b in zip(old,new))
@lru_cache(maxsize=2048)
def typeset(s,wght=400,tracking=0):
    t=lettering.shape(SANS,s,axes={'wght':wght,'opsz':18},tracking=tracking)
    return t.place(1000,0,0,align=0)
@lru_cache(maxsize=256)
def iconpaths(name,fill=0,wght=400):
    if name not in GLYPH:raise KeyError(name)
    z=lettering.shape(SYMBOL,chr(GLYPH[name]),axes={'wght':wght,'opsz':24,'FILL':fill})
    return z.place(1000,0,0,align=.5,center_ink=True)
def advance(s,size,wght=400,tracking=0):
    if not s:return 0
    return typeset(s,wght,tracking).advance*size*.001
@lru_cache(maxsize=8)
def vector(file):
    return sk.SVGDOM.MakeFromStream(sk.MemoryStream.MakeFromFile(str(ROOT/'assets'/file)))
@lru_cache(maxsize=2)
def logoasset():
    return sk.Image.open(str(ROOT/'assets'/'mark.png'))
PRELIGHT=False
@lru_cache(maxsize=20)
def thumb(k):
    return sk.Image.open(str(ROOT/'refs'/f'{k:03}.jpg')).makeRasterImage().withDefaultMipmaps()
@lru_cache(maxsize=20)
def original(k):
    # One mip chain per photographed exposure. Texture conversion happens once,
    # at load, in the renderer's working color space and leaves the JPEG intact.
    guard.budget(ROOT)
    m=sk.Image.open(str(ROOT/'assets'/f'{k:03}.jpg')).makeRasterImage()
    return m.makeColorSpace(SRGB).withDefaultMipmaps()
def material(k,size):
    if PRELIGHT:return thumb(k)
    return original(k)
def cover_uv(iw,ih,w,h,ax=.5,ay=.5,k=1,dx=0,dy=0):
    s=max(w/iw,h/ih)*k
    sw,sh=w/s,h/s
    x=clamp((iw-sw)*ax+dx*iw,0,iw-sw)
    y=clamp((ih-sh)*ay+dy*ih,0,ih-sh)
    return x,y,sw,sh

class Camera:
    def __init__(self,width=1920):
        self.w=width
        self.h=round(width*9/16)
        # Match Skia's CPU texture storage. Converting every sample from BGRA
        # in the inner loop is much slower on this Windows workstation.
        info=sk.ImageInfo.Make(self.w,self.h,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType,SRGB)
        self.s=sk.Surface.MakeRaster(info)
        self.c=self.s.getCanvas()
        self.motion=True
        self.c.scale(self.w/1920,self.h/1080)
    def snap(self):return self.s.makeImageSnapshot()
    def rgb(self):return self.snap().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
    def bgra(self):return self.snap().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
    def save(self,path):
        fmt=sk.EncodedImageFormat.kJPEG if str(path).lower().endswith(('.jpg','.jpeg')) else sk.EncodedImageFormat.kPNG
        self.snap().save(str(path),fmt,96)
    def clear(self,c=WHITE):self.c.clear(rgba(c))
    @contextlib.contextmanager
    def scope(self,x=0,y=0,z=1,ax=0,ay=0,angle=0):
        c=self.c
        c.save()
        c.translate(x,y)
        if z!=1:c.scale(z,z)
        if angle:c.rotate(angle)
        if ax or ay:c.translate(-ax,-ay)
        try:yield self
        finally:c.restore()
    def clip(self,x,y,w,h,r=0):
        if r>0:self.c.clipRRect(RR(x,y,w,h,r),doAntiAlias=True)
        else:self.c.clipRect(R(x,y,w,h))
    @contextlib.contextmanager
    def layer(self,bounds,a=1):
        if a<.997:self.c.saveLayerAlpha(R(*bounds),round(clamp(a)*255))
        try:yield self
        finally:
            if a<.997:self.c.restore()
    @contextlib.contextmanager
    def travel(self,f,path,span=.318,bounds=None):
        """Short continuous exposure for a vertically translating plane.

        For an approximately linear local move, match the second moment
        of the actual shutter interval to a smooth vertical kernel. Only
        the moving plane contributes. Stationary elements remain sharp.
        """
        if not self.motion:
            yield
            return
        low=path(f-span*.5)
        high=path(f+span*.5)
        sigma=abs(high-low)/math.sqrt(12.)
        if sigma*self.w/1920 < .38:
            yield
            return
        kernel=sk.ImageFilters.Blur(0.,sigma,sk.TileMode.kDecal)
        blur=sk.Paint(ImageFilter=kernel,AntiAlias=True)
        self.c.saveLayer(R(*bounds) if bounds else None,blur)
        try:yield
        finally:self.c.restore()
    def box(self,x,y,w,h,r=0,color=WHITE,a=1,stroke=0):
        if a<.002 or w<=0 or h<=0:return
        p=paint(color,a,stroke)
        if r:self.c.drawRoundRect(R(x,y,w,h),r,r,p)
        else:self.c.drawRect(R(x,y,w,h),p)
    def shadow(self,x,y,w,h,r=0,alpha=.16,sigma=14,off=6,c=0x15233C):
        if alpha<.002:return
        p=paint(c,alpha)
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,sigma))
        self.c.drawRoundRect(R(x,y+off,w,h),r,r,p)
    def dot(self,x,y,r,color=WHITE,a=1,stroke=0):
        if r>0 and a>.002:self.c.drawCircle(x,y,r,paint(color,a,stroke))
    def line(self,x,y,xx,yy,w,color=INK,a=1):
        if a>.002:self.c.drawLine(x,y,xx,yy,paint(color,a,w))
    def grad(self,x,y,w,h,cols,stops=None,hor=False):
        pts=[(x,y),(x+w if hor else x,y if hor else y+h)]
        colors=[rgba(*z) if type(z)==tuple else rgba(z) for z in cols]
        p=sk.Paint(Shader=sk.GradientShader.MakeLinear(pts,colors,stops))
        self.c.drawRect(R(x,y,w,h),p)
    def label(self,s,x,y,size,color=INK,weight=400,align=.5,a=1,tracking=0,baseline=False):
        if a<.002 or not s or size<.001:return
        r=typeset(s,weight,tracking)
        factor=size*.001
        with self.scope(x,y if baseline else y+.345*size,factor,ax=align*r.advance):
            self.c.drawPath(r.path,paint(color,a))
        return r.advance*factor
    def glyph(self,name,x,y,size,color=INK,fill=0,weight=400,a=1):
        if a<.002 or size<.05:return
        g=iconpaths(name,fill,weight)
        with self.scope(x,y,size*.001):
            self.c.drawPath(g.path,paint(color,a))
    def brand(self,x,y,h):
        # The product web masthead places the icon to the left of the original black lockup.
        a=h*1.14; w=h*175/28;gap=h*.39
        start=x-(a+gap+w)/2
        m=logoasset(); self.c.drawImageRect(m,R(start-a*.234,y-a*.734,a*1.468,a*1.468),CUBIC)
        with self.scope(start+a+gap,y-h/2,h/28):
            vector('wordmark.svg').render(self.c)
    def picture(self,k,x,y,w,h,r=0,a=1,ax=.5,ay=.5,z=1,dx=0,dy=0,im=None):
        if a<.002 or w<.2 or h<.2:return
        c=self.c
        mat=c.getTotalMatrix(); scale=math.hypot(mat.getScaleX(),mat.getSkewY())
        if c.quickReject(R(x,y,w,h)):return
        if im is None:im=material(k,max(w,h)*z*scale)
        source=cover_uv(im.width(),im.height(),w,h,ax,ay,z,dx,dy)
        p=sk.Paint(AntiAlias=True,Alphaf=clamp(a))
        if r:
            c.save()
            self.clip(x,y,w,h,r)
        c.drawImageRect(im,R(*source),R(x,y,w,h),LINEAR if PRELIGHT else MIP,p,FAST)
        if r:c.restore()
    def tap(self,x,y,f,start,hold=4,radius=56,color=0x1967d2,a=.19,ring=2.7):
        u=out(f,start-5,start+hold+4,2.1)
        v=out(f,start+hold,start+hold+14,2)
        alpha=ease(f,start-5,start)*(1-v)
        if alpha<=.003:return
        r=radius*(.53+.47*u+.21*v)
        self.dot(x,y,r,color,a*alpha)
        self.dot(x,y,r,color,.54*alpha,ring)

