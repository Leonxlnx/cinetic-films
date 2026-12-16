"""The still, text and camera space for Track it once. Coordinates are in 1080p design pixels."""
from obtain import proj,assets,proof,private,ref,guard
from pathlib import Path
import math,sys,contextlib,functools,time,json
from math import sin,cos,pi,sqrt,floor,ceil,hypot,exp
from functools import lru_cache as memo
from contextlib import contextmanager
import skia as sk
sys.path.insert(1,str(proj.parent.parent/'cinetic-studio'/'scripts'))
import lettering as lt
from PIL import Image
import numpy as np
W,H=1920,1080
X,Y=W/2,H/2
FONT=assets/'Inter.ttf'

# Linear. Inter Display for editorial and issue titles, normal optical size for interface parts.
WHITE=0xFFF7F8F8
BLACK=0xFF090A0C
COAL=0xFF0D0E11
CARBON=0xFF141516
SLATE=0xFF191A1E
LINE=0xFF2C2D31
FAINT=0xFF737681
SILVER=0xFFA0A3AE
PAPER=0xFFE9EAF1
MIST=0xFFD8DBE8
INDIGO=0xFF5E6AD2
AZURE=0xFF6875EE
PERI=0xFF929CFF
IRIS=0xFFB4BCFF
BLUE=0xFF3D499B
PITCH=0xFF151932
PALE=0xFFEEEFFF
A=0xFFACB3FF
B=0xFF9EDBC7
C=0xFFFFB897
TRIO=(A,B,C)
TRANSPARENT=0x00000000

def clamp(u,a=0.,b=1.):
 return max(a,min(b,u))
def norm(t,a=0.,b=1.):
 if b==a:return float(t>=b)
 return clamp((t-a)/(b-a))
def mix(a,b,u):
 return a+(b-a)*u
def lerps(a,b,u):
 return tuple(mix(x,y,u) for x,y in zip(a,b))
def ramp(u):
 return u*u*(3-2*u)
def smooth(t,a=0.,b=1.):
 u=norm(t,a,b);return ramp(u)
def ease(t,a=0.,b=1.):
 u=norm(t,a,b);return u*u*u*(10.+u*(-15.+6.*u))
def back(t,a=0.,b=1.,s=1.15):
 u=norm(t,a,b)-1.;return 1.+u*u*((s+1)*u+s)
def out(t,a=0.,b=1.,p=3.):
 return 1.-(1.-norm(t,a,b))**p
def inn(t,a=0.,b=1.,p=3.):
 return norm(t,a,b)**p
def crest(t,a,b,c):
 return smooth(t,a,b)*(1.-smooth(t,b,c))
def between(t,a,b,c,d):
 return smooth(t,a,b)*(1.-smooth(t,c,d))
def beat(t,b,d=.2):
 x=(t-b)/d
 if x<-3 or x>5:return 0.
 return math.exp(-x*x*.6)
def tween(t,*values,e=smooth):
 """Interpolated time, value pairs with stationary end poses."""
 if t<=values[0]:return values[1]
 for i in range(2,len(values),2):
  if t<=values[i]:return mix(values[i-1],values[i+1],e(t,values[i-2],values[i]))
 return values[-1]
def color(c,d,u):
 u=clamp(u)
 if u<=.00001:return c
 if u>=.99999:return d
 return sum(round(mix(c>>k&255,d>>k&255,u))<<k for k in (0,8,16,24))
def alpha(c,a):
 return (c&0xffffff)|(round((c>>24)*clamp(a))<<24)
def channels(c):
 return tuple((c>>k)&255 for k in (16,8,0))

def pt(x,y):return sk.Point(float(x),float(y))
def point(x,y):return (float(x),float(y))
def grad(a,b,*steps,tile=sk.TileMode.kClamp):
 """A material edge. Supply (fraction, ARGB) stops sorted near to far, or bare colors."""
 if isinstance(steps[0],(list,tuple)):
  pos,colors=zip(*steps)
 else:pos=None;colors=steps
 return sk.GradientShader.MakeLinear([pt(*a),pt(*b)],list(colors),None if pos is None else list(pos),tile)
def radial(x,y,r,*stops):
 if isinstance(stops[0],(list,tuple)):
  pos,colors=zip(*stops)
 else:pos=None;colors=stops
 return sk.GradientShader.MakeRadial(pt(x,y),float(r),list(colors),None if pos is None else list(pos),sk.TileMode.kClamp)
