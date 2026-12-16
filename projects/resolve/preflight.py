"""Tiny numerical and representative still checks during design."""
from studio import *
import finish,render,ironwork,ignition,verify,cyanotype
import artreview
def status():
 guard.budget(R,10)
 print('Project hash',render.digest(render.PICFILES))
 print('Phrase position',ironwork.extents(1575),'dot',ironwork.contours()[1:])
 print('Logo dot 0',finish.last_dot(0),'1',finish.last_dot(1))
 for f in [1660,1682,1696,1704,1712,1720,1734]:
  a=ironwork.projection(f)[0]
  b=ironwork.projection(f+.01)[0]
  print(f,'speed p95, max',np.round(np.percentile(np.linalg.norm((b-a)*100,axis=2),[95,100]),1),
        'edge',(round(a[:,:,0].min()),round(a[:,:,0].max()),round(a[:,:,1].min()),round(a[:,:,1].max())))
 for variant in (0,1):
  page=render.Page(1920,variant)
  f=page(2658)
  y,x=np.nonzero(np.any(np.abs(f[...,:3].astype(np.int16)-f[0,0,:3])>2,axis=2))
  dmax=np.sqrt((x-959.5)**2+(y-539.5)**2).max()
  print('Mark',variant,'maximum distance',round(float(dmax),2))
def review():
 status()
 cyanotype.board()
 artreview.browser(True)
if __name__=='__main__':review()


