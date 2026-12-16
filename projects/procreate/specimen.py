"""Windward | ink bounds across display thresholds, flight exposure and type proof."""
from flight import *
import audit_rig
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
def crop(x,y,s,k=1.):
 w=round(520*k);h=round(160*k)
 surface=sk.Surface(w,h)
 c=surface.getCanvas();c.clear(tint(SALT));c.scale(k,k)
 brand(c,260+x,80+y,s)
 ink=surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
 contrast=np.max(np.abs(ink[:,:,:3].astype('int16')-ink[0,0,:3]),axis=2)
 return ink,contrast
def bounds_in(ink,thresholds=(8,24,49,75,93)):
 cy,cx=ink.shape
 rows=np.max(ink,axis=1)
 cols=np.max(ink,axis=0)
 result=[]
 for t in thresholds:
  iy=np.flatnonzero(rows>t)
  ix=np.flatnonzero(cols>t)
  result.append([(ix.min()+ix.max()+1-cx)/2,(iy.min()+iy.max()+1-cy)/2])
 return np.array(result)
def study():
 trials=[]
 for size in (76.25,76.5,76.75,77.,77.25,77.5,77.75,78.):
  for x in (-.875,-.75,-.625,-.5,-.375,-.25,-.125,0,.125):
   for y in (-.625,-.5,-.375,-.25,-.125,0,.125):
    rgb,ink=crop(x,y,size)
    offsets=bounds_in(ink)
    thumb,ink2=crop(x,y,size,.5)
    score=np.sum(np.abs(offsets))*3+np.sum(np.abs(bounds_in(ink2)))*.32
    score+=.31*abs(size-77)+.12*abs(x)+.12*abs(y)
    if x==0 and y==0 and size==77:print('Reference',offsets,bounds_in(ink2))
    trials.append((score,size,x,y,offsets,bounds_in(ink2)))
 trials.sort(key=lambda q:q[0])
 for s,size,x,y,offsets,thumb in trials[:6]:
  print('Choice',round(s,3),size,x,y,'ink',offsets.T.tolist(),'half',thumb.T.tolist())
 a=trials[0]
 grid=Image.new('RGB',(1040,480),color='#fff9ec')
 labels=ImageDraw.Draw(grid)
 font=ImageFont.truetype(str(D/'src/Figtree.ttf'),14)
 for j,(size,x,y) in enumerate([(77.,0,0),a[1:4],trials[1][1:4],trials[3][1:4],trials[4][1:4],trials[5][1:4]]):
  pic,_=crop(x,y,size);l=520*(j%2);t=160*(j//2)
  grid.paste(Image.fromarray(pic).convert('RGB'),(l,t))
  labels.text((l+20,t+9),f'{size} / {x}, {y}',font=font,fill='#155264')
 grid.save(D/'stills/word-measure.png')
def frameproof():
 from design import sheet
 sheet('drift',[2171,2191,2204,2218,2234,2270,2314,2368,2403,2420,2440,2460,2474,2486,2491,2496],448,4,[2191,2270,2368,2440,2486])
if __name__=='__main__':
 assert_budget()
 study()
 audit_rig.motion()
 frameproof()