def paint(c,a=1.,w=0.,blur=0.,cap=True,aa=True,blend=None,dash=None):
 p=sk.Paint(AntiAlias=aa)
 if isinstance(c,int):
  p.setColor(alpha(c,a))
 elif c is None:
  p.setAlphaf(clamp(a))
 else:
  p.setShader(c);p.setAlphaf(clamp(a));p.setDither(True)
 if w:
  p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(max(.08,w))
  p.setStrokeJoin(sk.Paint.kRound_Join)
  if cap:p.setStrokeCap(sk.Paint.kRound_Cap)
 if blur>.24:
  p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,float(blur),True))
 if blend is not None:p.setBlendMode(blend)
 if dash:p.setPathEffect(sk.DashPathEffect.Make(*dash))
 return p
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rect2(l,t,r,b):return sk.Rect.MakeLTRB(l,t,r,b)
def poly(pts,close=True):
 p=sk.Path()
 for i,xy in enumerate(pts):
  if i:p.lineTo(*xy)
  else:p.moveTo(*xy)
 if close:p.close()
 return p
def linepath(*pts):
 return poly(pts,False)
def pathbounds(path):
 b=path.computeTightBounds();return (b.left(),b.top(),b.right(),b.bottom())
def pathrect(x,y,w,h,r=0.):
 p=sk.Path()
 if r:p.addRoundRect(rect(x,y,w,h),r,r)
 else:p.addRect(rect(x,y,w,h))
 return p
def oval(x,y,r,ry=None):
 return sk.Path.Oval(rect(x-r,y-(ry or r),2*r,2*(ry or r)))
def movepath(path,x=0.,y=0.,s=1.,sy=None):
 o=sk.Path();path.transform(sk.Matrix.MakeAll(s,0,x,0,s if sy is None else sy,y,0,0,1),o)
 return o
def centerpath(path):
 l,t,r,b=pathbounds(path);return ((l+r)*.5,(t+b)*.5)

@memo(800)
def shape(text,weight=460,op=32,track=-.018,tab=False):
 if weight<350 or weight>550:raise ValueError((text,weight))
 return lt.shape(FONT,text,axes={'wght':weight,'opsz':op},tracking=track,features={'tnum':bool(tab)})
@memo(1000)
def _ink(text,size,x,y,align,center,weight,op,track,tab):
 return shape(text,weight,op,track,tab).place(size,x,y,align=align,center_ink=center)
def title(text,size,x=X,y=Y,align=.5,weight=460,track=-.018,op=32,base=False):
 return _ink(text,size,x,y,align,not base,weight,op,track,False)
def label(text,size,x,y,align=0.,weight=455,track=-.011,op=14,base=False,tab=False):
 return _ink(text,size,x,y,align,not base,weight,op,track,tab)

