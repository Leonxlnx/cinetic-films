"""The full stop becomes a play ball and the two words become width constraints.
All positions are 1920 × 1080 drawing units. The first edit is at frame 54.
"""
from clockwork import *
from typeplay import word,layout,baseline
from brand import *
from character import *
from tennis import ball
from controls import grip,bracket,SELECT,PIN_TOP,XL,XR

# Nose portrait. The same stage returns in the completed avatar.
PORTRAIT=(681.,806.,4.18)
POR_BACK=302.
BIRTH=30
CUT=54
RADIUS=113.
DARKWORD=0x20202a

def portrait_pose(t):
 boop=key(t,(30,0),(31.75,1),(34.5,0))
 angle=key(t,(0,-19.8,-.4),(8,-22.3),(21,-15.3),(27,-18,-.9),(30,-20.4,-.14),
           (32,-18.72),(38,-23.6),(47,-21.6,.59),(56,-12.4,1.3))
 shift=key(t,(0,1.5,-.35),(8,-2.5),(21,4.7),(26,1,-1.7),(30,-6,-.6),
           (32,-2),(37,-9),(49,-4,1),(56,12,2.4))
 follow=key(t,(0,-4,.56),(13,3.8),(26,.5,-.56),(32,-4),(43,-3),(57,11,1.5))
 e=Acting(
  tongue=key(t,(0,.6,-.011),(19,.165),(31,0),(42,.71),(55,.89)),
  lid=eye(t,33.25,d=7.0),
  gaze=key(t,(0,1),(17,.79),(30,.85),(43,.65),(54,.91)),
  gaze_y=key(t,(0,-.55),(10,-.9),(30,-.27),(38,-1),(48,-.43),(56,.6)),
  ear=key(t,(0,0,.03),(10,.17),(23,-.15),(33,.24),(43,-.04),(56,.46,.046)),
  tip=.33*hz(t,1.73)-.48*flick(t,34,6),
  alert=key(t,(0,.32),(10,.87),(25,.13),(34,.23),(42,.9),(54,.25)),
  head_x=follow,head_y=shift,pitch=angle,boop=boop,pant=.43*hz(t,2.2),
  bell=.28*hz(t,1.8,.4),scarf=.11*hz(t,2.8),smile=.34)
 return rest(POR_BACK),e
def nose_mark(t):
 x,y,z=PORTRAIT
 g,e=portrait_pose(t)
 return contact_point(x-z*(POR_BACK+46),y+z*286,z,g,e,RADIUS,.539)
def ball_at_nose(t):
 tx,ty,boop=nose_mark(min(32.,max(30.,t)))
 if t<30:
  u=t/30
  dy=ty-168
  y=168+dy*u-4*69*u*(1-u)
  return 1356+(tx-1356)*u,y,0.
 if t<=32:return tx,ty,boop
 a=(t-32)/22
 ax,ay=stop_at_cut()
 return lerp(tx,ax,a),lerp(ty,ay,a)-4*201*a*(1-a),boop*(1-smooth(t,32,34.5))

def close_spin(t):
 return -21-1.6*t,.08+.27*sin(t*.054),.19-.003*t
def period_spin(t,x):
 # Match the seam even as the lens cuts wide. The first bounce
 # reverses the lazy backspin, then the roll follows the widening line.
 a,b,p=close_spin(t)
 if t<=60:return a,b,p
 k=smooth(t,60,74)
 sx,_,_=close_spin(60)
 hold=sx+key(t,(60,0,-1.6),(63,-2),(78,11,.75),(95,20,1))
 return hold+1.6*(x-rims(60).x)+max(t-95,0),lerp(b,.28*sin(t*.11),k),lerp(p,.038,k)
def portrait(c,t):
 rr(c,0,0,W,H,0,LILAC)
 x,y,z=PORTRAIT
 g,q=portrait_pose(t)
 actor(c,x-z*(46+POR_BACK),y+z*286,z,g,q,shadow=False)
 xx,yy,s=ball_at_nose(t)
 ball(c,xx,yy,RADIUS,FLAME,*close_spin(t),bounce=s)

# Measured words. The ball reserves its own horizontal space.
@dataclass(frozen=True)
class Rim:
 left:float
 right:float
 base:float
 x:float
 y:float
 radius:float
 distance:float
 go:object
 fetch:object
@memo(256)
def rims(t):
 p=word('Go',78,510,-.04)
 q=word('fetch',78,510,-.04)
 side=key(t,(91,26),(99,23),(109,104,20),(121,594,35),(134,890,4),(146,875),(158,878),
       (192,878),(201,886),(219,878),(227,878))
 left,right,base=layout(969,540,side,p,q,38)
 # Optical compensation for the flanking words. Preserve the final frame.
 tilt=key(t,(96,0),(120,22),(148,48.5),(196,48.5),(222,48.5))
 left+=tilt;right+=tilt
 x=right+q.w+24+32*quick(t,96,116)
 r=key(t,(54,22,-.9),(60,14.4),(69,16),(79,12.6),(94,12.6),(118,23),(151,18.5),(184,19))
 floor=base-1.5
 return Rim(left,right,base,x,floor-r,r,side,p,q)
def stop_at_cut():
 m=rims(60)
 return m.x,m.y-163
