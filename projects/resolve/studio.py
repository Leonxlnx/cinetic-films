"""Drawing tools. Device coordinates are resolved at each output size."""
import sys, os, math, functools
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
import skia as sk
import uharfbuzz as hb
from functools import lru_cache as memo
from math import sin,cos,pi,sqrt,exp,log
W,H=1920,1080
WHITE=0xf9fafa; TEXT=0xf6f7f8; MUTED=0x9b9b9f; TRACK=0x292a2f; CHROME=0x222328; RIM=0x121215; RED=0xf2594a
BLACK=0x0b0c0e
def unit(t):return max(0.,min(1.,t))
def progress(f,start,end):return unit((f-start)/(end-start))
def soft(q):return q*q*(3-2*q)
def film(q):return (q*q*q)/(q*q*q+(1-q)**3)
def glide(q):return q*q/(q*q+(1-q)**2)
def out(q):return 1-(1-q)**4
def ins(q):return q*q*q*q
def lerp(a,b,p):return a+(b-a)*p
def geo(a,b,p):return a*exp(p*log(b/a))
def step(f,a,b,curve=glide):return curve(progress(f,a,b))
def tween(f,a,b,c,d,curve=glide):return lerp(c,d,step(f,a,b,curve))
def key(f,*poses,ease=glide):
 if f<=poses[0][0]:return poses[0][1]
 for (a,x,*_),(b,y,*z) in zip(poses,poses[1:]):
  if f<=b:return tween(f,a,b,x,y,z[0] if z else ease)
 return poses[-1][1]
def arc(t,a,b,c):return tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,b,c))
def point(f,*poses):
 if f<=poses[0][0]:return poses[0][1:3]
 for start,end in zip(poses,poses[1:]):
  a,x,y=start[:3]; b,u,v=end[:3]
  if f<=b:
   mid=((x+u)/2,(y+v)/2) if len(end)<4 else end[3]
   return arc(step(f,a,b,end[4] if len(end)>4 else glide),(x,y),mid,(u,v))
 return poses[-1][1:3]
def color(k,a=1):return (round(255*unit(a))<<24)|int(k)
def ink(k,a=1,d=0):
 p=sk.Paint(Color=color(k,a),AntiAlias=True)
 if d:
  p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(d);p.setStrokeJoin(sk.Paint.kRound_Join);p.setStrokeCap(sk.Paint.kRound_Cap)
 return p
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def box(c,x,y,w,h,k,r=0,a=1,d=0):
 if w<=0 or h<=0 or a<=0:return
 p=ink(k,a,d)
 if r:c.drawRoundRect(rect(x,y,w,h),r,r,p)
 else:c.drawRect(rect(x,y,w,h),p)
def clip(c,x,y,w,h,r=0):
 if r:c.clipRRect(sk.RRect.MakeRectXY(rect(x,y,w,h),r,r),True)
 else:c.clipRect(rect(x,y,w,h),True)
def shadow(c,x,y,w,h,r,sig,a,dy=2,k=0x000000):
 p=ink(k,a);p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,sig,True))
 c.drawRoundRect(rect(x,y+dy,w,h),r,r,p)
def ring(c,x,y,r,k,a=1,d=0):c.drawCircle(x,y,r,ink(k,a,d))
def line(c,x,y,u,v,k,d=1,a=1):c.drawLine(x,y,u,v,ink(k,a,d))
def poly(c,pts,k,d=0,a=1,closed=False):
 p=sk.Path()
 for i,pt in enumerate(pts):
  if i:p.lineTo(*pt)
  else:p.moveTo(*pt)
 if closed or not d:p.close()
 c.drawPath(p,ink(k,a,d))
def linear(x,y,u,v,ks,alpha=1,pos=None):
 p=ink(WHITE,alpha)
 p.setShader(sk.GradientShader.MakeLinear([(x,y),(u,v)],[color(k) for k in ks],pos))
 return p
def grad(c,x,y,w,h,ks,r=0,a=1,vert=True):
 p=linear(x,y,x if vert else x+w,y+h if vert else y,ks,a)
 c.drawRoundRect(rect(x,y,w,h),r,r,p)
def ellipsis(c,x,y,k=MUTED):
 for i in [-1,0,1]:ring(c,x+i*5,y,1.35,k)
def chevron(c,x,y,k=MUTED,r=4,d=1.5,ang=0):
 c.save();c.translate(x,y);c.rotate(ang);poly(c,[(-r,-.5*r),(0,.5*r),(r,-.5*r)],k,d);c.restore()
def tri(c,x,y,r,k,ang=0,rim=0,a=1):
 c.save();c.translate(x,y);c.rotate(ang)
 pts=[(-r*.64,-r),(r,0),(-r*.64,r)]
 if rim:poly(c,pts,BLACK,rim+1,a,True)
 poly(c,pts,k,0,a);c.restore()
def spin(c,x,y,r,k,a=1,d=1.5,ang=-135,span=282):
 c.drawArc(rect(x-r,y-r,2*r,2*r),ang,span,False,ink(k,a,d))
