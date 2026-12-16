"""The signature is cut from three real repeats in Miso's sweater.

A pair of cubic intersections recovers the *red interval* between each two
existing ivory bands. Those six sides become the actual spaced strokes of
the identity. The airborne period completes the shortened middle stroke.
"""
from clockwork import *
from brand import *
from character import *
import sweater as fiber
from tennis import ball
from dataclasses import dataclass
import fieldday as hero
from lens import extract

HEIGHT=582*100/SIGN.span
LOCK=2584
FIRST_HIT=2491
FINAL_HIT=2528
NEEDLE=2405
TRACKS=(7,6,5)
SIDES=(0,1,2)

def pose(x,y,z,phi,pt):
 a,b=rot(pt,phi)
 return x+a*z,y+b*z
def spline(p,t):
 return fiber.hem_position(p,t)
def slope(p,t):
 return tuple(3*(1-t)**2*(p[1][k]-p[0][k])+6*t*(1-t)*(p[2][k]-p[1][k])+3*t*t*(p[3][k]-p[2][k])for k in (0,1))
def subpath(p,a,b):
 start=spline(p,a)
 end=spline(p,b)
 d=(b-a)/3
 m,n=slope(p,a)
 u,v=slope(p,b)
 return start,(start[0]+d*m,start[1]+d*n),(end[0]-d*u,end[1]-d*v),end
def border(p,q,l,r):
 v=sat((p-l[0])/(r[0]-l[0]))
 for _ in range(2):
  x=(1-v)**2*l[0]+2*v*(1-v)*q[0]+v*v*r[0]
  dx=2*((1-v)*(q[0]-l[0])+v*(r[0]-q[0]))
  v=sat(v+(p-x)/dx)
 return (1-v)**2*l[1]+2*v*(1-v)*q[1]+v*v*r[1]
def intersection(path,arc):
 a,b=0.,1.
 for _ in range(20):
  m=(a+b)*.5
  x,y=spline(path,m)
  if y<border(x,*arc):a=m
  else:b=m
 return .5*(a+b)

@dataclass(frozen=True)
class Rib:
 left:tuple
 right:tuple
 up:tuple=(0.,0.)
 down:tuple=(0.,0.)
 @property
 def center(self):
  return four(spline(self.left,.5),spline(self.right,.5),.5)
 def draw(self,c,k=FLAME):
  # Two cubic quarters per cap. Both the initial square ends and the
  # eventual half-circles are exact tangencies to the side splines.
  def crown(a,b,v):
   mid=four(a,b,.5)
   peak=add(mid,v)
   m=(v[0]*.55228474983,v[1]*.55228474983)
   d=((b[0]-a[0])*.276142374915,(b[1]-a[1])*.276142374915)
   return ((*add(a,m),*sub(peak,d),*peak),(*add(peak,d),*add(b,m),*b))
  pts=[self.left[0],fiber.cubic(self.left),*crown(self.left[-1],self.right[-1],self.down),
       fiber.reverse_cubic(self.right),*crown(self.right[0],self.left[0],self.up)]
  shape(c,path(pts,True),k)
 def to(self,b,hi,lo,roundness):
  def stroke(a,b):
   return tuple(four(p,q,lerp(hi,lo,i/3))for i,(p,q)in enumerate(zip(a,b)))
  return Rib(stroke(self.left,b.left),stroke(self.right,b.right),
             four(self.up,b.up,roundness),four(self.down,b.down,roundness))

