"""Absolute-time motion helpers. Time is always a native 60 Hz frame ordinate."""
from paint import *
from puppetry import hermite_curve,hermite

def key(t,*points):
 """Absolute-frame Hermite curve. A third number is actual speed per frame."""
 return hermite_curve(t,tuple((p[0],p[1],p[2]if len(p)>2 else 0)for p in points))
def arc(t,a,b,height=1):
 return 4*height*u(t,a,b)*(1-u(t,a,b))
def segment(t,*times):
 return next((i-1 for i,a in enumerate(times)if t<a),len(times)-1)
def eye(t,*frames,d=8.):
 """Short close, shorter contact and slower return. The given frame is fully shut."""
 a=min((abs(t-x) for x in frames),default=10000)
 if a>d:return 0.
 x=min(frames,key=lambda x:abs(t-x))
 return on(t,x-d*.47,x-.55,x+.4,x+d*.53)
def flick(t,mid,w=8):
 return bell(t,mid,w)-.30*bell(t,mid+w*1.35,w*1.08)
def snapin(t,a,b,extra=.04,point=.65):
 m=lerp(a,b,point)
 return key(t,(a,0),(lerp(a,m,.49),.641,1.87/(m-a)),(m,1+extra),(b,1))
def snapout(t,a,b,extra=.04):
 return 1-snapin(b-t+a,a,b,extra)
def quick(t,a,b):
 # Gentle intake, early peak, softly weighted landing.
 q=u(t,a,b)
 return hermite_curve(q,((0,0,0),(.284,.367,2.44),(.618,.88,.57),(1,1,0)))
def leave(t,a,b):
 return 1-quick(a+b-t,a,b)
def hz(t,n,phase=0):
 return sin((t*n/60+phase)*tau)
def look_at(eye,target,pitch=0):
 from puppetry import rot
 dx,dy=rot((target[0]-eye[0],target[1]-eye[1]),radians(-pitch))
 d=max(1,hypot(dx,dy))
 return dx/d,dy/d
def supports(a,b,n,offset=0):
 return [(a+(b-a)*i/max(1,n-1),offset+i)for i in range(n)]
def latched(t,*times):
 """First valid instant of the current event. Used for discrete state changes."""
 return max((f for f in times if f<=t),default=0)