def reset(c,x,y,k=MUTED,r=6):
 spin(c,x,y,r,k,1,1.2,-173,305)
 poly(c,[(x-r,y-r*.88),(x-r,y+.3),(x-r*.17,y+.3)],k,1.2)
FONTS=['segoeui.ttf','seguisb.ttf','segoeuil.ttf','segoeuisl.ttf']
@memo(None)
def face(index):
 name=Path('C:/Windows/Fonts')/FONTS[index]
 tf=sk.Typeface.MakeFromFile(str(name))
 if not tf:raise RuntimeError('Missing '+str(name))
 h=hb.Font(hb.Face(name.read_bytes()));h.scale=(4096,4096);hb.ot_font_set_funcs(h)
 return tf,h
@memo(128)
def font(size,weight):
 tf=face(weight)[0];f=sk.Font(tf,size)
 f.setSubpixel(True);f.setLinearMetrics(True)
 f.setHinting(sk.FontHinting.kNone);f.setEdging(sk.Font.Edging.kAntiAlias)
 return f
@memo(2100)
def shape(s,size,weight,tracking):
 h=face(weight)[1]
 buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties()
 hb.shape(h,buf,{'kern':True,'tnum':True})
 pen=0;glyphs=[];xs=[]
 for g,p in zip(buf.glyph_infos,buf.glyph_positions):
  if not g.codepoint:raise ValueError((s,'missing glyph'))
  glyphs.append(g.codepoint)
  xs.append(pen+p.x_offset*size/4096)
  pen+=p.x_advance*size/4096+tracking
 b=sk.TextBlobBuilder()
 b.allocRunPosH(font(size,weight),glyphs,xs,0)
 return b.make(),pen-tracking
def tx(c,s,x,y,z,k=TEXT,align=.5,w=0,track=0,a=1,base=False):
 if not s or a<=0:return 0
 b,width=shape(str(s),z,w,track)
 c.drawTextBlob(b,x-align*width,y if base else y+.341*z,ink(k,a))
 return width
def textw(s,z,w=0,track=0):return shape(str(s),z,w,track)[1]
def cursor(c,x,y,p=0,size=1,a=1):
 if a<=0:return
 c.save();c.translate(x,y);sc=size*(1-.115*p);c.scale(sc,sc)
 path=sk.Path();path.moveTo(0,0)
 for pt in [(0,28),(7.7,21.5),(13.2,33.8),(18.8,31.2),(13.3,19.5),(23.9,19.2)]:path.lineTo(*pt)
 path.close();c.save();c.translate(.4,2.1)
 sh=ink(0,.66*a);sh.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,1.7))
 c.drawPath(path,sh);c.restore()
 c.drawPath(path,ink(WHITE,a,3.8));c.drawPath(path,ink(0x101112,a));c.restore()
def press(f,t):return step(f,t-4,t+1,soft)-step(f,t+1,t+11,soft)
def canvas(w=1920,h=1080,k=0x111215):
 img=np.empty((h,w,4),np.uint8)
 s=sk.Surface(img,colorType=sk.kBGRA_8888_ColorType)
 c=s.getCanvas();c.clear(color(k));c.scale(w/1920,h/1080)
 return s,c,img
sample=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kNone)
def picture(arr):
 if arr.ndim==2:arr=cv.cvtColor(arr,cv.COLOR_GRAY2BGRA)
 elif arr.shape[2]==3:arr=cv.cvtColor(arr,cv.COLOR_BGR2BGRA)
 return sk.Image.fromarray(arr,colorType=sk.kBGRA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType,copy=True)
@memo(64)
def read(path):return picture(cv.imread(str(R/path),-1))
def draw(c,pic,x,y,w,h,a=1,src=None,r=0,mode=None):
 if a<=0 or w<=0 or h<=0:return
 if r:c.save();clip(c,x,y,w,h,r)
 p=sk.Paint(AntiAlias=True);p.setAlphaf(unit(a))
 if mode:p.setBlendMode(mode)
 if isinstance(pic,np.ndarray):pic=picture(pic)
 if src is None:c.drawImageRect(pic,rect(x,y,w,h),sample,p)
 else:c.drawImageRect(pic,rect(*src),rect(x,y,w,h),sample,p)
 if r:c.restore()
def camera(c,zoom,cx,cy,dx=960,dy=540,theta=0):
 c.translate(dx,dy);c.scale(zoom,zoom)
 if theta:c.rotate(theta)
 c.translate(-cx,-cy)
def store(name,im,q=95):
 path=R/'review'/name
 cv.imwrite(str(path),im,[cv.IMWRITE_JPEG_QUALITY,q])
 return path
def tc(sec,rate=25,hr=1):
 nf=int(max(0,sec)*rate+.0001)
 return f'{hr:02}:{nf//(60*rate)%60:02}:{nf//rate%60:02}:{nf%rate:02}'


