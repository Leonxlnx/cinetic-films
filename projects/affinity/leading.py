"""Measure curved ink at stroke edges. No raster approximation for the bank.

Diagnostic only. We measure the border of each shaped cluster before and
after placement on a curve and look at the same two borders at each time.
Spacing should read freely on a phone even at maximum concavity.
"""
import bench as b
from stock import *
from wind import Guide, phrase, surface, MID
import sys,os,time
from collections import defaultdict
from scipy.spatial import cKDTree
import board

@lru_cache(16)
def source(name):
 g=phrase(name)
 result=[]
 for gl in g.clusters:
  if gl.path.isEmpty():continue
  probe=sk.PathMeasure(gl.path,False,3.)
  pts=[]
  while True:
   w=probe.getLength()
   for s in np.linspace(0,w,1+ceil(w/1.26)):
    hit=probe.getPosTan(float(s))
    if hit:
     a=hit[0]
     pts.append((a.x(),a.y()))
   if not probe.nextContour():break
  p=gl.left+.5*gl.advance
  result.append((gl,p,np.array(pts)-[p,CY]))
 return tuple(result)

def limits(names):
 for name in names:
  if name=='wrap':yield name,range(1001,1075)
  elif name=='bend':yield name,range(1110,1160)
  else:raise ValueError(name)
def edges(a,b):
 # Reject point-pairs in distant contours cheaply. The spatial tree searches
 # the actual outline, preserving the natural counter space of the typeface.
 d,k=cKDTree(a).query(b,workers=1)
 ix=d.argmin()
 return d[ix],a[k[ix]],b[ix]
def pose(pts,x,y,theta):
 th=theta*pi/180.
 a,b=cos(th),sin(th)
 m=[[a,b],[-b,a]]
 return pts@m+[x,y]
def clearances(name,interval,spacing):
 data=source(name)
 phrase_text=phrase(name).text
 prev=None
 edges_at=defaultdict(list)
 fixed={}
 bank=[]
 for i,(gl,p,v) in enumerate(data):
  if i:
   gl0,p0,u=prev
   space=gl0.start+len(gl0.text)!=gl.start
   gap=edges(u+[p0,CY],v+[p,CY])[0]
   fixed[i]=dict(start=gl.start,a=gl0.text,b=gl.text,word=space,gap=round(float(gap),2))
  prev=gl,p,v
 for t in interval:
  g=Guide(t)
  prev=None
  for i,(gl,p,v)in enumerate(data):
   x,y,d=g.locate(p+spacing(g,name,gl))
   pts=pose(v,x,y,d)
   low=surface(t)[0]+(g.k.mesh(H*(1-pts[:,0]/W))-MID)*g.amplitude
   bank.append((float((low-pts[:,1]).min()),int(t),gl.text))
   if i:
    width,pt0,pt1=edges(prev,pts)
    edges_at[i].append((float(width),t,*[int(round((p+q)*.5)) for p,q in zip(pt0,pt1)]))
   prev=pts
 for i,r in fixed.items():
  smallest,frame,x,y=min(edges_at[i])
  r.update(minimum=round(smallest,2),at=frame,x=x,y=y,
           delta=round(smallest-r['gap'],2),
           maximum=round(max(q[0]for q in edges_at[i]),2))
 return dict(bank=min(bank),pairs=list(fixed.values()))

def recommend(d):
 # Baseline intent is the flat shape. When turning a marked boundary into
 # a concave one, reserve room for its descender. Only add the needed space.
 out={}
 for name,row in d.items():
  acc={}
  for g in row['pairs']:
   target=(max(40,g['gap']+1.5) if g['word'] else max(5.5,min(9.5,g['gap']*.86)))
   extra=target-g['minimum']
   if extra>=.7:acc[g['start']]=round(extra*1.07,1)
  out[name]=acc
 return out
def where(g,name,gl,opt):
 extra=opt[name]
 u=fade(g.t,1000,1025)if name=='wrap'else 1
 return u*(sum(v for k,v in extra.items()if k<=gl.start)-sum(extra.values())*.5)
def sample(variant,dry):
 data={}
 for name,interval in limits(('wrap','bend')):
  d=clearances(name,interval,dry)
  data[name]=d
  print(variant,name,d['bank'],flush=True)
  for g in d['pairs']:
   if g['minimum']<4 or g['word']:
    print(' ',g['a']+'|'+g['b'],g['start'],g['gap'],g['minimum'],g['at'],g['maximum'],flush=True)
  b.budget()
 b.write('tests/bearings-'+variant+'.json',data)
 return data
def find():
 flat=sample('unchanged',lambda *q:0.)
 tweak=recommend(flat)
 print('Candidate',tweak,flush=True)
 sample('proposed',lambda g,n,k:where(g,n,k,tweak))
def compare():
 sample('finished',lambda g,n,k:g.clearance(n,k.start))

def opening():
 import optics
 optics.each()
 optics.trace()
 board.contact('cut','register',[0,8,11,13,16,19,21,26,32,34,37,44],400,3)
 board.contact('cut','from-paper',[328,335,342,350,362,376,380,388,1472],480,3)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 for task in sys.argv[1:]:
  if task=='find':find()
  elif task=='compare':compare()
  elif task=='opening':opening()
  else:raise ValueError(task)
