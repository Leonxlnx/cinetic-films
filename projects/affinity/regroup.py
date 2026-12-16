"""Rehearsal of the exact selected-point contacts and the alternate cut."""
import bench as b
import os,json,numpy as np
import tangent,contact_clock,edits,scorecard

def common():
 import film
 from cut import weights,schedule
 a,c=[film.DELIVERIES['test-'+s]for s in ('a','b')]
 assert a.cuts==c.cuts==film.PROOF
 chapters=a.chapters()
 a_pairs=[]
 for left,right in zip(chapters,c.chapters()):
  matched=left.identity()==right.identity()
  shared=left.path==right.path
  assert matched==shared
  a_pairs.append(shared)
 assert a_pairs==[True,False,True]
 first=np.inf
 last=-np.inf
 for n,f in enumerate(range(a.first,a.last)):
  if n%120==0:b.budget()
  dots=[dot for dot,_ in weights(*schedule(f,a.width/1920))]
  for t in (f,*[f+i for i in dots],*[f-i for i in dots]):
   for j in range(6,15):
    x,y=edits.transport(j,t)
    if 1785<=f<1854:
     # The second word in a previously stable line changes x but not y.
     # Compare only coordinates that actually differ in the typesetting.
     p,q=edits.readings()[j]
     hx=vy=1 if t>=1825.5 else 0
     changed=(p.left!=q.left and x!=hx)or(p.baseline!=q.baseline and y!=vy)
     if changed:first=min(first,f);last=max(last,f)
    else:
     hx=vy=1 if t>=1825.5 else 0
     p,q=edits.readings()[j]
     assert p.left==q.left or x==hx,(f,j,p.text,'x')
     assert p.baseline==q.baseline or y==vy,(f,j,p.text,'y')
 print('Different positions',first,last,'inside',a.cuts[1:3],flush=True)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 import optics,assay
 common()
 scorecard.chart()
 b.budget()
 contact_clock.score()
 tangent.survey()
 tangent.proof()
 optics.each()
 optics.trace()
 assert not assay.examine()
