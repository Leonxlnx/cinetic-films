from pathlib import Path
import os,sys,time,json,math,hashlib
from math import *
from functools import lru_cache
from dataclasses import dataclass,replace,asdict
src=Path(__file__).parent.resolve()
proj=src.parent
sys.path.insert(1,str(proj.parent))
sys.dont_write_bytecode=True
import guard
guard.gentle()
import numpy as np
import cv2 as cv
import skia as sk
from PIL import Image,ImageDraw
cv.setNumThreads(1)
assets=proj/'assets'
proof=proj/'proof'
private=proj/'private'
output=proj/'output'
V=lambda *v:np.array(v,dtype='f4')
def unit(a):
 return np.asarray(a)/np.maximum(1e-8,np.linalg.norm(a,axis=-1,keepdims=True))
def clip(x):
 return min(max(float(x),0.),1.)
def ramp(f,a,b):
 return clip((f-a)/(b-a))
def smooth(f,a=0,b=1):
 t=ramp(f,a,b)
 return t*t*(3-2*t)
def flow(f,a=0,b=1,e=2.3):
 t=ramp(f,a,b)
 return t**e/(t**e+(1.-t)**e)
def out(f,a=0,b=1,e=3):
 return 1.-(1.-ramp(f,a,b))**e
def pulse(f,center,width):
 return exp(-((f-center)/width)**2)
def mix(a,b,x):
 return a+(b-a)*x
def curve(a,b,k):
 if isinstance(a,(list,tuple)):return tuple(curve(x,y,k) for x,y in zip(a,b))
 return mix(a,b,k)
def tween(f,pairs,func=smooth):
 if f<=pairs[0][0]:return pairs[0][1]
 for (a,x),(b,y) in zip(pairs,pairs[1:]):
  if f<=b:return curve(x,y,func(f,a,b))
 return pairs[-1][1]
def surf(w,h,clear=sk.ColorTRANSPARENT):
 s=sk.Surface(int(w),int(h)); c=s.getCanvas(); c.clear(clear)
 return s,c
def pixels(s):
 im=s.makeImageSnapshot()
 return cv.cvtColor(np.asarray(im),cv.COLOR_BGRA2RGBA)
def bgraimage(a,opaque=False):
 kind=sk.AlphaType.kOpaque_AlphaType if opaque else sk.AlphaType.kPremul_AlphaType
 return sk.Image.fromarray(np.ascontiguousarray(a),colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=kind)
def skimage(a,opaque=True):
 return bgraimage(cv.cvtColor(a,cv.COLOR_RGBA2BGRA),opaque)
def save(a,path):
 Image.fromarray(a).save(path,quality=95)
def sample(x):
 return sk.SamplingOptions(sk.FilterMode.kLinear)
@lru_cache(maxsize=12)
def pyramid(im,level):
 w=im.width()//(2**level);h=im.height()//(2**level)
 return bgraimage(cv.resize(np.asarray(im),(max(1,w),max(1,h)),interpolation=cv.INTER_AREA),im.isOpaque())
def overlay(c,img,x,y,w=None,h=None,alpha=1):
 if w is None:w=img.width()
 if h is None:h=img.height()*w/img.width()
 box=sk.Rect.MakeXYWH(x,y,w,h)
 if alpha<=0 or c.quickReject(box):return
 shrink=img.width()/max(.5,abs(w*c.getTotalMatrix().getScaleX()))
 if shrink>1.92 and img.width()>=500:img=pyramid(img,max(1,int(log2(shrink))))
 paint=sk.Paint(AntiAlias=False,Alphaf=clip(alpha))
 if img.isOpaque() and alpha>=1.:paint.setBlendMode(sk.BlendMode.kSrc)
 c.drawImageRect(img,box,sample(w/img.width()),paint)
def hexcol(s,a=1):
 return (round(255*clip(a))<<24)|int(s.strip('#'),16)
def rgba(c,a=1):
 if isinstance(c,str):return hexcol(c,a)
 return c&0xffffff | round((c>>24)*clip(a))<<24
def path(d):
 import re
 p=sk.Path()
 for s in re.findall(r'[MLCQZ][^MLCQZ]*',d):
  op={'M':p.moveTo,'L':p.lineTo,'C':p.cubicTo,'Q':p.quadTo,'Z':p.close}[s[0]]
  op(*[float(x) for x in re.findall(r'-?(?:\d+(?:\.\d*)?|\.\d+)',s[1:])])
 return p
def font(size,k=0):
 f=sk.Font(face(k),size)
 f.setSubpixel(True);f.setHinting(sk.FontHinting.kNone);f.setLinearMetrics(True)
 return f
@lru_cache(None)
def face(k):
 f=(proj.parent/'assets'/(['Text.ttf','Book.ttf','Display.ttf','Semibold.ttf'][k])) if isinstance(k,int) else Path(k)
 t=sk.Typeface.MakeFromFile(str(f))
 if t is None:raise FileNotFoundError(f)
 return t
def paint(col='FFFFFF',opacity=1,stroke=0):
 p=sk.Paint(Color=rgba(col,opacity),AntiAlias=True)
 if stroke:
  p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
 return p
def label(c,s,x,y,size,color='FFFFFF',align=.5,f=0,opacity=1):
 ft=font(size,f)
 w=ft.measureText(s)
 c.drawString(s,x-align*w,y,ft,paint(color,opacity))
 return w
