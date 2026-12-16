"""A cubic bank whose horizontal position and tangent are known at every baseline."""
from stock import *
from dataclasses import replace
from bisect import bisect_right
class CurveError(ValueError):pass

def hermite(a,b,p,q,u):
 return a+(b-a)*u*u*(3-2*u)+u*(1-u)*((1-u)*p-u*q)
@dataclass(frozen=True)
class Bank:
 # Tuples (height, x, dx/dy). Both Bezier control points translate with their node.
 v:tuple
 def __post_init__(self):
  if any(k[0]>=l[0]for k,l in zip(self.v,self.v[1:])):raise CurveError('Non-monotone bank')
 @cached_property
 def ys(self):return tuple(a for a,_,_ in self.v)
 @cached_property
 def cubics(self):
  curves=[]
  for a,b in zip(self.v,self.v[1:]):
   y,x,d=a; yy,xx,dd=b; h=(yy-y)/3.
   curves.append(((x,y),(x+h*d,y+h),(xx-h*dd,yy-h),(xx,yy)))
  return tuple(curves)
 def node(self,i):
  y,x,d=self.v[i]
  return x,y
 def control(self,i):
  return (self.cubics[i-1][2] if i>0 else None,self.cubics[i][1] if i<len(self.cubics) else None)
 def where(self,y):
  i=max(0,min(len(self.v)-2,bisect_right(self.ys,y)-1))
  y0,x0,a=self.v[i];y1,x1,b=self.v[i+1];h=y1-y0
  return x0,x1,h*a,h*b,(y-y0)/h,h
 def x(self,y):
  x,xx,a,b,u,h=self.where(y)
  if u<0:return x+u*a
  if u>1:return xx+(u-1)*b
  return hermite(x,xx,a,b,u)
 def dx(self,y):
  x,xx,a,b,u,h=self.where(y)
  u=clip(u)
  return (6*u*(1-u)*(xx-x)+(1-u)*(1-3*u)*a-u*(2-3*u)*b)/h
 @cached_property
 def extrema(self):
  result=[]
  for (y,x,d),(yy,xx,dd)in zip(self.v,self.v[1:]):
   h=yy-y
   a=6*(x-xx)+3*h*(d+dd);b=6*(xx-x)-h*(4*d+2*dd);c=d*h
   disc=b*b-4*a*c
   if disc<0:continue
   if abs(a)<1e-10: roots=() if abs(b)<1e-10 else (-c/b,)
   else:roots=((-b+disc**.5)/(2*a),(-b-disc**.5)/(2*a))
   result.extend(y+h*q for q in roots if 0<q<1)
  return tuple(sorted(set([*result,*self.ys])))
 def limit(self,a,b,left=True):
  choose=min if left else max
  return choose(self.x(a),self.x(b),*[self.x(y)for y in self.extrema if a<y<b])
 def mesh(self,ys):
  ys=np.asarray(ys)
  d=np.asarray(self.v)
  ix=np.clip(np.searchsorted(d[:,0],ys,side='right')-1,0,len(self.v)-2)
  a=d[ix];b=d[ix+1]; h=b[...,0]-a[...,0];u=(ys-a[...,0])/h
  x=hermite(a[...,1],b[...,1],a[...,2]*h,b[...,2]*h,u)
  return np.where(u<0,a[...,1]+u*a[...,2]*h,np.where(u>1,b[...,1]+(u-1)*b[...,2]*h,x))
 def trace(self,end=None,start=None):
  ya, yb=self.ys[0],self.ys[-1]
  if end is None:end=yb
  if start is None:start=ya
  p=sk.Path()
  p.moveTo(self.x(start),start)
  if start<ya:
   value=min(end,ya)
   p.lineTo(self.x(value),value)
  for i,(a,b,c,d)in enumerate(self.cubics):
   if end<=a[1]or start>=d[1]:continue
   if start<=a[1] and end>=d[1]:
    p.cubicTo(*b,*c,*d)
   else:
    y0=max(start,a[1]); y1=min(end,d[1]); h=(y1-y0)/3
    x0=self.x(y0);x1=self.x(y1)
    p.cubicTo(x0+self.dx(y0)*h,y0+h,x1-self.dx(y1)*h,y1-h,x1,y1)
  if end>yb:p.lineTo(self.x(end),end)
  return p
 def clipping(self,right=True,start=0,end=H,outer=None):
  if outer is None:outer=W+8 if right else -8
  p=self.trace(end,start)
  p.lineTo(outer,end);p.lineTo(outer,start);p.close()
  return p
 def shift(self,x=0,y=0,z=1):
  return Bank(tuple((j*z+y,i*z+x,d)for j,i,d in self.v))
 def offset(self,x):
  return Bank(tuple((j,i+x,d)for j,i,d in self.v))
 def blend(self,other,u):
  return Bank(tuple(tuple(mix(i,j,u)for i,j in zip(a,b))for a,b in zip(self.v,other.v)))
 def scale_x(self,z,center=CX):
  return Bank(tuple((j,center+(i-center)*z,d*z)for j,i,d in self.v))
 def open(self,x):
  return Bank(tuple((j,x,0.)for j,i,d in self.v))
 def transformed(self,idx,delta):
  return Bank(tuple((a,b+(delta if i==idx else 0),c)for i,(a,b,c) in enumerate(self.v)))
 def reverse(self):
  return Bank(tuple((H-a,b,-c)for a,b,c in self.v[::-1]))
 @cached_property
 def min_x(self):
  return self.limit(self.ys[0],self.ys[-1])
 @cached_property
 def max_x(self):
  return self.limit(self.ys[0],self.ys[-1],False)
MAIN=Bank(((0,1150,-1.23),(300,775,-.38),(604,1040,-.08),(899,759,.27),(1080,1218,1.30)))
FINAL_SHIFT=-430
def active(factor=0):
 return MAIN.transformed(2,factor*FINAL_SHIFT)

def verify():
 edges=[]
 for t in np.linspace(0,1,73):
  k=active(float(t))
  ys=np.linspace(0,1080,401)
  e=max(abs(k.mesh(ys)-np.array([k.x(y)for y in ys])))
  assert e<1e-6
  assert abs(k.x(604)-1040-FINAL_SHIFT*t)<.00001
  assert abs(k.control(2)[0][0]-MAIN.control(2)[0][0]-FINAL_SHIFT*t)<.0001
  for a in range(310,900,23):
   assert k.limit(a,a+23)<=min(k.mesh(np.arange(a,a+23)))+.0001
  edges.append((k.min_x,k.max_x))
 return [float(min(i for i,j in edges)),float(max(j for i,j in edges))]
if __name__=="__main__":print("Bounds",verify())