def rolling(t,m):
 x=m.x
 floor=m.y+m.radius
 bounce=0
 if t<60:
  a=(t-CUT)/(60-CUT)
  y=lerp(stop_at_cut()[1],m.y,a)-4*a*(1-a)*6
 elif t<75:y=m.y-arc(t,60,75,47)
 elif t<85:y=m.y-arc(t,75,85,11)
 else:y=m.y
 if t>=95:
  y-=arc(t,95,121,37)+arc(t,121,144,14)
  x+=key(t,(95,0),(110,8),(125,43),(143,12),(151,21),(163,20))
 if t>=163:
  x0=rims(182).x+20
  x=key(t,(163,x0),(182,x0+4),(192,x0+7),(207,1462,-18),(225,XR),(240,XR))
  y=key(t,(163,rims(163).y),(182,rims(182).y+3),(197,295,-5.7),
         (206,253),(222,298,5),(227,PIN_TOP+4),(232,PIN_TOP))
 if t>=60:
  bounce=bell(t,60.9,1.12)+.48*bell(t,75.6,1)+.26*bell(t,121.7,1.53)
 return x,y+.138*m.radius*bounce,bounce

Z=.986
BACK=369.
ANCHOR=960-Z*(BACK*.5+14.)
FLOOR=720.
def enter(t):
 # A finite, planted trot starts out of sight behind the opening. The dog
 # decelerates into a four-point stance over the final two steps.
 d=861.
 k=key(t,(90,0),(105,.167,.019),(124,.609,.021),(149,.957,.006),(168,1))
 latch=key(t,(150,0),(171,1),(196,.2),(211,-.4),(230,.0))
 g=reflow(BACK,d,d,k,k).move(-d)
 stop=smooth(t,149,167)
 g=g.ease(rest(BACK,breath=.8*hz(t,1.23),lean=latch*4,lift=key(t,(169,0),(181,31),(196,38),(217,0)),
              crouch=.15*flick(t,189,4)),stop)
 e=Acting(tongue=.64+.13*hz(t,2)-.35*flick(t,190,10),gaze_y=key(t,(110,.1),(150,.55),
           (177,.69),(184,.57),(198,-.57),(206,-.88),(225,-.27)),
          gaze=key(t,(112,1),(185,.94),(212,.21),(228,.48)),
          lid=eye(t,155,216),alert=.27+.55*flick(t,195,9),
          pitch=key(t,(97,-6),(128,.5),(155,3.4),(163,.8),(181,4.2),
                  (195,-12,-1.07),(206,-22),(218,-9),(227,-10)),
          head_y=key(t,(127,0),(149,2),(161,-1),(181,4),(199,-8),(212,-4),(227,0)),
          tail=.63*hz(t,3.12,.18),curl=.61*hz(t,3.12,-.07),tip=.14*hz(t,1.72),
          ear=.14*hz(t,1.89)+.23*flick(t,158,5)+.19*flick(t,213,6),
          bell=.22*hz(t,1.48)+.31*flick(t,158,10),pant=.2*hz(t,2.7))
 return g,e
def liftword(c,t,p,x,base,a,d):
 v=quick(t,a,a+17)
 if v>=1:return
 x+=d*13*leave(t,a,a+16)
 dy=-113*ease(t,a,a+17)
 with cropped(c,x-4,base+p.y0-2,p.w+8,p.y1-p.y0+15):
  p.draw(c,x,base+dy,0,PEN)
def sentence(c,t):
 rr(c,0,0,W,H,0,CREAM)
 m=rims(t)
 pad=32*quick(t,96,116)
 liftword(c,t,m.go,m.left-pad-m.go.w,m.base,196,-1)
 liftword(c,t,m.fetch,m.right+pad,m.base,201,1)
 if t>=102:
  g,e=enter(t)
  with cropped(c,m.left+19,200,max(0,m.right-m.left-38),638):
   actor(c,ANCHOR,FLOOR,Z,g,e,Knit(count=3))
  v=quick(t,102,115)
  w=quick(t,108,124)
  a=1-.59*on(t,139,160,191,217)
  bracket(c,m.left+19,m.right-19,f=quick(t,208,239))
  grip(c,m.left+19,body=v,opacity=a)
  selected=quick(t,226,232)*(1-.6*on(t,231,246,258,271))
  grip(c,m.right-19,body=w,opacity=a,side=-1,selected=selected,hole=1-quick(t,222,226))
 x,y,b=rolling(t,m)
 finish=quick(t,217,232)
 r=lerp(m.radius,11.5,finish)
 ball(c,x,y,r,tint(FLAME,SELECT,finish),*period_spin(t,x),bounce=b,
      seam=1-.87*on(t,57,79,93,112)-finish,texture=0,light=(.72-.36*smooth(t,54,60))*(1-finish))
 if t>226:
  # Open the white ring from within the period after it meets the rail.
  # Its radii are those of the selected grip on the following drawing.
  dot(c,x,y,8*quick(t,226,232),WHITE)
  dot(c,x,y,5.2*selected,SELECT)
def story(c):
 # This is the silent direction board. It is not a timeline export.
 for i,t in enumerate((0,30,68,124,170,205)):
  x=i%3*580+3;y=i//3*328+3
  with move(c,x,y,.3),cropped(c,0,0,W,H):
   if t<CUT:portrait(c,t)
   else:sentence(c,t)
if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'board'
 if arg=='board':
  s,c=dest(1742,658,PEN)
  story(c)
 else:
  s,c=dest(W,H,PEN)
  t=float(arg)
  if t<CUT:portrait(c,t)
  else:sentence(c,t)
 write_snapshot(s,D/f'proof/open-{arg}.png')
 print('contact',nose_mark(30),'period',stop_at_cut(),rims(170).left,rims(170).right)