def origin(x,y,z,g,cloth=hero.BAND):
 rx,ry,angle,length,b,e=fiber.space(g)
 _,l,r=fiber.main_shape(b,e,g.arch)
 arc0=(((b+e)*.5,-79+2*(5+g.arch)),l[0],r[0])
 arc1=(((b+e)*.5,76+2*(-5+g.arch*.88)),l[3],r[3])
 def band(i,edge):
  w=cloth.thickness
  v=e-cloth.edge-i*cloth.gap+cloth.slip-w*.5
  # These are the controls used by sweater.stripe_path, before clipping.
  p=fiber.side_curve(v,b,e,g.arch,-92,91)
  seed=g.drive*1.6*g.recoil*sin(i*.36+cloth.seed)
  q=((p[0][0]+2,p[0][1]),(p[1][0]-2+seed,p[1][1]+11),
     (p[2][0]-1+seed,p[2][1]-14),(p[3][0]+6,p[3][1]))
  q=tuple((a+w*edge,h)for a,h in q)
  a=intersection(q,arc0);b1=intersection(q,arc1)
  cropped=subpath(q,a,b1)
  return tuple(pose(x+rx*z,y+ry*z,z,radians(angle),pt)for pt in cropped)
 return tuple(Rib(band(i+1,1),band(i,0))for i in TRACKS)

@memo(128)
def source(t):
 x,y,z,g,_=hero.wearing(t)
 return origin(x,y,z,g)
def lockup(size=HEIGHT):
 return SIGN.corners(960,540,size)
def wording(t):
 # Open exactly enough room to admit the word, from its own advances.
 # A stationary optical center is retained throughout the last action.
 return key(t,(2527,0),(2535,.073,.018),(2554,.603,.0307),
            (2569,.94,.0094),(LOCK,1))
def carry(t):
 return (SIGN.span-SW)*HEIGHT*.005*(1-wording(t))
def at(u,v,size=HEIGHT):
 a,b,s=lockup(size)
 return a+s*u,b+s*v
def base_strokes(i):
 a,b,c,d=STITCHES[i]
 return *at(a,b),*at(c,d)
def topkick(t):
 return key(t,(2489,0),(2492.7,6.6),(2497,-1.7),(2506,0))
def goal(i,t):
 ax,ay,bx,by=base_strokes(i)
 ax+=carry(t)
 bx+=carry(t)
 v=(spine[0],spine[1])
 if i==1:
  w=topkick(t)
  ax+=w*v[0]
  ay+=w*v[1]
 r=HEIGHT*EDGE/100
 def side(k):
  q=(k*v[1]*r,-k*v[0]*r)
  top=add((ax,ay),q)
  bottom=add((bx,by),q)
  return tuple(four(top,bottom,j/3)for j in range(4))
 return Rib(side(-1),side(1),(-v[0]*r,-v[1]*r),(v[0]*r,v[1]*r))

def rain(c,t,raw):
 # The field opens at the two original neighboring cream courses. Their
 # curvature advances across the landscape asymmetrically, clearing the
 # left half first. Above and below the shirt they meet out of frame.
 if t<=NEEDLE:return
 if t>=2457:
  rr(c,0,0,W,H,0,CREAM)
  return
 l=raw[0].left
 r=raw[-1].right
 top=quick(t,2405,2428)
 down=quick(t,2409,2434)
 pace1=quick(t,2414,2449)
 pace2=quick(t,2419,2456)
 def edge(side,sign):
  seq=[]
  for j,(x,y)in enumerate(side):
   phase=j/3
   dist=914 if sign<0 else 1266
   if sign>0:v=quick(t,2418+5*phase,2451+5*phase)
   else:v=quick(t,2412+6*phase,2443+6*phase)
   dy=lerp(-top*612,down*618,phase)
   wave=sin(pi*phase)*29*(1 if sign>0 else -1)*arc(t,2412,2451)
   seq.append((x+sign*(6.35+dist*v)+wave,y+dy))
  return seq
 a=edge(l,-1)
 b=edge(r,1)
 left_bottom,right_bottom=a[-1],b[-1]
 lower=four(left_bottom,right_bottom,.5)
 high=four(b[0],a[0],.5)
 p=path([a[0],fiber.cubic(a),(lower[0],lower[1]+64*arc(t,2408,2430),*b[-1]),
       fiber.reverse_cubic(b),(high[0],high[1]-84*arc(t,2405,2426),*a[0])],True)
 shape(c,p,CREAM)
def swung(i,t,base):
 delay=i*3.1
 w=snapin(t,2443+delay,2478+delay,.029,.78)
 h=snapin(t,2446+delay,2480+delay,.024,.76)
 k=quick(t,2445+delay,2476+delay)
 return base.to(goal(i,t),w,h,k)
