"""Soft shadows in local object space.

The opaque page and two large opaque controls are continuously in motion.
The penumbra is painted in the same space as the object and kept throughout
the motion. Varying the raster kernel on every subframe would make moving
edges breathe at small sizes.
"""
from stock import sk,ceil,rect,draw,inside
from functools import lru_cache

TREATMENT='ink'

@lru_cache(5)
def matte(w,h,color,radius,sigma,res):
 pad=ceil((4*sigma+5)*res)
 width=ceil(w*res)+2*pad
 height=ceil(h*res)+2*pad
 surf=sk.Surface(width,height)
 cv=surf.getCanvas()
 cv.clear(0)
 cv.translate(pad,pad)
 cv.scale(res,res)
 rect(cv,0,0,w,h,color,radius,0,sigma)
 return surf.makeImageSnapshot(),pad/res,width/res,height/res

def under(c,x,y,w,h,color,radius,sigma,strength=1.):
 if strength<=.0001:return
 if TREATMENT=='direct':
  from stock import alpha
  rect(c,x,y,w,h,alpha(color,strength),radius,0,sigma)
  return
 # This inset is hidden by the fully opaque face. Leave the rounded
 # shoulders and the y offset inside the painted strip.
 margin=abs(y)+abs(x)+radius+7.
 resolution=1.5 if sigma<=9. else .75
 image,pad,sx,sy=matte(w,h,color,radius,sigma,resolution)
 if TREATMENT=='full':
  draw(c,image,(x-pad,y-pad,sx,sy),opacity=strength)
 else:
  with inside(c,(x+margin,y+margin,w-2*margin,h-2*margin),True,False):
   draw(c,image,(x-pad,y-pad,sx,sy),opacity=strength)
