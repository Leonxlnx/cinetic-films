"""Choice of lead time for the edge of the iron assembly, independent stills."""
from studio import *
from render import Page,store
import ironwork as iron
import numpy as np
def compare():
 guard.budget(R,10)
 src=iron.trusses
 xx=src()[6]
 layout=np.zeros((4*215,3*530,3),np.uint8)
 for v,amount in enumerate((0.,9.,15.)):
  p=Page(1920,0)
  lead=amount*np.clip((np.abs(xx)-.42)*2.1,0,1)**1.42
  print('maximum lead',float(lead.max()),'over half',int(np.count_nonzero(lead>amount*.5)))
  for k,f in enumerate((1661,1669,1677,1685)):
   guard.budget(R,10)
   def uneven(style=0):
    a,b,c,d,enter,leave,*aux=src(style)
    bias=lead*(1.-step(f,1662,1692,soft))
    return (a,b,c,d,enter-bias,leave-bias,*aux)
   iron.trusses=uneven
   shot=p(f)
   tx=530*v;ty=215*k
   a=shot[431:628,695:1225,:3]
   layout[ty:ty+197,tx:tx+530]=a
   cv.putText(layout,str(f)+'  '+str(int(amount)),(tx+8,ty+210),cv.FONT_HERSHEY_DUPLEX,.4,(190,190,190),1,cv.LINE_AA)
  iron.trusses=src
 print(store('loose-pins.jpg',layout,98))
if __name__=='__main__':compare()

