"""Short local luma reversals on a small screen.

Detect candidates, including legitimate passages of high-contrast type over
moving paper. A sequence of cuts is a creative decision. A stray bright or
dark rectangle at a construction change deserves to be seen independently.
"""
import bench as b
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from collections import deque

class Reversals:
 def __init__(self,d,cv):
  self.d=d
  self.cv=cv
  self.q=deque(maxlen=3)
  self.cells=np.ones((4,4),np.uint8)
  self.risks=[]
  self.candidates=[]
 def observe(self,f,frame):
  self.q.append(frame)
  if len(self.q)!=3:return
  cv=self.cv
  a,m,z=self.q
  agree=cv.absdiff(a,z)
  now=cv.min(cv.absdiff(a,m),cv.absdiff(m,z))
  catch=cv.subtract(now,agree)
  catch[agree>9]=0
  cut=cv.erode(catch,self.cells,borderType=cv.BORDER_CONSTANT,borderValue=0)
  _,top,_,(x,y)=cv.minMaxLoc(cut)
  if top<17:return
  # The minimum of a 4 by 4 region at 240×135 exceeds 16. Hot one-pixel
  # lines and an ordinary antialiased edge need not trigger a panel.
  area=int(cv.countNonZero(cv.threshold(cut,16,255,cv.THRESH_BINARY)[1]))
  row=dict(frame=f-1,window_minimum=int(top),core=area,approx=[8*x,8*y])
  self.risks.append(row)
  rank=float(top)*np.log(2+area)
  test=(rank,row,tuple(self.q),catch)
  self.candidates.append(test)
  self.candidates.sort(key=lambda q:-q[0])
  self.candidates=self.candidates[:12]
 def report(self):
  d=self.d
  ordered=[]
  for mark in self.candidates:
   if not any(abs(mark[1]['frame']-r[1]['frame'])<5 for r in ordered):ordered.append(mark)
   if len(ordered)==6:break
  b.write(d.prefix+'-reversals.json',dict(pixel_size=8,minimum_patch=4,candidates=self.risks,
                      selected=[t[1]['frame']for t in ordered]))
  if not ordered:
   print(d.name,'No 4 × 4 local reversal at inspection scale.',flush=True)
   return 0
  sheet=Image.new('RGB',(1408,len(ordered)*210+31),(24,30,27))
  g=ImageDraw.Draw(sheet)
  face=ImageFont.truetype(str(b.path('assets/inter.ttf')),15)
  for col,label in enumerate(('Previous','Inspect','Following','Reversal')):
   g.text((103+col*325,5),label,font=face,fill='#eeeeee')
  for i,(_,detail,images,catch)in enumerate(ordered):
   top=31+i*210
   g.text((11,top+9),str(detail['frame']),font=face,fill='#eeeeee')
   g.text((11,top+31),str(detail['window_minimum']),font=face,fill='#9cf271')
   x0,y0=detail['approx']
   for col,a in enumerate((*images,np.minimum(catch.astype(np.int16)*4,255).astype(np.uint8))):
    t=Image.fromarray(a).resize((320,180),Image.Resampling.BICUBIC)
    left=103+col*325
    sheet.paste(t,(left,top))
    if col==3:
     cx=left+x0/6
     cy=top+y0/6
     g.rectangle((cx-6,cy-6,cx+6,cy+6),outline='#a7f175')
  sheet.save(b.path('proof')/d.name/'local.png')
  print(d.name,'Transient checks',len(self.risks),'inspect',[t[1]['frame']for t in ordered],flush=True)
  return len(self.risks)
