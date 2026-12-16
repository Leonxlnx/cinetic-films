"""Independent art direction, coordinates in the 1920 × 1080 editorial frame."""
import bench
from dataclasses import dataclass
from contextlib import contextmanager
from functools import lru_cache, cached_property
from math import hypot, pi, sin, cos, exp, atan2, floor, ceil
import numpy as np
import skia as sk
import lettering as lt
import kinetic
from PIL import Image

W,H,CX,CY=1920,1080,960,540
BLACK=0xff121512
INK=0xff151813
MILK=0xfff6f7ed
LIME=0xffb0f579
PAPER=0xfff0f3e7
BLUE=0xff1455ef
DEEP=0xff122755
TEAL=0xff007663
COPPER=0xffe98a4f
DARK=0xff1d201d
WHITE=0xffffffff
CYAN=0xff04cbe3
LILAC=0xffdd85f7
SALMON=0xfff3957a
NEUTRAL=0xff363636

FACES={
 'display':('instrumentsans',{'wght':450},-.035),
 'book':('inter',{'opsz':14,'wght':425},-.014),
 'caption':('inter',{'opsz':14,'wght':510},-.008),
 'ui':('inter',{'opsz':14,'wght':430},-.008),
 'picked':('inter',{'opsz':14,'wght':585},-.01),
 'fold':('bricolagegrotesque',{'opsz':48,'wght':424},-.038),
 'alternate':('schibstedgrotesk',{'wght':454},-.035)}
def clip(x):
 return 0. if x<0 else 1. if x>1 else x
def progress(t,a,b):
 return clip((t-a)/(b-a))
def fade(t,a,b):
 u=progress(t,a,b)
 return u*u*(3-2*u)
def fluid(t,a,b):
 u=progress(t,a,b)
 return u*u*u*(10+u*(6*u-15))
def hurry(t,a,b):
 u=progress(t,a,b)
 return 1-(1-u)**3.5
def lead(t,a,b,p=.35):
 # Asymmetric acceleration and braking, finite velocities through the pivot.
 u=progress(t,a,b)
 if u<p:return u*u/p
 return 1-(1-u)**2/(1-p)
def gauss(t,m,w):
 return exp(-.5*((t-m)/w)**2)
def ripple(t,start,stop,phase=1):
 return sin(pi*progress(t,start,stop)*phase) if start<t<stop else 0
def mix(a,b,x):
 return a+(b-a)*x
def tint(a,b,u):
 if u<=0:return a
 if u>=1:return b
 return sum(round(mix((a>>i)&255,(b>>i)&255,u))<<i for i in [24,16,8,0])
def alpha(color,u):
 return (color&0xffffff)|(round(clip(u)*((color>>24)&255))<<24)
def angle(v):
 return atan2(v[1],v[0])*180/pi
def slip(t,*keys):
 """Cubic track with derivative per absolute frame in the third component."""
 def as_key(a):
  if len(a)==2:return a[0],a[1],0.
  return a
 if t<=keys[0][0]:return keys[0][1]
 for k,l in zip(keys,keys[1:]):
  a,x,p=as_key(k)
  b,y,q=as_key(l)
  if t<=b:
   i=progress(t,a,b)
   return x+(y-x)*i*i*(3-2*i)+(b-a)*(p*(1-i)-q*i)*i*(1-i)
 return keys[-1][1]
def box(x,y,w,h):
 return sk.Rect.MakeXYWH(x,y,w,h)
def bounds(c):
 return c.getLocalClipBounds()
@lru_cache(1024)
def paint(value):
 return sk.Paint(AntiAlias=True,Color=int(value))
@lru_cache(512)
def stroke(value,w=1,r=True):
 p=sk.Paint(AntiAlias=True,Color=int(value),Style=sk.Paint.kStroke_Style,StrokeWidth=w)
 if r:p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
 return p
def pen(color,r=0,blur=0):
 p=stroke(color,r)if r else paint(color)
 if blur<.14:return p
 p=sk.Paint(p)
 p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,blur))
 return p
def path(c,p,color,r=0,blur=0):
 c.drawPath(p,pen(color,r,blur))
def rect(c,x,y,w,h,color,round=0,r=0,blur=0):
 if w<=0 or h<=0:return
 p=pen(color,r,blur)
 if round>0:c.drawRoundRect(box(x,y,w,h),round,round,p)
 else:c.drawRect(box(x,y,w,h),p)
