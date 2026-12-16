"""Static lighting on moving surfaces. Compare direct-device shader evaluation with cached native light."""
from ink import *
import merge as m,intercom as i,hinge as h,commit as c
import cv2
cv2.setNumThreads(1)
def hinge_stats():
 # Max world extents seen through the moving fold. Frame and pixel origin are independent of sampling.
 xlim=[-960.,960.];els=[];expanse=[]
 for side in (-1,1):
  for f in np.arange(2087.,2132.,.25):
   u,seam,sa=h.fold_state(float(f),side)
   ca=cos(.46*pi*u)
   for yl in (0.,1080.):
    if (yl-seam)*side<0:continue
    ys=(yl-seam)/(ca-abs(yl-seam)*sa/2330.)
    for x0 in xlim:
     xs=x0*(1.+side*sa*ys/2330.)
     els.append((X+xs,h.HINGE_Y+ys,f))
   for ys in (-46.,0.):
    for x0 in xlim:els.append((X+x0*(1.+side*sa*ys/2330.),h.HINGE_Y+ys,f))
 for j in (0,1):
  print('range',j,min(els,key=lambda p:p[j]),max(els,key=lambda p:p[j]))

def turn_stats():
 v=np.arange(-1950.,1951.,8.)[None,:]
 limits=(-1750.,-150.,120.,1750.)
 pivots=(-279.,0.,282.)
 lo=np.array([9999.,9999.]);hi=-lo
 for j,pivot in enumerate(pivots):
  u=np.arange(limits[j],limits[j+1]+.05,8.)[:,None]
  wx=X+(u+v)/sqrt(2.)
  wy=Y+(v-u)/sqrt(2.)
  for f in np.arange(0.,34.5,.5):
   phase=ease(f,0.,34.)
   a=pi*(phase if phase<.5 else phase-1.)
   ca=cos(a);sa=sin(a)
   op=1.+sa*(u-pivot)/4050.
   sx=pivot+(u-pivot)*ca/op
   sy=v/op
   x=X+(sx+sy)/sqrt(2.)
   y=Y+(sy-sx)/sqrt(2.)
   clip=(x>-.5)&(x<W+.5)&(y>-.5)&(y<H+.5)
   lo=np.minimum(lo,[wx[clip].min(),wy[clip].min()])
   hi=np.maximum(hi,[wx[clip].max(),wy[clip].max()])
 print('bounds of visible source',lo,hi)
def check(fs):
 import illumination as rig, exposure as e, psutil
 for f in fs:
  guard.budget(proj,10)
  times=[];result=[]
  for option in (False,True,True):
   rig.ACTIVE=option
   t=time.perf_counter()
   img=e.still(f)
   times.append(round((time.perf_counter()-t)*1000.))
   result.append(img)
  first,second,third=result
  assert np.array_equal(second,third)
  delta=cv2.absdiff(first,second)
  y,x=np.unravel_index(np.max(delta,axis=2).argmax(),(1080,1920))
  mean=round(float(delta.mean()),3)
  worst=int(delta.max())
  print(f,times,'mean/worst',mean,worst,'at',x,y,'pixels >12',int(np.any(delta>12,axis=2).sum()),'MiB',round(psutil.Process().memory_info().rss/(2**20)),flush=True)
  if worst>17:
   l=max(0,min(W-361,x-180));t=max(0,min(H-195,y-98))
   board=np.concatenate([q[t:t+195,l:l+361,:3] for q in (first,second,delta)],axis=1)
   cv2.imwrite(str(proof/f'light-{f}.png'),board)
 rig.ACTIVE=True
if __name__=='__main__':
 guard.budget(proj,10)
 hinge_stats()
 if 'turn' in sys.argv:turn_stats()
 if 'inspect' in sys.argv:check([int(x) for x in sys.argv[2:]])
