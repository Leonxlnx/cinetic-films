"""Windward | registration of a painted tern with a physical flight pose.

The world uses pixels as film units. The new bird is fit as a rigid pose and
wing angles, not as a deformation of the illustration.
"""
from flight import *
import dataclasses
def printed(f):
 # The crest of the emblem is inked at a slightly different angle on the sail.
 q=sail_mesh('main',f)
 xs=q[0,:,2];ys=q[:,0,3]
 def point(x,y):
  px,py=Pose(-217,-338,1,-9)(x,y)
  dx,dy=(np.interp(py,ys,[np.interp(px,xs,row) for row in q[:,:,i]]) for i in [0,1])
  return ship(f)(dx,dy)
 return np.array([point(x,y) for x,y in [
   (1,6),(45,10),(-46,57),(-44,-27),(-97,-26),(47,-44),(104,-55)]])
def tips(n,p=ID):
 a,b=p.cs
 basis=n.basis()
 def project(pos):
  world=np.array(pos)@basis
  d=n.scale/(1-world[2]*n.scale/2350)
  return p(n.x+world[0]*d,n.y-world[1]*d)
 def surface_point(net,i,j):
  pos,u,v=net
  x=u[0];y=v[:,0]
  return project(np.array([np.interp(j,y,[np.interp(i,x,row) for row in pos[:,:,k]]) for k in range(3)]))
 def pair(sign):
  net=n.wing_net(sign)
  return [surface_point(net,48,3),surface_point(net,115,22)]
 return np.array([project([0,5,0]),project([69,5.7,0]),surface_point(n.tail_net(),62,0),
         *pair(1),*pair(-1)])
def build_t(x,f):
 old=in_flight(f)
 x0,y0=gauze_anchor(f)
 dx,dy,w,h,g,b,wing,sweep,arch,tail,bias=x
 return Tern(x0+dx,y0+dy,w,h,g,b,wing,sweep,arch,tail,bias,1.)
def closing_pose(f=2173):
 from scipy.optimize import least_squares
 gaze=in_flight(f)
 start=np.array([0.,0.,.99,63.,15.,-4.7,.26,0.,1.33,-.28,-.16],float)
 limit=np.array([13,15,.16,18.,13,14,.32,.5,.75,.22,.33])
 target=printed(f)
 print('Printed sail',target.round(1))
 print('Old projection',tips(gaze).round(1))
 print('old mean',np.linalg.norm(target-tips(gaze),axis=1).mean())
 def err(x):
  pt=tips(build_t(x,f))
  goal=target-pt
  weights=np.array([2.4,.75,1,1.3,1.,1.1,1.2])
  return np.append((goal*weights[:,None]).flatten(),3.4*(x-start)/limit)
 def jac(x):
  # Net is in float32. Finite differences need directional resolution across long feathers.
  delta=limit*.0001
  columns=[]
  for i,t in enumerate(delta):
   a=x.copy();b=x.copy()
   a[i]+=t;b[i]-=t
   columns.append((err(a)-err(b))/(2*t))
  return np.array(columns).T
 lower=np.array([-28,-28,.76,36.,-6.,-31.,-.09,-.46,.57,-.59,-.41])
 upper=np.array([28,28,1.31,90.,28.,21.,.95,.49,2.1,.10,.46])
 res=least_squares(err,start,jac=jac,bounds=(lower,upper),x_scale=limit,max_nfev=36)
 fit=build_t(res.x,f)
 print('Fit',res.nfev,res.cost,res.x.round(5))
 print('Projected',tips(fit).round(1))
 print('Residuals',np.linalg.norm(target-tips(fit),axis=1).round(3))
 return res.x
def flight_test():
 for f in (2126,2157,2172,2183,2193,2200,2228,2230,2271,2324,2342,2351,2360,2363,2372,2381,2390,2402,2410,2420,2430,2440,2450,2460,2470):
  n=in_flight(f)
  p=DETAIL if f<FIRST_WIDE else ID
  xy=tips(n,p)
  print(f,'head %.0f %.0f'%tuple(xy[1]),'shoulder %.0f %.0f'%tuple(xy[0]),'wing %.0f %.0f | %.0f %.0f'%tuple(xy[[4,6]].flatten()))
def study():
 closing_pose();flight_test()
if __name__=='__main__':study()
