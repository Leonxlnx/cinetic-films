"""Minimum visible white space, from geometric contours. Still-only design test."""
from geometer import *
from scipy.spatial import cKDTree
def samples(p):
 # Polygonal outlines of the airborne n and its two neighbouring words.
 # Maximum length between adjacent test points is 0.6 px. The resulting
 # estimate overstates the clearance by at most 0.6 px.
 out=[]
 pm=sk.PathMeasure(p,True,1.)
 while True:
  d=pm.getLength()
  if d>0:
   for j in np.arange(0,d,.6):
    xy=pm.getPosTan(float(j))
    if xy is not None:out.append((xy[0].x(),xy[0].y()))
  if not pm.nextContour():break
 return out
def distance(source,destination,cap=34,tol=.5):
 b0,b1=source.visible,destination.visible
 if b0==(0.,0.,0.,0.) or b1==(0.,0.,0.,0.):return cap
 if min(abs(b0[0]-b1[2]),abs(b0[2]-b1[0]))>cap and not overlap(b0,b1)[0]:return cap
 if min(abs(b0[1]-b1[3]),abs(b0[3]-b1[1]))>cap and not overlap(b0,b1)[1]:return cap
 if not sk.Op(source.form,destination.form,INTER).isEmpty():return 0.
 src=samples(source.form)
 dst=samples(destination.form)
 if not src or not dst:return cap
 dist=cKDTree(dst).query(src,distance_upper_bound=cap,workers=1)[0]
 return round(min(float(dist.min()),cap),2)
def contrast(t,which='borrow'):
 if which=='borrow':
  marks,hits=check(t)
  x=next((o for o in reversed(marks) if o.ident[0].startswith('flying_n')),None)
  targets=[o for o in marks if o.ident[0].startswith('roller')]
  if x and targets:return min(distance(x,o) for o in targets)
  return 34
def arcs():
 for turn in (0.,3.,5.,5.75,6.5,7.):
  gift.TURN=turn
  d=np.asarray([contrast(t) for t in np.arange(1745,1754.01,.5)])
  print(turn,'smallest',d.min(),1745+.5*d.argmin(),'before',[float(i) for i in d[:18]])
if __name__=='__main__':
 orig=gift.TURN;arcs();gift.TURN=orig
 import layout_checks
 layout_checks.samples()