def moving(c,t,raw):
 for i,base in enumerate(raw):
  if t>=2480+i*3.1:
   # Switch each settled interval to the exact vector stroke used in
   # every instance of the logo. This also preserves its subpixel edge
   # coverage as the group reaches its final, perfectly static lockup.
   x,y,z=lockup()
   with move(c,x+carry(t),y,z):stitch(c,i,FLAME,topkick(t)/z)
   continue
  rib=swung(i,t,base)
  color=tint(hero.POPPY.base,FLAME,quick(t,2441,2462))
  rib.draw(c,color)

def aperture(c,t,raw):
 # Close a *single* uninterrupted picture around the three real bands.
 # The whole dog remains visible until the opposing edges reach him.
 # Edges end on the curves of the neighboring negative stripes.
 if t<=NEEDLE:return
 if t>=2446:
  rr(c,0,0,W,H,0,CREAM)
  return
 def edge(side,sign):
  knots=[]
  for j,(xx,yy) in enumerate(side):
   f=j/3
   delay=sign*2.7*(f-.5)
   if sign<0:q=smooth(t,2404+delay,2440+delay)
   else:q=smooth(t,2406+delay,2442+delay)
   x=lerp(-76 if sign<0 else W+76,xx+sign*5.7,q)
   top=quick(t,2413,2440)
   bottom=quick(t,2417,2443)
   vertical=lerp(top,bottom,f)
   y=lerp(-106+f*(H+212),yy+4*(1-2*f),vertical)
   knots.append((x,y))
  return knots
 l=edge(raw[0].left,-1)
 r=edge(raw[-1].right,1)
 mid=four(l[0],r[0],.5)
 low=four(l[-1],r[-1],.5)
 p=path([l[0],fiber.cubic(l),(low[0],low[1]+13*arc(t,2417,2443),*r[-1]),
       fiber.reverse_cubic(r),(mid[0],mid[1]-11*arc(t,2413,2440),*l[0])],True)
 p.addRect(R(-4,-4,W+8,H+8))
 p.setFillType(sk.PathFillType.kEvenOdd)
 shape(c,p,CREAM)
 if t>2441:rr(c,0,0,W,H,0,CREAM,quick(t,2441,2445))

def imprint(c,t,variant=0):
 x,y,z=lockup()
 if t<2513:return
 x+=carry(t)
 with move(c,x,y,z),move(c,SIGN.opening,SIGN.rise,SIGN.em):
  glyphs=types(SIGN.version)
  if t>=LOCK:
   shape(c,name(SIGN.version),PEN)
   return
  if not variant:
   v=wording(t)
   edge=lerp(-SIGN.gap,bounds()[0],v)
   skew=.28*(1-smooth(v,.60,1))
   wipe=path([(-50,-6),(edge+56*skew,-6),(edge-36*skew,86),(-50,86)],True)
   with mask(c,wipe):shape(c,name(SIGN.version),PEN)
   return
  for i,g in enumerate(glyphs):
   start=(2515,2522,2530,2539)[i]
   end=(2557,2566,2574,LOCK)[i]
   v=quick(t,start,end)
   if v<=0:continue
   if v>=1:shape(c,g,PEN);continue
   b=g.computeTightBounds()
   edge=lerp(b.left()-28,b.right()+11,v)
   p=path([(b.left()-39,-4),(edge+25,-4),(edge-10,85),(b.left()-39,85)],True)
   with mask(c,p),move(c,-9*(1-v),0):shape(c,g,PEN)

def strike(t):
 x,y,_,_=base_strokes(1)
 x+=carry(t)
 d=topkick(t)
 x+=d*spine[0]
 y+=d*spine[1]
 r=20.
 n=key(t,(FIRST_HIT,0),(2492.25,.84),(2495,0))
 rb=(1-.138*n)
 ra=1/sqrt(rb)
 f=r/hypot(spine[0]*ra,spine[1]*rb)
 s=HEIGHT*EDGE*.01
 return x-spine[0]*(s+ra*ra*f),y-spine[1]*(s+rb*rb*f),r,n

