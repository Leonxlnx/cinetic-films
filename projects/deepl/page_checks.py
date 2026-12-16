"""Verify the clearances of text that turns over on either side of Sie."""
import register_page as lib
from registers import *
from geometer import Measure
from build import log,WORK,guard,digest
import folio,json

def location(t):
 a=translated();b=lib.greeting()
 imm,land,positions=lib.pivot(t,a,b)
 letters=lib.parts(a,b)
 c=Measure()
 inside=[];margin=[]
 for j,s in enumerate((-1,1)):
  r=lib.Side(t,0,s,positions[j],imm[j],land[j])
  pair=(letters[0][j*2],letters[1][j*2])
  r.print(c,pair)
  i=int(t>=r.spin)
  if r.tilt(i)<.008 or r.q<=.00001 or r.q>=.99999:continue
  x,y,_,_=outlines(pair[i],3.)
  h,v=r.project(x,y,i)
  distance=s*(h-r.root)
  boundary=r.fold(v,r.grow if i else r.recede)
  delta=s*(boundary-h)*(1 if i else -1)
  inside.append(min(float(delta.min()),float(distance.min())))
  margin.extend([float(h.min()),float((W-h).min())])
 lib.printed(c,t,positions,a,b)
 marks,hits=c.check()
 if len(marks)==3:
  left,right,center=[k.visible for k in marks]
  gaps=[round(center[0]-left[2],3),round(right[0]-center[2],3)]
 else:gaps=[]
 return dict(at=t,count=len(marks),gaps=gaps,collisions=hits,
   clearance=round(min(inside),2) if inside else None,outer=round(min(margin),2) if margin else None)
def ink(t):
 c=Measure()
 end=lib.live(c,t,NAVY,BLUE)
 if end is not None:lib.original.formal_lift(c,t,end)
 marks,hits=c.check()
 return dict(at=t,count=len(marks),collisions=hits)
def preflight():
 guard.budget(ROOT,10)
 page=[location(i/8) for i in range(863*8,892*8)]
 tail=[ink(i/8) for i in range(945*8,987*8)]
 edge=min((o['clearance'],o['at']) for o in page if o['clearance'] is not None)
 safe=min((o['outer'],o['at']) for o in page if o['outer'] is not None)
 collisions=[o for o in page+tail if o['collisions']]
 target=next(o for o in page if o['at']==884)
 result=dict(page=page,returning=tail,min_clearance=edge,min_outer_margin=safe,target=target,collisions=collisions)
 log(WORK/'page-geometry.json',result)
 assert edge[0]>=15 and safe[0]>=40 and not collisions
 assert all(40<v<42 for v in target['gaps'])
 print('Register',len(page)+len(tail),'tests, clearances',edge,safe,'spaces',target['gaps'],flush=True)
 return result
def sources():
 earlier=ROOT/'earlier'
 index=json.loads((WORK/'earlier.json').read_text('utf-8'))
 a=json.loads((earlier/'work/final-build.json').read_text('utf-8'))
 assert a['score']==folio.composition_key()
 assert a['sound_sha256']==digest(WORK/'mix1/program.m4a')
 assert digest(earlier/'final.mp4')==index['master']==a['sha256']
 names=folio.ASSETS+folio.SOUND+['public.txt','credits.md']+folio.files(folio.LETTERS+folio.SCORE+['expose'])
 changes=sorted(k for k in names if index['sha256'].get(k)!=digest(ROOT/k))
 assert changes==['assembly.py','register_page.py'],changes
 return dict(changed_picture_or_score_sources=changes,composition=a['score'],audio=a['sound_sha256'],
             approved=a['sha256'],checked_unchanged_sources=len(names)-2)
if __name__=='__main__':print(sources());preflight()

