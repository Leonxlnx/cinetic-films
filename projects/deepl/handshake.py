"""Check the two counter-moving groups in the second grammar proof."""
from geometer import *
from clearance import distance

def check_faces():
 minima=collections.defaultdict(list)
 minimum=999.
 for t in (list(np.arange(1267.,1314.,.5))+list(np.arange(1368.,1411.,.5))):
  v=Measure();frame(v,float(t))
  marks,hits=v.check()
  if hits:print(t,'overlap',hits)
  item=[m for m in marks if not m.ident[0].startswith('header')]
  for i,a in enumerate(item):
   for j,b in enumerate(item[:i]):
    al,at,ar,ab=a.visible;bl,bt,br,bb=b.visible
    dx=max(0.,al-br,bl-ar);dy=max(0.,at-bb,bt-ab)
    if max(dx,dy)>19:continue
    space=distance(a,b,24,.25)
    if space>=18:continue
    tag=(a.ident[0],b.ident[0])
    minima[tag].append((space,float(t),i,j,[int(k) for k in a.visible],[int(k) for k in b.visible]))
    minimum=min(minimum,space)
 print('Smallest gap',minimum)
 for item,rest in minima.items():print(item,min(rest),len(rest))

if __name__=='__main__':
 guard.budget(ROOT,10)
 check_faces()
 from layout_checks import window
 window('t-dot',[1278,1284,1289,1293,1297,1300,1303,1308],frame,(848,376,1454,748),4,.642)
 window('reverse-spacing',[1371,1375,1379,1382,1385,1390,1396,1400],frame,(722,411,1340,886),4,.64)

