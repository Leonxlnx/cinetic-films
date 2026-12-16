"""Read the picture area of the USGS plate and make deterministic HSL proofs.

Coordinates are independent of the contour. Moving a node changes the crop,
never the aspect ratio or position of the placed photograph.
"""
import bench as b
from functools import lru_cache
import numpy as np
from PIL import Image
cv=b.cv()
SIDE=2670
PX,PY=-704,-572
PHOTO_BOX=(PX,PY,SIDE,SIDE)
CROP=(320,770,7480,7930)
FULL=51
CORRECTED=38

def load(dimension=SIDE):
 # The printed USGS sheet is 7800 x 8400. The satellite image alone spans
 # x = 300...7499 and y = 750...7949. Ten source pixels of inset per side
 # at the working half-size leave every piece of furniture outside the crop.
 with Image.open(b.P/'assets'/'mississippi.jpg')as src:
  if src.size!=(7800,8400):raise ValueError(src.size)
  if dimension<3590:src.draft('RGB',(3700,3700))
  k=src.width/7800
  cropped=src.crop(tuple(round(j*k)for j in CROP))
  return np.asarray(cropped.resize((dimension,dimension),Image.Resampling.LANCZOS))
def cyan_weights(h):
 d=np.abs(h-180)
 return np.clip((48-d)/28,0,1)
def transform(rgb,hue=0,sat=0,light=0):
 if not (hue or sat or light):return rgb
 hls=cv.cvtColor(rgb.astype(np.float32)/255,cv.COLOR_RGB2HLS)
 weight=cyan_weights(hls[...,0])
 live=weight>0
 hls[...,0]+=weight*hue
 if sat>0:hls[...,2]+=(1-hls[...,2])*weight*(sat/100)
 else:hls[...,2]*=1+weight*(sat/100)
 if light>0:hls[...,1]+=(1-hls[...,1])*weight*(light/100)
 else:hls[...,1]*=1+weight*(light/100)
 out=cv.cvtColor(hls,cv.COLOR_HLS2RGB)
 result=np.clip(out*255+.5,0,255).astype(np.uint8)
 result[~live]=rgb[~live]
 return result
def look(code):
 # The two choices are the same cyan channel with one slider moved.
 return {0:(0,0,0),1:(FULL,0,0),2:(FULL,12,17),3:(CORRECTED,12,17),4:(30,0,0),5:(0,12,17),6:(23,12,17)}[code]
def bake(indices=range(7)):
 b.budget()
 data=load()
 for idx in indices:
  result=np.empty_like(data)
  for y in range(0,len(data),240):
   result[y:y+240]=transform(data[y:y+240],*look(idx))
  out=b.P/'cache'/f'plate-{idx}.png'
  cv.imwrite(str(out),cv.cvtColor(result,cv.COLOR_RGB2BGR),[cv.IMWRITE_PNG_COMPRESSION,1])
  print(out.name,out.stat().st_size,look(idx),flush=True)
  b.budget()
@lru_cache(5)
def image(code):
 import dotgain
 p=b.P/'cache'/f'plate-{code}.png'
 return dotgain.read(p)
def place(c,grade=0,next_grade=None,step=0,rect=PHOTO_BOX,sharp=False):
 from stock import draw
 import dotgain
 if sharp:
  assert grade==2 and next_grade is None and rect==PHOTO_BOX
  if dotgain.detail(c):return
 if next_grade is not None and step>=1:grade,next_grade=next_grade,None
 src=image(grade)
 draw(c,src,rect,sampling=dotgain.sampling(c,src,rect))
 if next_grade is not None and step>0:
  s=image(next_grade)
  draw(c,s,rect,sampling=dotgain.sampling(c,s,rect),opacity=step)

REGISTER=True
@lru_cache(2)
def press_sheet(width,height,transform,grade,sharp):
 # At a locked camera position, combine the two actual source magnifications
 # once, before clipping. This makes coverage at a moving antialiased edge
 # independent of how many physical sources contributed to a pixel.
 import skia as sk
 surface=sk.Surface(width,height)
 cv=surface.getCanvas()
 cv.clear(0);cv.setMatrix(sk.Matrix.MakeAll(*transform))
 place(cv,grade,sharp=sharp)
 return surface.makeImageSnapshot()
def register(c,grade,sharp=False):
 # Cache only the fixed photographic plate. All shape, type, motion and
 # control geometry remains independent at every shutter position.
 if not REGISTER:return place(c,grade,sharp=sharp)
 from stock import save
 sz=c.getBaseLayerSize()
 surface=press_sheet(sz.width(),sz.height(),tuple(c.getTotalMatrix().get9()),grade,sharp)
 with save(c):
  c.resetMatrix()
  c.drawImage(surface,0.,0.)

def print_study():
 from stock import sk,draw,inside,say,LIME,INK,WHITE,rect,at,export,path,line
 from banks import active
 s=sk.Surface(1480,924); c=s.getCanvas();c.clear(INK)
 for i,(after,v)in enumerate([(0,0),(1,0),(2,1),(3,1)]):
  x=10+i%2*731;y=12+i//2*450
  with at(c,x,y,720/1920):
   rect(c,0,0,1920,1080,0xfff8f6e8)
   with inside(c,active(v).clipping(outer=1920)):
    place(c,after)
   say(c,'Meander',160,78,180,INK,'fold',0)
   say(c,'‘More river, please.’',57,78,836,INK,'display',0)
   line(c,960,0,960,1080,0x33161816,3,False)
  say(c,f'{i+1}     h {look(after)[0]}     s {look(after)[1]}     l {look(after)[2]}',19,x,y+424,WHITE,'ui',0)
 export(s,'proof/river-look.jpg')
if __name__=="__main__":
 import os,sys
 if not os.getenv('CINETIC_JOB_CAPPED'):raise RuntimeError('Submit a material bake via the project queue.')
 if len(sys.argv)>1:bake([int(i)for i in sys.argv[1:]])
 else:
  bake()
  print_study()
