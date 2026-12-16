"""Dry strokes drawn starting at individual projected primary feathers."""
from press import *
# All coordinates lie just inside the painted feathers, in the same UV chart
# used to render the moving wing. Points further down each quill give a tangent.
VANES=((118.94,26.86,114.3,20.1),(112.11,29.89,108.7,24.3),(104.14,31.19,100.8,26.4),(94.74,26.16,90.68,22.0))
def sample(tri,s,t):
 # Piecewise-linear interpolation on the same triangle pair as the renderer.
 xs=tri[0,:,2];ys=tri[:,0,3]
 i=int(np.searchsorted(xs,s)-1);j=int(np.searchsorted(ys,t)-1)
 a,b=tri[j,i,:2],tri[j,i+1,:2];c,d=tri[j+1,i,:2],tri[j+1,i+1,:2]
 u,v=(s-xs[i])/(xs[i+1]-xs[i]),(t-ys[j])/(ys[j+1]-ys[j])
 if u+v<=1:return a+u*(b-a)+v*(c-a)
 return d+(1-u)*(c-d)+(1-v)*(b-d)
@lru_cache(maxsize=130)
def quills(f):
 from flight import in_flight
 mat=next(v for k,v in in_flight(f).scene() if k=='tern_wing')
 return np.array([[sample(mat,x,y),sample(mat,s,t)] for x,y,s,t in VANES])
def study():
 import tern
 wing=source('tern_wing')
 for x,y,_,__ in VANES:
  print('ink',x,y,wing.data[round((y-wing.y)*wing.den),round((x-wing.x)*wing.den),:])
 for f in [2403,2406,2408,2410,2412,2414,2416,2418,2420,2422,2424,2426,2428,2430,2433]:
  u=quills(f)
  vec=u[:,0]-u[:,1]
  heading=np.rad2deg(np.arctan2(vec[:,1],vec[:,0]))
  print(f,np.array(u[:,0],int).ravel(),np.round(heading,1))
if __name__=='__main__':study()

def wick_delay(f):
 # The loose fibers enter the picture under the last part of the downstroke.
 # Only after they have left a line can the rest of the dry brush take over.
 return 5.2*ease(f,2426,2414)
def filament(c,mid,norm,offs,radii,col,a):
 if a<.006:return
 offset=np.asarray(offs).reshape(-1,1)
 plus=mid+norm*(offset+radii[:,None]);minus=mid+norm*(offset-radii[:,None])
 fill(c,np.concatenate([plus,minus[::-1]]).tolist(),col,a)
def paint(c,f,variant=1):
 if not 2406<f<2437:return
 # Each fiber carries its assigned color at the instant it leaves the modeled
 # primary. The contact follows the feather's exact triangle, even on the turn.
 ink=0xfff9ec
 close=ease(f,2436,2422)
 if close<.01:return
 for j,lo,vx,vy,power in [(2,2409.3,17.4,6.1,16.),(1,2407.9,22.7,3.8,15.2),(0,2406.6,26.8,1.3,18.3)]:
  if f<=lo:continue
  rng=np.random.default_rng(411+j*761)
  age=min(f-lo,16.)
  kinematic=age*(.81+.19*ease(age,3,7))
  u=np.linspace(0,1,39)
  dt=u*kinematic
  ts=f-dt
  begin=int(math.floor(ts[-1]))
  stamps=np.stack([quills(i)[j] for i in range(begin,f+1)])
  index=np.arange(begin,f+1)
  loc=np.stack([np.interp(ts,index,stamps[:,0,d]) for d in (0,1)],axis=-1)
  dir=np.stack([np.interp(ts,index,stamps[:,0,d]-stamps[:,1,d]) for d in (0,1)],axis=-1)
  dir/=np.maximum(.001,np.linalg.norm(dir,axis=-1)[:,None])
  # Retain the direction of growth of that particular primary. Air takes
  # hold of each bristle after the tip, combing the ends to the right.
  reach=dt*(.87+.28*ease(age,5,11))
  mid=loc+dir*(.88*vx*reach[:,None]-3.2)
  mid[:,0]+=.5*reach**2
  mid[:,1]+=(vy-3.63)*dt-.127*dt**2
  ax=np.gradient(mid,axis=0)
  norm=np.stack([-ax[:,1],ax[:,0]],axis=-1)
  norm/=np.maximum(.001,np.linalg.norm(norm,axis=-1)[:,None])
  q=ease(age,0,8.5)
  width=(2.65+power*q)*(1+.61*ease(age,8,14))*(.62 if variant==2 else 1.)
  alpha=close*ease(age,0,2.4)
  pressure=(.14+.54*np.sin(np.pi*u*.91)**.7+.23*u)*width
  # The body opens with a single tight contact, then separates at its dry end.
  fall=ramp01((.9-u)*2.5)
  filament(c,mid,norm,[0.],pressure*fall,ink,.96*alpha)
  for n in range(24):
   s=rng.uniform(-1.09,1.09)
   a=.83 if n%4==0 else .44
   stop=rng.uniform(.52,1.04)
   w=width*rng.uniform(.018,.138)
   jitter=rng.uniform(0,6.28)
   split=width*(.046*np.sin(21*u+jitter)+.023*np.cos(66*u+.5*jitter))*u
   delta=pressure*s+split
   r=w*(.21+.89*np.sin(pi*u)**.47)*ramp01((stop-u)*8.)
   col=[ink,ink,0xffedc1,0xf5fae6,ink][n%5] if variant==1 else [ink,0xffdc9d,ink,ink,0xbce7d4][n%5]
   filament(c,mid,norm,delta,r,col,alpha*a)
  # Small broken pieces from the loaded edge, drifting along the same path.
  for i in range(18):
   p=rng.uniform(.47,1.)
   b=min(len(u)-1,round(p*(len(u)-1)))
   radius=min(2.45,width*rng.uniform(.02,.103))
   w=(rng.choice([-1,1])*rng.uniform(.62,1.21))*width
   center=mid[b]+norm[b]*w
   dot(c,*center,radius,ink,alpha*rng.uniform(.19,.85))
def ramp01(x):
 u=np.clip(x,0.,1.);return u*u*(3.-2.*u)

