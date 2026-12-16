"""Windward | drawing primitives. The line work is in continuous, 1920 × 1080 art coordinates."""
from pathlib import Path
import math,sys,os,time,random,re
from functools import lru_cache
from contextlib import contextmanager
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
import skia as sk
from math import sin,cos,pi,sqrt,tau
from PIL import Image
for d in ['cache','stills','review','src']: (D/d).mkdir(exist_ok=True)
def mix(a,b,u):return a+(b-a)*u
def sat(x):return min(1,max(0,x))
def phase(f,a,b):return sat((f-a)/(b-a))
def smooth(x):
 x=sat(x);return x*x*(3-2*x)
def ease(f,a=0,b=1):return smooth((f-a)/(b-a))
def move(f,a=0,b=1,p=2.3):
 t=phase(f,a,b)
 return t**p/(t**p+(1-t)**p)
def out(f,a=0,b=1,p=3):return 1-(1-phase(f,a,b))**p
def rgb(col):return int(col.replace('#',''),16) if isinstance(col,str) else col
def tint(col,a=1):return (round(255*sat(a))<<24)|rgb(col)
def blend(c1,c2,t):
 a,b=rgb(c1),rgb(c2)
 return sum(round(mix((a>>i)&255,(b>>i)&255,t))<<i for i in [16,8,0])
def gradient(ends,cols,times=None):
 return sk.GradientShader.MakeLinear([sk.Point(*ends[:2]),sk.Point(*ends[2:])],[tint(v) for v in cols],times)
def rad(x,y,r,cols,times=None):
 return sk.GradientShader.MakeRadial((x,y),r,[tint(v) for v in cols],times)
def paint(col,a=1,w=0,mode=None,blur=0):
 p=sk.Paint(AntiAlias=True)
 if isinstance(col,sk.Shader):p.setShader(col);p.setAlphaf(sat(a))
 else:p.setColor(tint(col,a))
 if w:
  p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w)
  p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
 if mode:p.setBlendMode(mode)
 if blur:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,blur))
 return p
TOK=re.compile(r'[MQLCZ]|-?(?:\d+(?:\.\d*)?|\.\d+)')
@lru_cache(maxsize=2400)
def path(s):
 p=sk.Path()
 z=TOK.findall(s)
 i=0;o='M'
 while i<len(z):
  if z[i].isalpha():o=z[i];i+=1
  if o=='Z':p.close();o='M';continue
  n={'M':2,'L':2,'Q':4,'C':6}[o]
  vals=[float(v) for v in z[i:i+n]]
  {'M':p.moveTo,'L':p.lineTo,'Q':p.quadTo,'C':p.cubicTo}[o](*vals)
  if o=='M':o='L'
  i+=n
 return p
def aspath(s):
 if isinstance(s,str):return path(s)
 if isinstance(s,sk.Path):return s
 if len(s)>0 and isinstance(s[0],(list,np.ndarray)):s=[tuple(v) for v in s]
 p=sk.Path()
 p.addPoly(s,False);return p
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def box(c,x,y,w,h,r,col,a=1,sw=0,**k):
 c.drawRoundRect(rect(x,y,w,h),r,r,paint(col,a,sw,**k))
def fill(c,d,col,a=1,**k):
 if a>0:c.drawPath(aspath(d),paint(col,a,**k))
def pen(c,d,col,w=2,a=1,**k):
 if a>0:c.drawPath(aspath(d),paint(col,a,w,**k))
def dot(c,x,y,r,col,a=1,w=0,**k):
 if a>0 and r>0:c.drawCircle(float(x),float(y),float(r),paint(col,a,w,**k))
def oval(c,x,y,rx,ry,col,a=1,w=0,**k):
 if a>0 and rx>0 and ry>0:c.drawOval(rect(x-rx,y-ry,2*rx,2*ry),paint(col,a,w,**k))
@contextmanager
def saved(c,x=0,y=0,s=1,deg=0,sy=None,clip=None):
 c.save()
 if x or y:c.translate(x,y)
 if deg:c.rotate(deg)
 if s!=1 or sy!=None:c.scale(s,s if sy is None else sy)
 if clip!=None:c.clipPath(aspath(clip),doAntiAlias=True)
 try:yield c
 finally:c.restore()
def pointed(c,xy,w,col,a=1):
 """A single pressure stroke with asymmetric shoulders."""
 x0,y0,x1,y1=xy
 d=math.hypot((x1-x0),(y1-y0))
 if d<.01:return
 dx,dy=(y0-y1)*w/d,(x1-x0)*w/d
 q=sk.Path()
 q.moveTo(x0,y0);q.quadTo(mix(x0,x1,.38)+dx,mix(y0,y1,.38)+dy,x1,y1)
 q.quadTo(mix(x0,x1,.27)-dx,mix(y0,y1,.27)-dy,x0,y0)
 fill(c,q,col,a)
def strokes(c,seed,box,n,col,drift,reach,width,a=1):
 g=random.Random(seed)
 x0,y0,x1,y1=box
 for i in range(n):
  x=g.uniform(x0,x1);y=g.uniform(y0,y1)
  t=g.uniform(.13,1)**1.5
  l=reach*t
  pointed(c,(x,y,x+l*drift[0],y+l*drift[1]+g.uniform(-1,1)*width),width*g.uniform(.22,1),col,g.uniform(.2,1)*a)
def dust(c,seed,x,y,w,h,n,col,r=2,a=1,angle=0):
 g=random.Random(seed)
 with saved(c,x,y,deg=angle):
  for i in range(n):
   dx=g.gauss(0,w);dy=g.gauss(0,h)
   s=r*(.08+g.random()**3)
   oval(c,dx,dy,s*g.uniform(.6,1.6),s,col,a*g.uniform(.22,1))
def snap(surf):return surf.makeImageSnapshot()
def imgarr(im):return im.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
def save(surf,name):
 im=snap(surf) if isinstance(surf,sk.Surface) else surf
 p=(D/name)
 if p.suffix.lower()=='.png':im.save(str(p),sk.kPNG)
 else:im.save(str(p),sk.kJPEG,95)
def assert_budget():guard.budget(D,10)

