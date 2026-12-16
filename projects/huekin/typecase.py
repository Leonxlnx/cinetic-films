"""Manual scene drawing, measured lettering and utility shapes. Coordinates in native pixels."""
from pathlib import Path
import sys,os,math
from contextlib import contextmanager
from functools import lru_cache
from dataclasses import dataclass
ROOT=Path(__file__).resolve().parent
SCRIPTS=ROOT.parents[1]/'cinetic-studio'/'scripts'
sys.path[:0]=[str(ROOT.parent),str(SCRIPTS)]
import guard
guard.gentle()
import skia as sk
import numpy as np
import lettering
from palette import *
W,H=1920,1080
FACE='instrumentsans'
SANS='dmsans'
BPM=130
PULSE=3600/BPM
def beat(n):return round(n*PULSE)
def at(f,a,b):return clamp((f-a)/(b-a))
def ramp(t):
 t=clamp(t)
 return t*t*(3-2*t)
def s(f,a,b):return ramp((f-a)/(b-a))
def move(f,a,b,k=1.65):
 t=at(f,a,b)
 if t==0. or t==1.:return t
 return t**k/(t**k+(1-t)**k)
def openup(f,a,b,k=3.0):return 1-(1-at(f,a,b))**k
def push(f,a,b,k=2.75):return at(f,a,b)**k
def spring(f,a,b,w=.19):
 if f<=a:return 0
 if f>=b:return 1
 x=at(f,a,b)
 return 1-((1-x)**3.2)*cos(x*pi*(1.9+w*2))
def hump(f,a,b):
 t=at(f,a,b)
 return 4*t*(1-t)
def ease(f,a,b,lo,hi,k=1.62):return blend(lo,hi,move(f,a,b,k))
def key(f,samples,method=s):
 if f<samples[0][0]:return samples[0][1]
 for (a,l),(b,r) in zip(samples,samples[1:]):
  if f<=b:return blend(l,r,method(f,a,b))
 return samples[-1][1]
def colorline(f,samples,method=s):
 if f<samples[0][0]:return samples[0][1]
 for (a,l),(b,r) in zip(samples,samples[1:]):
  if f<=b:return glide(l,r,method(f,a,b))
 return samples[-1][1]
def opacity(f,a,b,c,d):
 return s(f,a,b)*s(f,d,c)
def solid(v,a=1):return round(255*clamp(a))*16777216+(v&0xffffff)
def brush(v,a=1,w=0,blur=0,join=sk.Paint.kRound_Join,cap=sk.Paint.kRound_Cap):
 p=sk.Paint(AntiAlias=True)
 if isinstance(v,(int,np.integer)):p.setColor(solid(int(v),a))
 else:p.setShader(v);p.setAlphaf(clamp(a))
 if w>0:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(cap);p.setStrokeJoin(join)
 if blur>.24:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
 return p
def linear_fill(xy,cols,stops=None):
 return sk.GradientShader.MakeLinear([xy[:2],xy[2:]],[solid(c) for c in cols],stops)
def colorpath(c,p,v,a=1,w=0,blur=0):
 if a>.001:c.drawPath(p,brush(v,a,w,blur))
def block(c,x,y,u,v,col,r=0,a=1,w=0):
 if a<=.001 or u<=x or v<=y:return
 p=brush(col,a,w)
 if r>0:c.drawRoundRect(sk.Rect.MakeLTRB(x,y,u,v),r,r,p)
 else:c.drawRect(sk.Rect.MakeLTRB(x,y,u,v),p)
def canvas(c,col,a=1):
 if a>0:c.drawPaint(brush(col,a))
def disk(c,x,y,r,col,a=1,w=0):
 if a>.001 and r>.02:c.drawCircle(x,y,r,brush(col,a,w))
def line(c,x,y,u,v,col,w=2,a=1,cap=sk.Paint.kRound_Cap):
 if a>.001 and w>.01:c.drawLine(x,y,u,v,brush(col,a,w,cap=cap))
def polygon(points,closed=True):
 p=sk.Path().moveTo(*points[0])
 for q in points[1:]:p.lineTo(*q)
 if closed:p.close()
 return p
def box(x,y,u,v,r=0):
 return sk.Path().addRoundRect(sk.Rect.MakeLTRB(x,y,u,v),r,r)
def bounds(p):
 k=p.computeTightBounds()
 return k.left(),k.top(),k.right(),k.bottom()
def center(b):return ((b[0]+b[2])/2,(b[1]+b[3])/2)
def shifted(p,x,y):
 q=sk.Path();p.offset(x,y,q);return q
def affine(p,x=0,y=0,z=1,angle=0,anchor=(0,0),zy=None):
 q=sk.Path();m=sk.Matrix()
 m.setTranslate(x,y);m.preRotate(angle);m.preScale(z,z if zy is None else zy);m.preTranslate(-anchor[0],-anchor[1]);p.transform(m,q)
 return q
@contextmanager
def save(c):
 c.save()
 try:yield c
 finally:c.restore()
@contextmanager
def group(c,a=1):
 if a>=.9999:c.save()
 else:c.saveLayerAlpha(None,round(clamp(a)*255))
 try:yield c
 finally:c.restore()
@contextmanager
def local(c,x=0,y=0,scale=1,rot=0,orig=(0,0),sy=None):
 c.save();c.translate(x,y)
 if rot:c.rotate(rot)
 if scale!=1 or sy!=None:c.scale(scale,scale if sy is None else sy)
 if orig!=(0,0):c.translate(-orig[0],-orig[1])
 try:yield c
 finally:c.restore()
