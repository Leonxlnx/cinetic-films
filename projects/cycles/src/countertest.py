"""Geometric clearance test for the returning three customers, without rendering a picture."""
from ink import *
from plates import brand_shape
from opening import NUM,CHORUS,customer_ink
import hinge as h

def transform(p,m):
 out=sk.Path()
 p.transform(sk.Matrix.MakeAll(*(float(z) for z in np.asarray(m).reshape(-1))),out)
 return out
def move(x,y):
 return np.array([[1.,0.,x],[0.,1.,y],[0.,0.,1.]])
def scale(k):
 return np.diag((k,k,1.))
def rotation(a):
 z=a*pi/180.
 return np.array([[cos(z),-sin(z),0.],[sin(z),cos(z),0.],[0.,0.,1.]])
def test_three():
 p=sk.Path()
 for q in CHORUS:p.addPath(q.path)
 assert p==NUM.path and sk.Op(p,NUM.path,sk.PathOp.kXOR_PathOp).isEmpty()
 assert tuple(customer_ink(0))==tuple(TRIO)
 result=[]
 for i,trigger in enumerate((25,36,47)):
  assert customer_ink(trigger+6)[i]==WHITE
  result.append([trigger-4,trigger,trigger+6])
 return dict(exact_path=True,verbs=p.countVerbs(),transfers=result)

def intact(f):
 z,y=h.distance(f)
 return transform(h.OPEN.path,move(X,y)@scale(z)@move(-X,-h.SEAM_Y))
@memo(2)
def split(side):
 return sk.Op(intact(2080.),h.fold_clip(side),sk.PathOp.kIntersect_PathOp)
def outlines(f):
 if f<2087.4:return [intact(f)]
 parts=[]
 for side in (-1,1):
  u,seam,sa=h.fold_state(f,side)
  if u>.955:continue
  projection=np.array([[1.,0.,0.],[0.,cos(.46*pi*u),0.],[0.,side*sa/2330.,1.]])
  parts.append(transform(split(side),move(X,seam)@projection@move(-X,-h.HINGE_Y)))
 return parts
def insignia(f,i):
 x,y,size,a,p=h.apartment(f,i)
 if a<.002:return None
 turn=sin(pi*p)*(-8.+7.*i)
 return transform(brand_shape(i),move(x,y)@scale(size/100.)@rotation(turn))
def padded(path,k):
 if k<.001:return path
 outline=sk.Path()
 p=sk.Paint(Style=sk.Paint.kStrokeAndFill_Style,StrokeWidth=2.*k,StrokeJoin=sk.Paint.kRound_Join)
 p.getFillPath(path,outline)
 return outline
def collision(layers,mark):
 if mark is None:return False
 for line in layers:
  if not sk.Op(line,mark,sk.PathOp.kIntersect_PathOp).isEmpty():return True
 return False
def clearance(layers,mark):
 if mark is None:return 999.
 if collision(layers,mark):return -1.
 low=0.;high=32.
 for _ in range(7):
  mid=.5*(low+high)
  if collision(layers,padded(mark,mid)):high=mid
  else:low=mid
 return round(low,3)
def run():
 guard.budget(proj,10)
 readings=[]
 # The geometric shells are checked as paths at every presentation time plus the subframe
 # exposure extremes for the moving top and bottom surfaces.
 from exposure import shutter
 for frame in range(2051,2128):
  span=shutter(frame)
  offsets=[0.] if span<.004 else [-.5*span,0.,.5*span]
  for offset in offsets:
   f=frame+offset
   edges=outlines(f)
   ds=[clearance(edges,insignia(f,i)) for i in range(3)]
   readings.append([round(f,4),*ds])
 minima=[[min(readings,key=lambda r:r[j])[0],min(r[j] for r in readings)] for j in range(1,4)]
 stats=dict(heading=test_three(),tested_positions=len(readings),smallest_clearance=minima,poster=next(a for a in readings if a[0]==2079.))
 print(stats,flush=True)
 doc={**stats,'distances':readings}
 (proof/'counter-clearance.json').write_text(json.dumps(doc,indent=2),encoding='utf-8')
 if min(v for t,v in minima)<0.:print('first collisions',[row for row in readings if min(row[1:])<0.][:4])
if __name__=='__main__':run()
