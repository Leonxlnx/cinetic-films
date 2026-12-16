"""Resolve thin rules on the translating print with a short line integral.

The print has exactly one fixed scale while leaving the picture. Each shutter
subsample has an analytic horizontal width from the current release velocity.
The triplet of samples in cut.py then supplies its vertical motion and the
separate changes to the still-editable drawing underneath it.
"""
import bench as b
from stock import *
from math import floor,ceil
from functools import lru_cache
import dotgain
PAD=86
SPACING=.091
ENABLED=True

@lru_cache(1)
def page(paint_page,scale,fx,fy):
 # Match the fractional origin of the print before it leaves the preview.
 # Otherwise the halftone and 32 tiny lines change sampling under the cut.
 width=ceil(W*scale+fx)+2*PAD
 height=ceil(H*scale+fy)+2*PAD
 s=sk.Surface(width,height)
 c=s.getCanvas();c.clear(0)
 with at(c,PAD+fx,PAD+fy,scale):paint_page(c)
 raw=s.makeImageSnapshot().toarray(colorType=sk.kBGRA_8888_ColorType,alphaType=sk.kPremul_AlphaType)
 assert raw.shape==(height,width,4)
 return raw

@lru_cache(6)
def slab(paint_page,scale,size,fx,fy):
 photo=page(paint_page,scale,fx,fy)
 if size<=1:return photo
 cv=b.cv()
 return cv.blur(photo,(size,1),borderType=cv.BORDER_CONSTANT)

@lru_cache(5)
def plate(paint_page,scale,width,fx=0.,fy=0.):
 a=2*floor((width-1)/2)+1
 p=slab(paint_page,scale,a,fx,fy)
 k=.5*(width-a)
 if k>.001:
  q=slab(paint_page,scale,a+2,fx,fy)
  p=b.cv().addWeighted(p,1.-k,q,k,0.)
 return sk.Image.fromarray(p,colorType=sk.kBGRA_8888_ColorType,alphaType=sk.kPremul_AlphaType,copy=True)

def sweep(c,x,y,vx,z,paint_page,origin):
 if not ENABLED:
  with at(c,x,y,z):paint_page(c)
  return
 m=c.getTotalMatrix()
 scale=m.getScaleX()
 assert abs(m.getScaleY()-scale)<1e-6 and m.getSkewX()==m.getSkewY()==0
 px=x*scale+m.getTranslateX()
 py=y*scale+m.getTranslateY()
 ox=origin[0]*scale+m.getTranslateX()
 oy=origin[1]*scale+m.getTranslateY()
 fx=ox-floor(ox);fy=oy-floor(oy)
 length=max(1.,round(abs(vx)*SPACING*scale*4)/4)
 rendered=plate(paint_page,z*scale,length,fx,fy)
 where=(px-PAD-fx,py-PAD-fy,rendered.width(),rendered.height())
 with save(c):
  c.resetMatrix()
  draw(c,rendered,where,sampling=LINEAR)