@contextmanager
def clip(c,b,inv=False,aa=True):
 c.save()
 mode=sk.ClipOp.kDifference if inv else sk.ClipOp.kIntersect
 if isinstance(b,sk.Path):c.clipPath(b,mode,aa)
 else:c.clipRect(sk.Rect.MakeLTRB(*b),mode,aa)
 try:yield c
 finally:c.restore()
@lru_cache(maxsize=1250)
def shape(words,wt=450,tr=-.027,font=FACE,num=False):
 axes={'wght':wt}
 if font==SANS:axes['opsz']=24
 return lettering.shape(ROOT/'source'/(font+'.ttf'),words,tracking=tr,axes=axes,features={'tnum':num})
@lru_cache(maxsize=1550)
def typeset(words,size,wt=450,tr=-.027,font=FACE,num=False):
 return shape(words,wt,tr,font,num).place(size,0,0,align=.5,center_ink=True)
def write(c,words,size,x,y,col,wt=450,tr=None,align=.5,a=1,font=FACE,blur=0,num=False,baseline=False):
 if tr is None:tr=-.03 if size>88 else (-.016 if size>38 else -.006)
 r=typeset(words,size,wt,tr,font,num)
 w=r.ink[2]-r.ink[0]
 if a>.001:
  with local(c,x+(.5-align)*w,y-(r.baseline if baseline else 0)):
   colorpath(c,r.path,col,a,blur=blur)
 return w
def inline(c,words,size,x,y,*args,body=None,**kwargs):
 # Use a common baseline for adjacent fields even when one has a
 # descender and the other is all caps, numerals or a different size.
 cap=size if body is None else body
 return write(c,words,size,x,y+.33*cap,*args,baseline=True,**kwargs)
def placed(words,size,x=960,y=540,wt=450,tr=-.025,font=FACE,num=False):
 return shape(words,wt,tr,font,num).place(size,x,y,align=.5,center_ink=True)
class Strip:
 def __init__(self,words,sz,wt=450,tr=-.03,font=FACE):
  self.line=typeset(words,sz,wt,tr,font)
  self.words=words
  self.left,self.top,self.right,self.bottom=self.line.ink
  self.w=self.right-self.left;self.h=self.bottom-self.top
  self.size=sz
  self.base=self.line.baseline
  self.p=self.line.path
  if self.w>1770:raise ValueError((words,self.w))
 @lru_cache(maxsize=64)
 def piece(self,name,n=0):return self.line.select(name,n)
 @lru_cache(maxsize=4)
 def groups(self,parts):
  from collections import Counter
  done=Counter()
  assert ' '.join(parts)==self.words
  g=[]
  for t in parts:
   g.append(self.piece(t,done[t]))
   done[t]+=1
  return tuple(g)
 @property
 def letters(self):return self.line.clusters
 def ink(self,c,x,y,col,a=1,z=1,blur=0):
  if a<=.001 or z<=.001:return
  with local(c,x,y,z):colorpath(c,self.p,col,a,blur=blur)
 def free(self,c,name,x,y,col,a=1,z=1,occ=0):
  word=self.piece(name,occ)
  with local(c,x,y,z,orig=word.anchor()):colorpath(c,word.path,col,a)
 def sequence(self,c,f,x,y,col,items,times,dur=15,lead=8,dist=24,mode='rise',special=None):
  # Recompute the center from the actual allocated ink of complete shaped groups.
  parts=self.groups(tuple(items))
  visible=parts[0].ink[2]
  for i,t in enumerate(times[1:]):
   visible+=(parts[i+1].ink[2]-parts[i].ink[2])*move(f,t-lead,t+dur*.74,1.38)
  off=-(visible+self.left)/2
  for i,(piece,t) in enumerate(zip(parts,times)):
   if f<=t:continue
   u=openup(f,t,t+dur,2.52)
   a=s(f,t,t+dur*.41)
   l,t0,r,b=piece.ink
   motion=dist*(1-u)
   with local(c,x+off,y):
    if special is not None and special(c,i,piece,u,a,off):continue
    if mode=='cut':colorpath(c,piece.path,col)
    elif mode=='film':
     with clip(c,(l-12,t0-2,r+12,b+3)):
      with local(c,0,(self.h+4)*(1-u)):colorpath(c,piece.path,col,1,blur=(1-u)*7)
    elif mode=='close':
     with local(c,0,0,1.0,orig=(0,0)):
      with clip(c,(l-1,t0-2,l+(r-l+3)*u,b+3)):
       with local(c,-motion,0):colorpath(c,piece.path,col,a)
    else:
     with local(c,0,motion):
      colorpath(c,piece.path,col,a,blur=max(0,8*(1-u)-.09))
  return off
@lru_cache(maxsize=280)
def display(words,size,wt=450,tr=-.029,font=FACE):return Strip(words,size,wt,tr,font)
class Plate:
 def __init__(self,w=1920,h=None):
  if h is None:h=round(w*9/16)
  self.w=w;self.h=h;self.k=w/1920
  self.a=np.zeros((h,w,4),np.uint8)
  self.s=sk.Surface(self.a,colorType=sk.ColorType.kBGRA_8888_ColorType)
  self.c=self.s.getCanvas();self.c.scale(self.k,self.k)
 def image(self):
  from PIL import Image
  return Image.fromarray(self.a[:,:,2::-1])
 def save(self,name,quality=95):
  self.image().save(ROOT/name,quality=quality,subsampling=0)
