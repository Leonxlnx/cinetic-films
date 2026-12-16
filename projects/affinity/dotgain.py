"""Image reconstruction filters for the real Landsat picture.

The image remains in page coordinates. Magnification should recover a real
detail in the source, not a resampled version of the previous video frame.
Use CPU-only trilinear filtering below one pixel of output per loaded photosite.
"""
import bench as b
from functools import lru_cache
import plate
from plate import cv, np, Image
import skia as sk
from math import floor,ceil,hypot
import os,sys
AREA=(120,-20,1720,1118)
MIP=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)
BASE=sk.SamplingOptions(sk.FilterMode.kLinear)
CUBIC=sk.SamplingOptions(sk.CubicResampler.CatmullRom())
MODE='detail'
def selection():
 a,b,c,d=AREA
 x0,y0,x1,y1=plate.CROP
 k=(x1-x0)/plate.SIDE
 def source(u,v,side):return side(u+(v[0]-v[1])*k)
 x=source(x0,(a,plate.PX),floor)
 y=source(y0,(b,plate.PY),floor)
 r=source(x0,(c,plate.PX),ceil)
 t=source(y0,(d,plate.PY),ceil)
 return (x,y,r,t),(plate.PX+(x-x0)/k,plate.PY+(y-y0)/k,(r-x)/k,(t-y)/k)
def materialize():
 crop,reg=selection()
 with Image.open(b.path('assets/mississippi.jpg'))as src:
  a=np.asarray(src.crop(crop))
 print('Actual source pixels',a.shape,reg,flush=True)
 g=np.empty_like(a)
 for y in range(0,len(a),170):
  if y%680==0:b.budget()
  g[y:y+170]=plate.transform(a[y:y+170],*plate.look(2))
 cv.imwrite(str(b.path('cache/raised.png')),cv.cvtColor(g,cv.COLOR_RGB2BGR),[cv.IMWRITE_PNG_COMPRESSION,1])
 b.write('tests/raised.json',dict(crop=crop,reg=reg,shape=a.shape))
def read(p):
 img=cv.imread(str(b.path(p)))
 if img is None:raise FileNotFoundError(p)
 buf=cv.cvtColor(img,cv.COLOR_BGR2BGRA)
 src=sk.Image.fromarray(buf,colorType=sk.kBGRA_8888_ColorType,alphaType=sk.kOpaque_AlphaType,copy=True)
 dst=src.withDefaultMipmaps()
 assert dst.hasMipmaps()
 return dst
@lru_cache(1)
def raised():
 return read('cache/raised.png')
def sampling(c,img,rect):
 m=c.getTotalMatrix()
 axis=hypot(m.getScaleX(),m.getSkewY())
 zoom=axis*rect[2]/img.width()
 if MODE=='proof':return BASE
 if zoom<.995:return MIP
 if MODE=='cubic'and zoom>1.12:return CUBIC
 return BASE
def detail(c):
 from stock import draw,fade
 xform=c.getTotalMatrix()
 z=hypot(xform.getScaleX(),xform.getSkewY())
 if MODE in ('proof','mip'):return False
 strength=fade(z,1.31,1.96)
 if strength<=.00001:return False
 crop,reg=selection()
 pic=raised()
 if strength<1:
  base=plate.image(2)
  draw(c,base,plate.PHOTO_BOX,sampling=sampling(c,base,plate.PHOTO_BOX))
 draw(c,pic,reg,sampling=sampling(c,pic,reg),opacity=strength)
 return True
def compare():
 # Each cell is an unscaled crop of one actual 1920 × 1080 still.
 global MODE
 import coda
 import stock
 from PIL import ImageDraw,ImageFont
 cells=[(1099,270,827),(1192,1473,107),(1766,1331,120),(1836,1310,546),(1883,1558,290),(2305,1369,395)]
 modes=['proof','mip','detail','cubic']
 width,height=342,222
 out=Image.new('RGB',(4*(width+2)+66,len(cells)*(height+2)+30),'#171b19')
 pen=ImageDraw.Draw(out)
 f=ImageFont.truetype(str(b.path('assets/inter.ttf')),16)
 for i,(frame,x,y) in enumerate(cells):
  pen.text((6,34+i*(height+2)),str(frame),fill='white',font=f)
  for n,mode in enumerate(modes):
   if i==0:pen.text((66+n*(width+2),6),mode,fill='white',font=f)
   MODE=mode
   s=sk.Surface(width,height)
   c=s.getCanvas();c.translate(-x,-y)
   coda.show(c,frame)
   frame_rgb=stock.srgb(s)
   out.paste(Image.fromarray(frame_rgb),(66+n*(width+2),30+i*(height+2)))
  b.budget()
 out.save(b.path('proof/sites.png'))
 MODE='detail'
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 sys.modules['dotgain']=sys.modules[__name__]
 if 'tails' in sys.argv:
  import string_tail
  string_tail.listen()
 if 'view' not in sys.argv:materialize()
 compare()