class Desk:
 """A fixed film plane. Every drawing instruction uses local coordinates."""
 def __init__(self,width=1920,height=None,bg=BLACK,scale=None):
  self.width=width;self.height=height if height else round(width*9/16)
  self.scale=scale if scale else self.width/W
  self.surface=sk.Surface(self.width,self.height)
  self.cv=c=self.surface.getCanvas()
  c.clear(bg);c.scale(self.scale,self.scale)
 def image(self):return self.surface.makeImageSnapshot()
 def rgba(self):return self.image().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
 def pil(self):
  return Image.fromarray(self.rgba()).convert('RGB')
 def save(self,name,quality=96):
  self.pil().save((proof/name if not Path(name).is_absolute() else name),quality=quality,subsampling=0)
 @contextmanager
 def pose(self,x=0.,y=0.,s=1.,sy=None,angle=0.,pivot=None):
  c=self.cv;c.save()
  try:
   if x or y:c.translate(x,y)
   if pivot:c.translate(*pivot)
   if angle:c.rotate(angle)
   if sy is not None or s!=1.:c.scale(s,s if sy is None else sy)
   if pivot:c.translate(-pivot[0],-pivot[1])
   yield
  finally:c.restore()
 @contextmanager
 def cut(self,shape,outside=False,aa=True):
  c=self.cv;c.save()
  try:
   mode=sk.ClipOp.kDifference if outside else sk.ClipOp.kIntersect
   if isinstance(shape,sk.Path):c.clipPath(shape,mode,aa)
   elif isinstance(shape,sk.RRect):c.clipRRect(shape,mode,aa)
   else:c.clipRect(shape if isinstance(shape,sk.Rect) else rect2(*shape),mode,aa)
   yield
  finally:c.restore()
 @contextmanager
 def layer(self,a=1.,bounds=None,blur=0.,blend=None):
  c=self.cv
  if a>=.999 and blur<.25 and blend is None:yield;return
  p=paint(None,a,blend=blend)
  if blur>.24:p.setImageFilter(sk.ImageFilters.Blur(blur,blur))
  c.saveLayer(rect2(*bounds) if bounds is not None else None,p)
  try:yield
  finally:c.restore()
 def field(self,c,a=1.):
  if a>.001:self.cv.drawPaint(paint(c,a))
 def box(self,x,y,width,h,c,r=0.,a=1.,**kw):
  if width<=0. or h<=0. or a<.002:return
  p=paint(c,a,**kw)
  if r<=0.:self.cv.drawRect(rect(x,y,width,h),p)
  else:self.cv.drawRoundRect(rect(x,y,width,h),r,r,p)
 def circle(self,x,y,r,c,a=1.,**kw):
  if r>0 and a>=.002:self.cv.drawCircle(x,y,r,paint(c,a,**kw))
 def path(self,path,c,a=1.,**kw):
  if a>=.002:self.cv.drawPath(path,paint(c,a,**kw))
 def line(self,x,y,X,Y,c,w=1.,a=1.,**kw):
  if a>=.002 and w>0:self.cv.drawLine(x,y,X,Y,paint(c,a,w,**kw))
 def text(self,ink,c=WHITE,a=1.,**kw):
  self.path(ink.path,c,a,**kw)
  return ink
 def headline(self,text,size,x=X,y=Y,c=WHITE,a=1.,**kw):
  return self.text(title(text,size,x,y,**kw),c,a)
 def ui(self,text,size,x,y,c=WHITE,a=1.,**kw):
  return self.text(label(text,size,x,y,**kw),c,a)
 def bitmap(self,img,x=0.,y=0.,w=None,h=None,a=1.):
  if a<.002:return
  if w is None or h is None:self.cv.drawImage(img,x,y,sk.SamplingOptions(),paint(None,a))
  else:self.cv.drawImageRect(img,rect(x,y,w,h),sk.SamplingOptions(sk.FilterMode.kLinear),paint(None,a))
 def svg(self,svg,x,y,size,center=True):
  base=svg.containerSize()
  shift=(-.5*base.width(),-.5*base.height()) if center else (0.,0.)
  with self.pose(x,y,size/base.width()):
   self.cv.translate(*shift);svg.render(self.cv)

@memo(12)
def symbol(name):
 return sk.SVGDOM.MakeFromStream(sk.FILEStream(str(assets/(name+'.svg'))))
@memo(16)
def native_plate(fn,params=(),w=W,h=H,bg=BLACK,dx=0.,dy=0.):
 """Cache an unchanged native-resolution light field or transparent panel under animated foreground art."""
 d=Desk(int(w),int(h),bg,scale=1.)
 with d.pose(dx,dy):fn(d,*params)
 return d.image()
def lightplate(d,fn,params=(),alpha=1.):
 if alpha<.002:return
 if d.scale<.355 and alpha>.999:
  fn(d,*params)
 else:d.bitmap(native_plate(fn,params),0.,0.,W,H,alpha)
def signature(d,y=Y,width=534,a=1.):
 """Official path and intrinsic proportions, kept intact. Visible midpoint measured separately."""
 with d.layer(a,(X-width*.55,y-width*.19,X+width*.55,y+width*.19)):
  d.svg(symbol('wordmark-light'),X,y,width)

if __name__=='__main__':
 report=lt.font_report(FONT);print(report)
 d=Desk(1280,bg=COAL);guard.budget(proj,10)
 for i,(w,o,t) in enumerate([(430,32,-.019),(460,32,-.018),(490,32,-.021),(450,26,-.021)]):
  s=title('Track it once in Linear.',139.,X,155+i*182,weight=w,op=o,track=t)
  print(w,o,t,s.ink,s.baseline,flush=True)
  d.text(s,WHITE);d.text(s.select('once'),grad((X-180,0),(X+160,0),PERI,IRIS))
  d.ui(f'{w}   /   {o}   /   {t}',23,46,87+i*182,SILVER,tab=True)
 d.ui('Exported PDFs are blank',51.,340.,970.,WHITE,weight=485)
 d.ui('ENG-421',42.,1032.,970.,SILVER,tab=True)
 with d.pose(-110,0):
  with d.cut((1370,900,1970,1038)):
   d.svg(symbol('wordmark-light'),1620,962,420)
 d.save('type-sheet.png')
 print('ready')
