from headline import *
from dataclasses import replace
def sample():
 for i in (4,21):
  q=slogan()
  g=q.one(i)
  print(i,g.ch,g.x,g.y,g.w,g.h,g.cx,g.cy)
  print('contours')
  for v,p in g.path:
   if v==sk.Path.kMove_Verb:print('start',p)
  disk=P().addCircle(g.cx,g.cy,min(g.w,g.h)*.43)
  hollow=sk.Op(disk,g.path,sk.PathOp.kDifference_PathOp)
  print(hollow.computeTightBounds(),hollow.countPoints())
  # Check that all points on the cut live in ink.
  perimeter=[g.path.contains(g.cx+min(g.w,g.h)*.43*cos(i*tau/180),g.cy+min(g.w,g.h)*.43*sin(i*tau/180))for i in range(180)]
  print('perimeter',sum(perimeter))
 import inspect_film
 import build
 print('metadata',len(build.credit()))
 print(inspect_film.inspect_end(cv2.imread(str(D/'proof/sign-balance.png'))))
 for p in build.PROFILES.values():print(p.name,len(build.command(p)))
if __name__=='__main__':sample()
