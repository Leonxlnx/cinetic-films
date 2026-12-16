"""Exposure study through one scan line of the Meander title at frame 1286.

This is a numerical test of the camera position, with linear pixel coverage
along the centre line of the a. It uses no movie frames or image sequence.
"""
from bench import *
from request import zoom,title
import numpy as np
from bisect import bisect_right
from cut import weights

F=1286
def edges():
 # At this magnification the line spans the end of e and the start of n.
 # Bisect each crossing against the true letter outline.
 a,b,x,y,z=zoom(F)
 shape=title().path
 last=False
 result=[]
 for i in np.arange(195,574,.1875):
  point=shape.contains(i,b)
  if point!=last:
   left,right=i-.1875,i
   for _ in range(13):
    mid=(left+right)*.5
    if shape.contains(mid,b)==last:left=mid
    else:right=mid
   result.append(.5*(left+right))
  last=point
 assert not last and len(result)%2==0
 return result
def field(locations,settings):
 total=np.zeros(1920,np.float64)
 u=np.arange(0,1920,dtype=np.float64)
 def line(t):
  a,b,x,y,z=zoom(t)
  v=x+(locations-a)*z
  p=np.zeros_like(total)
  for m in range(0,len(v),2):
   p+=np.clip(np.minimum(v[m+1],u+1)-np.maximum(v[m],u),0,1)
  return p
 total[:]=line(F)
 n,d=settings
 for dt,k in weights(n,d):
  total*=1-k
  total+=(line(F+dt)+line(F-dt))*(k*.5)
 return total
def study():
 norm=184
 x=np.array(edges())
 a,b,c,d,z=zoom(F)
 top=(x-a)*z+c
 seen=top[(top>=0)&(top<1920)]
 motion=(zoom(F+.005)[4]-zoom(F-.005)[4])*100
 speed=(seen-c)*motion/z
 results=[]
 for duration,counts in ((.151,(9,17)),(.34,(25,37)),(.56,(37,49,65,81)),
                         (.705,(43,65,93)),(.88,(65,109))):
  ref=field(x,(233,duration))
  for count in counts:
   p=field(x,(count,duration))
   error=np.abs(p-ref)*norm
   # Compare ink at the main vertical stroke and the trailing side of the n.
   results.append(dict(exposure=duration,samples=count,max_code_error=round(float(error.max()),3),
      mean_code_error=round(float(error.mean()),4),
      sharp_central_ink=int(np.count_nonzero(p[760:1160]>.95)),
      sharp_flanking_ink=int(np.count_nonzero(p[1140:1590]>.95)),
      outer_edge_pixels=int(np.count_nonzero((p[:242]>.05)&(p[:242]<.95))),
      largest_edge_step=round(float(np.max(np.abs(speed))*duration/count),3),
      average_change=round(float(np.mean(np.abs(np.diff(p)))*norm),4)))
 print('Visible ink edges',np.round(seen,1),flush=True)
 print('Local speeds',np.round(speed,1),flush=True)
 for q in results:print(tuple(q.values()))
 write('tests/inktravel.json',dict(frame=F,visible=seen.tolist(),instantaneous=speed.tolist(),tests=results))
if __name__=='__main__':study()
