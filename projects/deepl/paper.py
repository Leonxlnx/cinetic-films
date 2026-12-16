"""Optically centred lettering and drawing primitives for Which you?

Coordinates are always in the 1920 × 1080 layout. Glyphs are kept in native
outline coordinates until positioned. Partial runs never reflow when a neighbouring
word is isolated for choreography.
"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import math
from math import cos,sin,pi,exp,sqrt
from dataclasses import dataclass
from functools import lru_cache, cached_property
from xml.etree import ElementTree as ET
import re
import numpy as np
import skia as sk
import uharfbuzz as hb
from fontTools.svgLib.path import parse_path

W,H=1920,1080
X,Y=W/2,H/2
WHITE=0xffffffff
NAVY=0xff0f2b46     # Deep Blue from the digital RGB logo
BLUE=0xff0070c9     # DeepL web surface link
ICE=0xffe6f4ff
INK=0xff292929
HOVER=0xfff5f5f5
BORDER=0xffe5e5e5
PRO=0xff007f59
SKY=0xff62bdff
MIST=0xfff4f9ff
DEEP=0xff004681
MID=0xff53748e
DEFAULT_WEIGHT=442
DEFAULT_TRACK=-.012
DEFAULT_OPSZ=27

def limit(x):return max(0.,min(x,1.))
def u(x,a,b):return limit((x-a)/(b-a))
def h(x):return x*x*(3-2*x)
def j(x):return x*x*x*(10+x*(6*x-15))
def e(t,a,b):return h(u(t,a,b))
def gentle(t,a,b):return j(u(t,a,b))
def inq(t,a,b):return u(t,a,b)**3
def out(t,a,b):
 q=1-u(t,a,b);return 1-q*q*q*q
def press(t,a,b):
 q=u(t,a,b);return 1-(1+4*q)*(1-q)**4
def lerp(a,b,f):return a+(b-a)*f
def tween(a,b,t):return tuple(lerp(x,y,t) for x,y in zip(a,b))
def bell(q):return 4*q*(1-q)
def bump(t,a,b,c):return e(t,a,b)*(1-e(t,b,c))
def pulse(t,a,b):
 q=u(t,a,b)
 return 0 if q==1 else sin(pi*q)**2
def roll(t,a,b):
 # slightly front-loaded move with a zero-velocity arrival
 p=u(t,a,b)
 return 1-(1-p)**3*(1+3*p)
def wipe(t,a,b):
 # 10-90% of a transition is delivered in half of its total time.
 return gentle(t,a,b)
def mix(a,b,q):
 if q<=0:return a
 if q>=1:return b
 return sum(round(lerp((a>>i)&255,(b>>i)&255,q))<<i for i in [24,16,8,0])
def alpha(col,k):return (col&0xffffff)|(round(((col>>24)&255)*limit(k))<<24)
def pxy(c):return (c.centerX(),c.centerY())

@lru_cache(maxsize=1024)
def paint(col):return sk.Paint(AntiAlias=True,Color=col)
def use(col):
 if isinstance(col,sk.Paint):return col
 p=paint(int(col))
 return p
def ink(col,opacity):
 if isinstance(col,sk.Paint):
  if opacity>=1:return col
  p=sk.Paint(col);p.setAlphaf(p.getAlphaf()*limit(opacity));return p
 if opacity>=1:return paint(col)
 return paint(alpha(col,opacity))
def grad(a,b,colors,pos=None):
 p=sk.Paint(AntiAlias=True)
 p.setShader(sk.GradientShader.MakeLinear([a,b],list(colors),None if pos is None else list(pos)))
 return p
def rake(x,y,width,left,right=None,peak=BLUE,tilt=.2):
 if right is None:right=left
 return grad((x-width,y-width*tilt),(x+width,y+width*tilt),(left,peak,right),[0,.43,1])
def blur(col,sigma):
 p=sk.Paint(use(col))
 if sigma>.16:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,sigma,True))
 return p
def rule(c,a,b,width,color,round_cap=True):
 if width<=.01:return
 p=sk.Paint(use(color))
 p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(width)
 p.setStrokeCap(sk.Paint.kRound_Cap if round_cap else sk.Paint.kButt_Cap)
 c.drawLine(*a,*b,p)
def stroke(path,c,width,color,rounded=True):
 if width<=.01:return
 p=sk.Paint(use(color));p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(width)
 if rounded:
  p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
 c.drawPath(path,p)
def rect(c,l,t,r,b,col,rad=0):
 if r<=l or b<=t:return
 box=sk.Rect.MakeLTRB(l,t,r,b)
 if rad>0:c.drawRoundRect(box,rad,rad,use(col))
 else:c.drawRect(box,use(col))
def box(c,x,y,w,h,col,rad=0):rect(c,x-w/2,y-h/2,x+w/2,y+h/2,col,rad)
def disk(c,x,y,r,col):
 if r>.01:c.drawCircle(x,y,r,use(col))
def path(points,close=True):
 p=sk.Path()
 for i,pt in enumerate(points):
  if i==0:p.moveTo(*pt)
  elif len(pt)==6:p.cubicTo(*pt)
  elif len(pt)==4:p.quadTo(*pt)
  else:p.lineTo(*pt)
 if close:p.close()
 return p
def poly(c,points,col):c.drawPath(path(points),use(col))
def draw(c,p,col,dx=0,dy=0):
 if dx or dy:
  c.save();c.translate(dx,dy);c.drawPath(p,use(col));c.restore()
 else:c.drawPath(p,use(col))
def clip(c,l,t,r,b,aa=False):
 c.clipRect(sk.Rect.MakeLTRB(l,t,r,b),doAntiAlias=aa)
def scale_at(c,x,y,sx,sy=None):
 c.translate(x,y);c.scale(sx,sx if sy is None else sy);c.translate(-x,-y)
def turned(p,sx,sy,x,y):
 o=sk.Path()
 p.transform(sk.Matrix.MakeAll(sx,0,x,0,sy,y,0,0,1),o)
 return o
def moved(p,x,y):return turned(p,1,1,x,y)
def warp(p,m):
 o=sk.Path();p.transform(sk.Matrix.MakeAll(*m),o);return o

class Outline:
 """Receives HarfBuzz TT quadratic and CFF cubic contours in up coordinates."""
 def __init__(self):self.p=sk.Path()
 def moveTo(self,p):self.p.moveTo(*p)
 def lineTo(self,p):self.p.lineTo(*p)
 def qCurveTo(self,*ps):
  if len(ps)==2:self.p.quadTo(*ps[0],*ps[1]);return
  # Implied on-curve points in consecutive quadratic control sequences.
  for a,b in zip(ps[:-2],ps[1:-1]):self.p.quadTo(*a,(a[0]+b[0])/2,(a[1]+b[1])/2)
  self.p.quadTo(*ps[-2],*ps[-1])
 def curveTo(self,a,b,d):self.p.cubicTo(*a,*b,*d)
 def closePath(self):self.p.close()
 def endPath(self):pass

@lru_cache(maxsize=24)
def face(name):
 return hb.Face((ROOT/'ref'/(name+'.ttf')).read_bytes())
@lru_cache(maxsize=128)
def font(name,weight,opsz):
 ft=hb.Font(face(name))
 args={'wght':weight}
 if name=='inter':args['opsz']=opsz
 ft.set_variations(args)
 return ft
@lru_cache(maxsize=4096)
def contour(name,weight,opsz,gid):
 ft=font(name,weight,opsz)
 pen=Outline();ft.draw_glyph_with_pen(gid,pen)
 return pen.p
@dataclass(frozen=True)
class Mark:
 path:sk.Path
 box:tuple
 @cached_property
 def x(self):return (self.box[0]+self.box[2])*.5
 @cached_property
 def y(self):return (self.box[1]+self.box[3])*.5
 @cached_property
 def w(self):return self.box[2]-self.box[0]
 @cached_property
 def h(self):return self.box[3]-self.box[1]
 def draw(self,c,col=NAVY,dx=0,dy=0,opacity=1,sx=1,sy=None,anchor=None):
  if opacity<=.00001:return
  if sy is None:sy=sx
  if sx==1 and sy==1:
   draw(c,self.path,ink(col,opacity),dx,dy);return
  if abs(sx*sy)<.00001:return
  x,y=anchor if anchor else (self.x,self.y)
  c.save();c.translate(x+dx,y+dy);c.scale(sx,sy);c.translate(-x,-y)
  c.drawPath(self.path,ink(col,opacity));c.restore()
 def fit(self,c,box,col=NAVY,opacity=1):
  l,t,r,b=box
  self.draw(c,col,(l+r)/2-self.x,(t+b)/2-self.y,opacity,(r-l)/self.w,(b-t)/self.h)
 def grow(self,c,col,k,dirn=1,margin=3):
  if k<=0:return
  if k>=1:self.draw(c,col);return
  l,t,r,b=self.box
  c.save()
  if dirn>0:clip(c,l-margin,t-margin,lerp(l-margin,r+margin,k),b+margin,True)
  else:clip(c,lerp(r+margin,l-margin,k),t-margin,r+margin,b+margin,True)
  self.draw(c,col);c.restore()
def mark(p):
 r=p.computeTightBounds()
 return Mark(p,(r.left(),r.top(),r.right(),r.bottom()))
def join(parts):
 p=sk.Path()
 for a in parts:p.addPath(a.path)
 return mark(p)

@lru_cache(maxsize=1024)
def compose(txt,size,weight,track,opsz,name):
 ft=font(name,weight,opsz)
 b=hb.Buffer();b.add_str(txt);b.guess_segment_properties()
 hb.shape(ft,b,{'kern':True,'clig':False,'liga':False})
 z=size/ft.face.upem
 p=sk.Path();chars=[]
 x=0
 for gi,gp in zip(b.glyph_infos,b.glyph_positions):
  l=x+gp.x_offset*z
  d=-gp.y_offset*z
  q=contour(name,weight,opsz,gi.codepoint)
  v=turned(q,z,-z,l,d)
  p.addPath(v)
  chars.append((gi.cluster,v,l))
  x+=gp.x_advance*z+track*size
 return mark(p),tuple(chars),x-track*size

class Type:
 """A fixed-size, ink-centred English or German run."""
 def __init__(self,txt,size,x=X,y=Y,w=DEFAULT_WEIGHT,tr=DEFAULT_TRACK,op=DEFAULT_OPSZ,face='inter',align=.5,base=False):
  line,chars,a=compose(txt,size,w,tr,op,face)
  dx=x-(line.box[0]+line.w*align)
  dy=y if base else y-line.y
  self.txt,self.size,self.advance,self.base,self.dx=txt,size,a,dy,dx
  self.all=mark(moved(line.path,dx,dy))
  self.box=self.all.box
  self.path=self.all.path
  self.x,self.y,self.w,self.h=self.all.x,self.all.y,self.all.w,self.all.h
  self.chars=[(i,mark(moved(p,dx,dy)),x_+dx) for i,p,x_ in chars if not p.isEmpty()]
  self.stops={i:x_+dx for i,_,x_ in chars}
  self.stops[len(txt)]=dx+a
  self.ranges={}
 def range(self,a,b=None):
  if a<0:a=len(self.txt)+a
  if b is None:b=len(self.txt)
  if b<0:b+=len(self.txt)
  if (a,b) not in self.ranges:
   self.ranges[a,b]=join(p for i,p,_ in self.chars if a<=i<b)
  return self.ranges[a,b]
 def part(self,z,start=0):
  if isinstance(z,tuple):return self.range(*z)
  if isinstance(z,int):return self.range(z,z+1)
  a=self.txt.index(z,start);return self.range(a,a+len(z))
 def before(self,z):return self.range(0,self.txt.index(z))
 def after(self,z):return self.range(self.txt.index(z)+len(z))
 def split(self,z,start=0):
  i=self.txt.index(z,start);k=i+len(z)
  return self.range(0,i),self.range(i,k),self.range(k)
 @cached_property
 def words(self):
  return tuple(self.range(m.start(),m.end()) for m in re.finditer(r'\S+',self.txt))
 def draw(self,*a,**kw):self.all.draw(*a,**kw)
 def accent(self,c,z,color=BLUE,rest=NAVY,**kw):
  a,b,d=self.split(z);a.draw(c,rest,**kw);d.draw(c,rest,**kw);b.draw(c,color,**kw)

@lru_cache(maxsize=360)
def T(*args,**kwargs):return Type(*args,**kwargs)
@lru_cache(maxsize=216)
def U(txt,size,x=X,y=Y,w=400,align=.5,base=False,tr=0):
 return T(txt,size,x,y,w,tr,14,'roboto',align,base)
def bridge(c,a,b,q,color=NAVY,dx=0,dy=0,opacity=1):
 if q<=0:a.draw(c,color,dx,dy,opacity);return
 if q>=1:b.draw(c,color,dx,dy,opacity);return
 l,t,r,h=tween(a.box,b.box,q)
 a.fit(c,(l+dx,t+dy,r+dx,h+dy),color,opacity)

@lru_cache(maxsize=10)
def vector(file):
 xml=ET.parse(ROOT/'ref'/file)
 p=sk.Path()
 for n in xml.iter():
  if n.tag.split('}')[-1]=='path':
   pen=Outline();parse_path(n.attrib['d'],pen)
   p.addPath(pen.p)
 if file=='DeepL.svg':p.setFillType(sk.PathFillType.kEvenOdd)
 return mark(p)
def logo(c,width=431,x=X,y=Y,col=NAVY):
 a=vector('DeepL.svg')
 a.draw(c,col,x-a.x,y-a.y,sx=width/a.w)
def icon(c,name,x,y,size,color=INK,stroke_width=1.5):
 a=vector('Icon.'+name+'.svg')
 c.save();c.translate(x,y);c.scale(size/24,size/24);c.translate(-12,-12)
 stroke(a.path,c,stroke_width*24/20,color)
 c.restore()

def canvas(width):
 height=width*9//16
 s=sk.Surface(width,height)
 c=s.getCanvas();c.scale(width/W,height/H)
 c.clear(WHITE)
 return s,c
def pixels(s):return s.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType)
def save(s,filename,quality=95):
 im=s.makeImageSnapshot()
 if str(filename).endswith('.png'):q=im.encodeToData(sk.kPNG,100)
 else:q=im.encodeToData(sk.kJPEG,quality)
 (ROOT/filename).write_bytes(bytes(q))
if __name__=='__main__':
 # Run a single static layout & typography check.
 s,c=canvas(1280)
 for n,(weight,sz,op,tr,string) in enumerate([(430,114,32,-.012,'DeepL Pro translates your words.'),(452,130,27,-.015,'Do you have a minute?'),(460,136,28,-.013,'Haben Sie eine Minute?'),(415,140,26,-.016,'Hast du einen Moment?')]):
  line=T(string,sz,960,90+n*175,w=weight,op=op,tr=tr)
  print(string, 'bounds',line.box, 'base',round(line.base,1))
  line.accent(c,['DeepL Pro','you','Haben Sie','einen'][n])
 for k,n in enumerate(['Formality','Language','ChevronDown','SwitchHorizontal','Quote']):
  icon(c,n,200+100*k,850,64)
 U('Formality',52,412,942,500).draw(c,INK)
 logo(c,width=485,x=1320,y=858)
 print('Logo',vector('DeepL.svg').box)
 save(s,'review/first.png')

