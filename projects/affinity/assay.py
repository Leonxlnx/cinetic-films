"""Width and speed tests for the four moments when new text opens in place.

Only the ink that has begun appearing contributes to its respective margin.
Registration is measured independently of opacity. A given source word or a
frame edge must never jump merely because a different word becomes visible.
The movement measurements are in master pixels per frame.
"""
import bench as b
from stock import *
from headlines import phrase
import binding, selective, request, wind, edits, coda
from collections import defaultdict
import os,sys

def inset(group,t):
 if group=='pixel':
  v,y,z=selective.caption(t)
  for j,w in enumerate(v):
   lo,top,hi,bottom=w.ink.ink
   r=1-w.phase
   x0=CX+z*(lo-CX+w.dx+31*r)
   x1=CX+z*(hi-CX+w.dx+31*r)
   if j==0:yield 1,'left edge of In',x0
   if w.phase>.12:
    yield 0,'studio margin',min(x0,W-x1)
 elif group=='plate':
  v,y,z=binding.caption(t)
  for j,w in enumerate(v):
   lo,top,hi,bottom=w.ink.ink
   r=1-w.phase
   x0=CX+z*(lo-CX+w.dx+17*r)
   x1=CX+z*(hi-CX+w.dx+17*r)
   previous=binding.ink_offset(t)
   k=r*binding.leg(j)
   y0=((top-CY)+k)*z+y
   y1=((bottom-CY)+k)*z+y
   if j==0:yield 1,'left edge of The',x0
   if w.phase>.12:
    yield 0,'plate opening margin',min(x0,W-x1)
    if t<821:yield 0,'plate lettering to paper',min(y0-CY+previous,CY+previous-y1)
 elif group=='frame':
  v=wind.frame_words(t)
  x,y,w,h,z=wind.box_bounds(t)
  yield 1,'right editing handle',x+w
  yield 1,'left editing handle',x-w
  for j,k in enumerate(v):
   lo,top,hi,bottom=k.ink.ink
   x0=CX+z*(lo-CX+k.dx)
   x1=CX+z*(hi-CX+k.dx)
   if j==0:yield 1,'frame anchor word',x0
   if k.phase>.07:
    yield 0,'first word to left handle',x0-x+w
    yield 0,'last word to right handle',x+w-x1
    yield 0,'lettering to horizontal rule',h-max(CY-top,bottom-CY)*z
 elif group=='insertion':
  z=request.adjective_size(t)
  a=phrase('note')
  l,r=request.insertion(t)
  left=a.select('the').ink[2]+l
  right=a.select('note.').ink[0]+r
  x,_,u,_=a.select('last-minute').ink
  x0=(x+u)*.5-(u-x)*.5*z
  x1=x0+(u-x)*z
  yield 1,'left edge of adjective',x0
  yield 0,'insertion between words',min(x0-left,right-x1)
 elif group=='measure':
  x,y,z=edits.crop_origin(t)
  yield 1,'start of changing headline',x-579*z
  yield 1,'end of changing headline',x+579*z
  k=edits.silhouette(t)
  edge=k.limit(y-87,y+85)
  yield 0,'measure to live bank',edge-x-579*z
 elif group=='plates':
  x,y,z=coda.duplicate(t)
  layers=coda.leaves
  a,v,q,_=layers.travel(t)
  paper,_,photo,dye=layers.positions(a,v,q,layers.MODE)
  front=layers.front(q,dye[0]-photo[0],layers.MODE)
  yield 1,'front of the last plate',x+(front.x(604)+dye[0])*z
  e=max(photo[0],dye[0])
  d=min(photo[1],dye[1])
  yield 1,'registered left page',x+paper[0]*z
  yield 1,'end of exposed ink',x+(W+e)*z
  yield 0,'uncovered page to outer edge',x+paper[0]*z
  yield 0,'ink to outer edge',W-(x+(W+e)*z)
  p=phrase('keep')
  yield 0,'lifted ink to title',y+d*z-(158+p.ink[3]-CY)
  yield 0,'folio to lower edge',H-(y+(H+paper[1])*z)
 else:raise KeyError(group)
INTERVALS={
 'pixel':(566,605),'plate':(750,831),'frame':(934,983),
 'insertion':(1305,1322),'measure':(1702,1857),'plates':(2390,2510)}

def examine():
 risks=[]
 result={}
 for group,(start,end) in INTERVALS.items():
  b.budget()
  cases=defaultdict(list)
  for t in np.arange(start,end+.02,.05):
   for j,name,x in inset(group,float(t)):
    cases[j,name].append((float(t),float(x)))
  for (j,name),a in cases.items():
   t,x=np.asarray(a).T
   rec={}
   if j==1:
    d=np.diff(x)/np.diff(t)
    speed=abs(d)
    acc=abs(np.diff(d)/np.diff(t[1:]))
    rec={'speed':round(float(speed.max()),3),'at':round(float(t[speed.argmax()]),2),
         'acceleration':round(float(acc.max()),3),'at_acc':round(float(t[acc.argmax()+1]),2)}
    if speed.max()>135 or acc.max()>55:risks.append(name)
   else:
    rec={'minimum':round(float(x.min()),3),'at':round(float(t[x.argmin()]),2)}
    if x.min()<0:risks.append(name)
   result[name]=rec
   print(name,*rec.values())
 b.write('tests/bearings.json',dict(measurements=result,inspect=risks))
 print('Inspect',risks)
 return risks

def board():
 import board as grid
 frames=[574,582,585,596,753,757,766,775,938,946,953,962,1306,1309,1314,1319]
 grid.contact('cut','elastic',frames,352,4)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 import optics,readiness
 examine()
 optics.each()
 readiness.geometry()
 if 'board' in sys.argv:board()
 if 'contact' in sys.argv:
  import impression
  impression.boards()