def orbit(t):
 tx,ty=at(*POINT)
 tx+=carry(t)
 r=EDGE*HEIGHT*.01
 if t<hero.LIFT:
  x,y,b=hero.hold_ball(t)
  return x,y,hero.BALL_SIZE,b
 if t<FIRST_HIT:
  x,y,k=hero.boop(hero.LIFT)
  ax,ay,ar,_=strike(FIRST_HIT)
  v=u(t,hero.LIFT,FIRST_HIT)
  return lerp(x,ax,v),lerp(y,ay,v)-4*268*v*(1-v),lerp(hero.BALL_SIZE,ar,smooth(v,.13,.98)),k*(1-smooth(v,.0,.035))
 if t<2493.6:return strike(t)
 if t<FINAL_HIT:
  f=u(t,2493.6,FINAL_HIT)
  x,y,r0,k=strike(2493.6)
  return lerp(x,tx,f)+4*4*f*(1-f),lerp(y,ty,f)-4*64*f*(1-f),lerp(r0,r,smooth(f)),k*(1-smooth(f,0,.06))
 settle=key(t,(2528,0,6.98),(2529.5,4.7),(2535,-.87),(2544,0))
 return tx,ty+settle,r,.19*bell(t,2529,1.3)

def closing_ball(c,t):
 x,y,r,b=orbit(t)
 v=1-quick(t,2498,2534)
 spin=hero.spin(min(t,hero.LIFT))-max(0,t-hero.LIFT)*3.9
 if t>=2545:
  a,d,z=lockup()
  with move(c,a+carry(t),d,z):dot(c,*POINT,EDGE,FLAME)
 else:
  ball(c,x,y,r,FLAME,spin,t*.014,.13,b,seam=v,texture=v,light=.72*v)

def signature(c,t,variant=0):
 if t>=LOCK:
  rr(c,0,0,W,H,0,CREAM)
  SIGN.draw(c,960,540,HEIGHT)
  return
 if t<2446:hero.position(c,t)
 if t>=NEEDLE:
  raw=source(min(t,2444.))
  (aperture if variant==2 else extract)(c,t,raw)
  if t>=2439:
   with move(c,alpha=quick(t,2439,2441)):moving(c,t,raw)
 imprint(c,t,variant==1)
 closing_ball(c,t)
def measured(size=HEIGHT):
 s,c=dest(W,H,CREAM)
 SIGN.draw(c,960,540,size)
 buf=s.makeImageSnapshot().toarray()
 out=[]
 for q in (2,18,80):
  yy,xx=np.where(np.max(cv2.absdiff(buf,buf[0,0].reshape(1,1,4).repeat(H,0).repeat(W,1)),axis=2)>q)
  out.append([q,int(xx.min()),int(xx.max()),int(yy.min()),int(yy.max()),
            float((xx.min()+xx.max()+1-W)/2),float((yy.min()+yy.max()+1-H)/2)])
 return out

if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'sketch'
 if arg in ('sketch','sample','type','stretch','curtain'):
  s,c=dest(1539,869,PEN)
  panels=(2404,2431,2491,2585)if arg=='sketch' else (2417,2441,2460,2528)if arg=='sample' else (2421,2491,2550,2585)if arg=='stretch' else (2534,2550,2534,2550)
  if arg=='curtain':panels=(2418,2426,2436,2459)
  for i,t in enumerate(panels):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):signature(c,t,arg=='type'and i>=2)
 elif arg=='balance':
  print('bounds',measured())
  print('stitches',STITCHES)
  for src,i in zip(source(2405),SIDES):print(i,'center',src.center,'to',goal(i,2530).center)
  print('tap',orbit(FIRST_HIT),'point',orbit(LOCK))
  s,c=dest(W,H,CREAM)
  signature(c,LOCK)
 else:
  s,c=dest(W,H,CREAM)
  signature(c,float(arg),len(sys.argv)>2)
 write_snapshot(s,D/f'proof/sign-{arg}.png')