def circle(c,x,y,radius,color,r=0,blur=0):
 if radius>0:c.drawCircle(x,y,radius,pen(color,r,blur))
def line(c,x,y,xx,yy,color,r=1,cap=True):
 c.drawLine(x,y,xx,yy,stroke(color,r,cap))
def polygon(points,closed=True):
 p=sk.Path()
 p.moveTo(*points[0])
 for q in points[1:]:p.lineTo(*q)
 if closed:p.close()
 return p
def points(c,xy,color,r=0,closed=True):
 path(c,polygon(xy,closed),color,r)
def band(c,xy,colors,dest,positions=None):
 p=sk.Paint(AntiAlias=True)
 p.setShader(sk.GradientShader.MakeLinear(xy,colors,positions))
 c.drawRect(box(*dest),p)
def wash(c,x,y,a,b,color):
 rect(c,x,y,a,b,color)
@contextmanager
def save(c):
 c.save()
 try:yield c
 finally:c.restore()
@contextmanager
def at(c,x=0,y=0,z=1,deg=0,ox=0,oy=0,zy=None):
 c.save()
 try:
  c.translate(float(x),float(y))
  if deg:c.rotate(float(deg))
  if z!=1 or zy is not None:c.scale(float(z),float(z if zy is None else zy))
  if ox or oy:c.translate(-float(ox),-float(oy))
  yield c
 finally:c.restore()
@contextmanager
def inside(c,p,negative=False,aa=True):
 c.save()
 try:
  op=sk.ClipOp.kDifference if negative else sk.ClipOp.kIntersect
  if isinstance(p,sk.Path):c.clipPath(p,op,aa)
  else:c.clipRect(box(*p),op,aa)
  yield c
 finally:c.restore()
@lru_cache(2800)
def shape(text,face='display',track=None,weight=None):
 name,axes,default=FACES[face]
 args=axes if weight is None else {**axes,'wght':weight}
 return lt.shape(bench.P/'assets'/(name+'.ttf'),text,tracking=default if track is None else track,axes=args)
@lru_cache(1500)
def letters(text,size,x=CX,y=CY,face='display',align=.5,center=True,track=None,weight=None):
 return shape(text,face,track,weight).place(size,x,y,align=align,center_ink=center)
def fit(text,limit,size,face='display',track=None,weight=None):
 run=shape(text,face,track,weight)
 return min(float(size),float(limit)/run.width(1))
def ink(c,g,col=INK):
 c.drawPath(g.path,paint(col))
def say(c,text,size,x=CX,y=CY,col=INK,face='display',align=.5,center=True,track=None,weight=None):
 g=letters(text,size,x,y,face,align,center,track,weight)
 ink(c,g,col)
 return g
def more(c,g,col=INK,dx=0,dy=0,z=1,deg=0,pivot=None,blur=0,zy=None):
 if z<=.001 or (col>>24)==0:return
 x,y=g.anchor()if pivot is None else pivot
 with at(c,x+dx,y+dy,z,deg,x,y,zy):path(c,g.path,col,0,blur)
def photo(data):
 a=np.ascontiguousarray(data,dtype=np.uint8)
 if a.shape[2]==3:
  t=np.empty((*a.shape[:2],4),np.uint8)
  t[:,:,:3]=a;t[:,:,3]=255;a=t
 return sk.Image.fromarray(a,colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType,copy=True)
LINEAR=sk.SamplingOptions(sk.FilterMode.kLinear)
NEAR=sk.SamplingOptions(sk.FilterMode.kNearest)
FINE=sk.SamplingOptions(sk.CubicResampler.Mitchell())
def draw(c,img,xywh,src=None,sampling=LINEAR,opacity=1):
 if opacity<=0:return
 p=None if opacity>=1 else paint(alpha(WHITE,opacity))
 if src is None:c.drawImageRect(img,box(*xywh),sampling,p)
 else:c.drawImageRect(img,box(*src),box(*xywh),sampling,p)
def canvas(width=1920,height=1080,fill=BLACK):
 s=sk.Surface(width,height)
 c=s.getCanvas()
 c.clear(fill); c.scale(width/W,height/H)
 return s,c
def export(s,file,quality=95):
 p=bench.path(file)
 p.parent.mkdir(parents=True,exist_ok=True)
 s.makeImageSnapshot().save(str(p),sk.kPNG if p.suffix.lower()=='.png' else sk.kJPEG,quality)
def srgb(s):
 return s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kOpaque_AlphaType)[:,:,:3]
