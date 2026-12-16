"""Position and support tests, with no animation export."""
from ribbon_run import *
from puppetry import EDGE_POINTS
def v_max(v,key):
 return max(v,key=lambda x:x[key]) if v else None
def simplify(v):
 if isinstance(v,float):return round(v,3)
 if isinstance(v,(tuple,list)):return [simplify(x)for x in v]
 return v
def probe(route=0):
 print('First plant',PX,'take',AT2,FRONT,'target',FINAL+hero.BACK,'stop',STOP)
 contacts={}
 traction={}
 slip=(0,None)
 closest=[]
 height=[]
 windows_test=[]
 gain=[]
 def face(x,y,z,g,e):
  xx,yy=nose(g,e)
  return x+z*xx,y+z*yy
 supports=[]
 # 120 Hz numerical derivatives. These are geometric, not pixel tests.
 for i in range(2065*2,2341*2):
  t=i*.5
  x,y,z,g,e=player(t,route)
  contact={}
  for fore,near,root,sole in g.legs():
   j=joint(root,sole,fore,near)
   gain.append((j.extension,t,fore,near))
   if sole.y>-.0002:
    key0=(fore,near)
    xx=x+z*sole.x
    contact[key0]=xx
    if key0 in traction:
     a=abs(xx-traction[key0])
     if a>slip[0]:slip=(a,(t,key0))
    else:supports.append((t,key0,xx))
    if t<2160:
     a=ROUTES[route][SQUARE]
     windows_test.append((min(xx-a.x,a.right-xx)-33*z,t,key0,xx))
  traction=contact
  nx,ny=face(x,y,z,g,e)
  a,b,r,k=follow(t,route)
  d=hypot(a-nx,b-ny)-r-18*z
  if t<2279.9:closest.append((d,t,a,b,nx,ny))
  aa,bb=eyes(g,e)
  height.append((y+z*(bb-59),t,x+z*aa))
 print('support starts',simplify(supports))
 print('worst slip (px, 0.5f step)',simplify(slip),'maximum reach',simplify(max(gain)))
 print('window margin',simplify(min(windows_test)))
 print('eye-top clearance',simplify(min(height)))
 for lo,hi in ((2065,2094),(2094,2155),(2155,2220),(2220,2273),(2273,2280)):
  print('orb distance',lo,hi,simplify(min(v for v in closest if lo<=v[1]<hi)))
 # Exact one-sided limits at the stage and speech joints.
 for t in (2067,2100,2160,2266,2282.6,2297,2298):
  a=player(t-.0001,route);b=player(t,route)
  qa,qb=follow(t-.0001,route),follow(t,route)
  def hinges(p):
   x,y,z,g,e=p
   return [(x+z*foot.x,y+z*foot.y)for _,_,r,foot in g.legs()]+[face(*p)]
  delta=max(hypot(i-k,j-l)for (i,j),(k,l)in zip(hinges(a),hinges(b)))
  print(t,'sample discontinuity',round(delta,4),round(hypot(qa[0]-qb[0],qa[1]-qb[1]),4))
if __name__=='__main__':probe()
