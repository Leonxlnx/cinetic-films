"""Literal-size ink proofs for the first two turns of the page.

Use isolated artboards plus analytic contours. No sequence output.
"""
from assembly import *
from studies import board
from layout_checks import window
import recipient,geometer,focus,inkcheck,json

def winding(path,pt):
 a=path-pt
 b=np.roll(a,-1,axis=0)
 right=inkcheck.cross(a,b)
 return int(np.sum((a[:,1]<=0)&(b[:,1]>0)&(right>0))-
            np.sum((a[:,1]>0)&(b[:,1]<=0)&(right<0)))

def cross_ink(a,b,i,j,q):
 path=a+q*(b-a)
 x,u=path[i:i+2]
 y,v=path[j:j+2]
 m=x+(u-x)*(inkcheck.cross(y-x,v-y)/inkcheck.cross(u-x,v-y))
 # Sample just inside the two rays of the crossing, at a constant
 # fraction of the distance to the first vertex. A real hole would
 # give winding zero. Two stacked contours give winding +/-2.
 def norm(v):return v/np.linalg.norm(v)
 h=min(np.linalg.norm(d-m) for d in (x,y,u,v))*.21
 p=m+h*(norm(u-m)+norm(y-m))
 return winding(path,p)

def crossing_check():
 # Inter includes overlaps at the heel of the n and at the fork of
 # both the capital and the small y. Check their fill through every
 # interval in which the indices of the crossing edges remain fixed.
 report=json.loads((ROOT/'work/contour-proof.json').read_text('utf8'))
 trials={}
 for name,group in inkcheck.specimens():
  events=report[name]['details']
  if not events:continue
  a,b=group[0];events=sorted(events,key=lambda e:e['range'][0])
  tests=[]
  for event in events:
   i,j=event['edges']
   left,right=event['range']
   inks=[cross_ink(a,b,i,j,left+(right-left)*f) for f in (.1,.5,.9)]
   tests.append([event['range'],inks])
  trials[name]=tests
  print('Winding',name,sorted(set(k for _,a in tests for k in a)))
 def boundary(m,idx):
  z=sk.Surface(640,640);c=z.getCanvas()
  c.clear(WHITE)
  m.fit(c,(20,20,620,620),0xff000000)
  real=pixels(z)[:,:,0].astype(np.int16)
  c.clear(WHITE)
  if idx<2:front.capital(c,(20,20,620,620),idx,0xff000000)
  else:
   pts=tongue.contours()[idx-2]
   p=sk.Path().addPoly(list(map(tuple,20+pts*600)),True)
   draw(c,p,0xff000000)
  diff=abs(pixels(z)[:,:,0].astype(np.int16)-real)
  return [round(float(diff.sum())/max(1.,float((255-real).sum())),5),int(diff.max())]
 glyphs=[front.promise().part('y'),front.pick().part('Y'),
         tongue.english().part('o'),tongue.german().part('n')]
 trials['endpoint_ink']={key:boundary(m,i) for i,(key,m) in enumerate(zip('yYon',glyphs))}
 print('Ink difference at full size',trials['endpoint_ink'],flush=True)
 assert sk.Path().getFillType()==sk.PathFillType.kWinding
 (ROOT/'work/ink-winding.json').write_text(json.dumps(trials,indent=2),encoding='utf8')
def options():
 # Compare the first turn and the optical room around the left end of
 # the rule. Decouple relief of the comma-size n from the timing of the
 # neighbouring broad words in the following title.
 board('fold-study',[(f,k) for k in [1,4,5,6] for f in [628,631,633,636,640]],
       recipient.trial,5,333)
 window('rule-study',[(f,k) for k in [1,4,6] for f in [629,632,634,637]],
       recipient.trial,(509,371,1173,612),4,.55)
 window('address-study',[949,951,953,956,959,962,965,968],frame,(878,253,1574,660),4,.51)
 board('new-press',[617,633,641,657,688,726,951,965,973,994,1054,1082,1116,1157,1192],
       frame,5,346)
 window('move-once',[219,225,230,416,147,539,971,1287,1750],frame,
     (130,205,1720,840),3,.319)
def shoulders():
 # Hold the trajectory fixed and look only at light near the silhouette.
 # One optical test uses the unattenuated edge. The other rolls the last
 # fraction of a stroke down gently before it goes over the upper tangent.
 original=gift.HORIZON
 def pose(c,trial):
  f,k=trial
  gift.HORIZON=k
  try:gift.frame(c,f)
  finally:gift.HORIZON=original
 window('tangent',[(f,k) for k in (0,original) for f in (1756,1758,1764,1774)],pose,
     (809,223,1648,653),4,.45)
 window('arc-height',[1750,1757,1760,1768,1777,1784],frame,(610,181,1601,690),3,.505)
 # Judge the handover at the point where both ink faces turn through the
 # same vertical angle. Record contrast at actual phone scale for a single
 # instant of each direction.
 board('rule-clearance',[(f,k) for k in (1,4,5,6) for f in (630.5,632.3,634.5,637.5)],
      recipient.trial,4,395)
def crossings(start,stop,step,outfile):
 guard.budget(ROOT,10)
 geometer.inspect(start,stop,step,outfile)
if __name__=='__main__':
 guard.budget(ROOT,10)
 options()
 shoulders()
 focus.placements()
 inkcheck.inspect()
 crossing_check()
 for start,stop,step in [(618,646,.125),(946,972,.125),(1070,1120,.25)]:
  crossings(start,stop,step,'detail'+str(start))

