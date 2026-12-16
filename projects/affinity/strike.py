"""Check the real intersect and difference clips at the moving contact in wind.py.

Use the actual native ink paths and transforms on an unprinted surface. At
most the fractional coverage pixels of the boundary should carry both inks.
Measure each shutter pose before accumulation, then inspect the sharp exposure
and the whole shutter at native size. These are isolated study crops only.
"""
import bench as b
from stock import *
from cut import Sensor,weights,schedule
from readiness import paper
import wind,impression
from PIL import Image
import os

FRAMES=(1082,1085,1087,1089,1091)
TOP=423
HEIGHT=414
WIDTH=544
PATCH=223
class Register:
 def __init__(self):
  self.rgba=np.zeros((HEIGHT,W,4),np.uint8)
  info=sk.ImageInfo.Make(W,HEIGHT,sk.kRGBA_8888_ColorType,sk.kPremul_AlphaType)
  self.surface=sk.Surface.MakeRasterDirect(info,self.rgba,self.rgba.strides[0])
  self.c=self.surface.getCanvas()
  self.c.translate(0,-TOP)
  self.cv=b.cv()
 def mask(self,p,t,what=None):
  c=self.c
  c.clear(0)
  if what is None:
   with inside(c,p):rect(c,0,0,W,H,WHITE)
  else:what(c,p,t)
  return self.rgba[:,:,3].copy()
 def measure(self,t):
  p=wind.contour(t)
  back=self.mask(p,t)
  dry=self.mask(p,t,wind.dry_ink)
  wet=self.mask(p,t,wind.immersion)
  mixed=self.cv.min(dry,wet)
  escaped_dark=int(np.count_nonzero((back==255)&(dry>0)))
  escaped_light=int(np.count_nonzero((back==0)&(wet>0)))
  double=int(np.count_nonzero((mixed>0)&((back==0)|(back==255))))
  coverage=int(np.count_nonzero(mixed>0))
  ix=np.nonzero(mixed>2)[1]
  # Fractional coverage is permitted at the bank. Choose an exposed letter
  # there and inspect a crop through the actual crossover.
  if ix.size:
   mid=int(np.median(ix))
  else:
   v=np.nonzero(wet>30)
   mid=int(np.median(v[1]))if len(v[1]) else 950
  x=int(np.clip(mid-WIDTH//2,0,W-WIDTH))
  y=int(np.argmax(back[:,mid]>0))
  y=int(np.clip(y-PATCH//2,0,HEIGHT-PATCH))
  return dict(t=round(t,5),wrong_dark=escaped_dark,wrong_white=escaped_light,
              mixed_off_edge=double,mixed=coverage,x=x,y=TOP+y),dry,wet,back

def check():
 reg=Register()
 studies=[]
 sheet,put=paper(WIDTH,PATCH,3,len(FRAMES))
 for n,f in enumerate(FRAMES):
  b.budget()
  a,dry,wet,shape=reg.measure(f)
  x,y=a['x'],a['y']
  cam=Sensor(1920,(x,y,WIDTH,PATCH))
  for j,style in enumerate(('sharp','film')):
   put(cam.rgb(f,style=style),n,j,f,style)
  # False color for the inspection plate only. The thin green line is the
  # actual contour, between paper-side copper and water-side blue.
  slope=reg.cv.morphologyEx(shape,reg.cv.MORPH_GRADIENT,np.ones((3,1),np.uint8))
  raw=reg.cv.merge([dry,reg.cv.add(slope,reg.cv.addWeighted(dry,.54,wet,.72,0)),wet])
  detail=raw[y-TOP:y+PATCH-TOP,x:x+WIDTH]
  put(Image.fromarray(detail),n,2,f,'two inks at the edge')
  studies.append(a)
  for delta,_ in weights(*schedule(f)):
   for t in (f-delta,f+delta):studies.append(reg.measure(t)[0])
  print(a,flush=True)
 b.write('tests/contact.json',studies)
 sheet.save(b.path('proof/reversal.png'))
 notes=[q for q in studies if q['wrong_dark']or q['wrong_white']or q['mixed_off_edge']]
 print('Poses to recheck',len(notes),'of',len(studies),notes[:2])
 return not notes

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 check()
