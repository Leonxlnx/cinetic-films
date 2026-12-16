"""The active point pulls three words through a moving mask.

Only the middle word carries blue. Its first curved stroke must reach
the moving bank on the pencil crest, independent of shutter width.
"""
from stock import *
from headlines import cloud,phrase
import os,sys

MODE='catch'
MOTION=((1674,1698,472.),(1666,1690,478.),(1661,1680,455.))
WORDS=('Drag','one','point.')
def margin(mode=None):
 return 45 if (mode or MODE)=='prior'else 65
def movement(j,t,mode=None):
 choice=mode or MODE
 if choice=='prior':
  a=lead(t,1679-9*j,1698-9*j,.59)
  return (271+92*j)*a,(j-2)*28*a,1-a**1.72,a
 start,stop,reach=MOTION[j]
 a=lead(t,start,stop,.58)
 dx=reach*a
 dy=(j-2)*28*a
 if choice=='direct':dy=(12.8,18.,-22.)[j]*a
 gain=1-fade(a,.43,.98)**1.42
 return dx,dy,gain,a

def cross(t,j,mode=None):
 # An actual outlined glyph crossing the exact mask, without blur.
 from edits import silhouette
 dx,dy,_,_=movement(j,t,mode)
 run=sk.Path(phrase('drag').select(WORDS[j]).path)
 run.offset(dx-margin(mode),dy+18.)
 wall=silhouette(t).clipping(True,-60,H+60,W+48)
 return not sk.Op(wall,run,sk.PathOp.kIntersect_PathOp).isEmpty()

def times(mode=None):
 from contact_clock import event
 return [event(1654,1697,lambda t:cross(t,j,mode))for j in range(3)]

def survey():
 from edits import silhouette
 report=[]
 for choice in ('prior','catch','direct'):
  minimum=999.
  third=phrase('drag')
  spans=[third.select(word).ink for word in WORDS]
  masks=[]
  for t in np.arange(1656,1698,.05):
   motion=[movement(j,t,choice)for j in range(3)]
   for j in (0,1):
    if min(motion[j][2],motion[j+1][2])>.015:
     distance=spans[j+1][0]+motion[j+1][0]-spans[j][2]-motion[j][0]
     minimum=min(minimum,distance)
   if t<=1661.01:
    k=silhouette(t)
    x,y,v,z=spans[2]
    masks.append(k.limit(y+18,z+18)-v+margin(choice)-motion[-1][0])
  r=dict(treatment=choice,contacts=times(choice),minimum_gap=round(float(minimum),4),
         minimum_while_reading=round(float(min(masks)),4))
  assert r['minimum_gap']>0
  print(r,flush=True)
  report.append(r)
 bench.write('tests/tangent.json',report)

def proof():
 global MODE
 from readiness import paper
 from cut import Sensor
 saved=MODE
 width=544
 h=146
 a=Sensor(width)
 sheet,put=paper(width,h,3,7)
 try:
  for col,key in enumerate(('prior','catch','direct')):
   MODE=key
   for j,f in enumerate((1661,1665,1673,1678,1680,1688,1691)):
    bench.budget()
    z=a.rgb(f).crop((0,80,width,80+h))
    put(z,j,col,f,key)
 finally:MODE=saved
 sheet.save(bench.path('proof/tangent.jpg'),quality=98,subsampling=0)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 import tangent as q
 q.survey()
 q.proof()
