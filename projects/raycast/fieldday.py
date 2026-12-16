"""The hero state of Sunday Fetch, ready to hand its red yarn to the mark."""
from character import *
from brand import *
from clockwork import *
from tennis import ball
from typeplay import word,layout,baseline
from sweater import *
from dataclasses import dataclass,replace
import garden
import invites as art

HEIGHT=1080
GROUND=689.
BACK=804.
BAND=Knit(gap=48)
POINT_ON=2400.
LIFT=2402.75
BALL_SIZE=47.
ROOT_X=960-(BACK/2+17)
SCALE=1.
DAY=garden.RIVER
HERO=art.Page('Invitation',W,H,'wide',DAY,1,GROUND/H,1,BACK,'trot',.157,.854,78,40)

def wearing(t):
 # A planted stand, two intent looks, a soft wind-up and one last tap.
 g=rest(BACK,breath=.44*hz(t,.98),
     crouch=.31*bell(t,2339,7)+.42*bell(t,2391,7)+.36*bell(t,2401.7,3.8),
     lean=key(t,(2300,0),(2340,4),(2359,-1),(2390,5),(2399,-1),(2406,3),(2420,1)),
     lift=key(t,(2309,0),(2331,36),(2358,6),(2372,14),(2383,5),(2399,38),(2420,0)))
 impulse=key(t,(2280,0),(2281.42,.84),(2284,0),(2297,0),(2298.4,.22),(2301,0),
           (2400,0),(2401.48,1),(2404,0))
 e=Acting(
  tongue=key(t,(2262,.74),(2276,.09),(2286,.12),(2304,.66),(2338,.16),(2348,.72),(2364,.81),(2384,.40),(2394,.02),(2405,.01),(2425,.62)),
  lid=eye(t,2283,2316,2346,2403),gaze_y=key(t,(2278,-.52),(2305,-.51),(2334,-.79),(2342,-.37),(2362,-.89),(2399,-.35),(2413,-.88),(2440,-.55)),
  gaze=key(t,(2353,.94),(2390,.57),(2401,.95),(2414,.19),(2430,-.63)),
  pitch=key(t,(2266,-6),(2275,-9),(2279,-15),(2282,-11),(2289,-16),(2306,-7),(2327,-11),(2338,-15),(2344,-12),(2358,-19),(2376,-15),
          (2390,-11),(2397,-17.4,-1.34),(2399.7,-20.4),(2401.72,-18.62),(2405,-21.5),(2422,-16.3)),
  head_y=key(t,(2300,0),(2336,-2),(2346,3),(2362,-1),(2391,3),(2400,-5),(2402,-1),(2408,-7),(2419,-3)),
  alert=.41+.28*bell(t,2338,7)+.44*bell(t,2398,9),boop=impulse,
  tip=.33*hz(t,1.73)-.48*flick(t,2403,6),ear=.13*hz(t,1.41)+.31*flick(t,2344,8)+.39*flick(t,2405,6),
  tail=.62*hz(t,2.1)+.26*flick(t,2404,8),curl=.61*hz(t,2.1,-.17),bell=.23*hz(t,1.82),
  pant=.25*hz(t,2.18),breeze=.12+.08*hz(t,.67),scarf=.11*hz(t,2.52),smile=.34)
 return ROOT_X,GROUND,SCALE,g,e

def horizon_mu(g,e,t):
 # Locate the point with a horizontal tangent to the actual nose,
 # compensating both its angle and compression. The ball teeters just
 # either side as Miso tries to hold it still.
 q=motion(g,e)
 theta=radians(q.pitch+5)
 low=.20;high=.86
 for i in range(13):
  m=.5*(low+high)
  k=1-m
  dx=(2*k*k+84*k*m-m*m)*(1+.043*q.boop)
  dy=(-9*k*k-4*k*m+15*m*m)*(1-.18*q.boop)
  if dx*sin(theta)+dy*cos(theta)<0:low=m
  else:high=m
 s=m+.021*hz(t,.8,.39)+.039*flick(t,2344,6)
 return lerp(s,.54,smooth(t,2391,2399))
def touch(x,y,z,g,e,t):
 return contact_point(x,y,z,g,e,BALL_SIZE,horizon_mu(g,e,t))
def boop(t):
 return touch(*wearing(t),t)
def hold_ball(t):
 return boop(t)
def spin(t):
 return key(t,(2280,351,-3.3),(2288,336),(2298,341),(2305,338),(2340,331),(2346,337),
            (2362,327),(2390,334),(2400,313,-2),(2403,304,-3.9))

def launch_type(c,t,q=HERO):
 # The brief exit anticipates the seam rising out of the picture.
 a=leave(t,2393,2413)
 b=leave(t,2397,2417)
 p,f,x,y,_=art.title_points(q)
 for j,(g,at) in enumerate(((p,x),(f,y))):
  v=a if j==0 else b
  xx,yy,z=at
  with cropped(c,xx-g.w/2-3,yy-.91*z,g.w+6,1.25*z):
   g.draw(c,xx,yy-(1.4*z)*v,.5)
 w=q.info_size
 with cropped(c,560,q.height*q.info-w,800,2*w):
  art.event_info(c,q,y=q.height*q.info+2*w*leave(t,2398,2418))
def park(c,t,q=HERO):
 # Full-bleed landscape after four frames have agreed on a horizon.
 garden.field_base(c,W,H,q.field,0,t)
 garden.distance(c,W,H,GROUND,q.field,t,1,cloud_offset=-300,spread=166)
 garden.hillside(c,W,H,GROUND,q.field,1,meadow=1)
 garden.borders(c,W,H,GROUND,q.field,t,1)
def finish_park(c,t,q=HERO):
 garden.foreground(c,W,H,GROUND,q.field,t,q.family)
def position(c,t,q=HERO,dog=True,foreground=True,words=True):
 park(c,t,q)
 if words:launch_type(c,t,q)
 if dog:actor(c,*wearing(t),BAND,shadow_color=q.field.trunk)
 if foreground:finish_park(c,t,q)
def star(c,t,q=HERO):
 position(c,t,q)
 x,y,b=hold_ball(t)
 ball(c,x,y,BALL_SIZE,FLAME,spin(t),t*.014,.13,b)

if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'options'
 if arg=='options':
  s,c=dest(1539,869,PEN)
  for i,q in enumerate((HERO,replace(HERO,field=garden.LAWN),replace(HERO,field=garden.SUNNY),replace(HERO,field=garden.FROST))):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):star(c,2359,q)
 else:
  s,c=dest(W,H,CREAM)
  star(c,float(arg))
 print('turnover',boop(2400),boop(LIFT))
 print('stitches',stripes(wearing(2400)[3],BAND),ROOT_X)
 write_snapshot(s,D/f'proof/fieldday-{arg}.png')
