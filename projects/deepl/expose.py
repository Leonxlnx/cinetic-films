"""CPU vector exposure, in-place and strip bounded. The source remains a
fractional motion function. Every open-shutter sample is a fresh evaluation.
"""
from shutter import *
import cv2 as cv
cv.setNumThreads(1)
class Exposure:
 def __init__(self,width=1920,inside=1.,table=None):
  self.width=width
  self.height=width*9//16
  self.inside=inside
  self.ratio=width/W
  self.motion=read() if table is None else table
  self.pixels=np.empty((self.height,self.width,4),np.uint8)
  self.total=np.empty_like(self.pixels,dtype=np.uint16)
  info=sk.ImageInfo.Make(self.width,self.height,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
  self.surface=sk.Surface.MakeRasterDirect(info,self.pixels)
  self.c=self.surface.getCanvas()
  self.c.scale(self.ratio,self.ratio)
  self.level=self.c.getSaveCount()
  self.n=1
  self.aperture=0.
  self.index=-1
  self.cache=False
 def pose(self,t):
  self.c.clear(WHITE)
  frame(self.c,t)
  return self.pixels
 def options(self,i):
  speed,top,bottom=self.motion[i]
  n,aperture=exposure(speed,self.width,self.inside)
  if i in HARD_CUTS or i>=HOLD:n,aperture=1,0.
  return n,aperture,top,bottom
 def draw(self,i,options=None,uncropped=False):
  """Returned memory is replaced at the next call. Copy before retaining."""
  if not 0<=i<DURATION:raise IndexError(i)
  if self.cache and i>=HOLD and not options:return self.pixels
  n,aperture,top,bot=options or self.options(i)
  self.n=n;self.aperture=aperture
  self.index=i
  self.cache=bool(i>=HOLD and not options)
  rays=ray_times(i,n,aperture)
  self.pose(next(rays))
  if self.c.getSaveCount()!=self.level:raise RuntimeError('Unbalanced save stack, frame %s'%i)
  if n==1:return self.pixels
  if uncropped:top=0;bot=H
  a=max(0,math.floor(top*self.ratio))
  b=min(self.height,math.ceil(bot*self.ratio))
  dst=self.pixels[a:b]
  tmp=self.total[a:b]
  tmp[:]=dst
  self.c.save()
  if a or b<self.height:
   # Use an integer device-space boundary. The strip already extends
   # 68 native pixels beyond every text, shadow and stroke in the pose.
   self.c.resetMatrix()
   clip(self.c,0,a,self.width,b)
   self.c.scale(self.ratio,self.ratio)
  for t in rays:
   self.pose(t)
   cv.add(tmp,dst,dst=tmp,dtype=cv.CV_16U)
  self.c.restore()
  cv.convertScaleAbs(tmp,dst,1./n,0)
  return self.pixels
 def still(self,i,filename):
  self.draw(i)
  cv.imwrite(str(ROOT/filename),self.pixels)

