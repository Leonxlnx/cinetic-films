"""The open-air run. All times are output positions, all contacts are solved.

Miso continues from the airborne Story pose. His four feet take the same
route as the picture windows, narrowing the base of support in each gap.
Only during suspension is the drawing allowed to adopt the final banner
length and scale. The forepaw already knows where it will be planted.
"""
from clockwork import *
from character import *
from tennis import ball
from brand import *
from dataclasses import dataclass,replace
import linked
import fieldday as hero
from invites import AVATAR,SQUARE,STORY,WIDE
from breakpoints import Rect,centered

START=2004
OLD=2058
PUSH=2067
LAND=2100
TAKE=2160
DROP=2266
BALANCE=2280
TARGET=2298
PARK_Y=733
PX=564.
STRIDE=535.
SMALL=.495
N=1.843
RATE=SMALL*STRIDE*N/(TAKE-LAND)
AT2=PX+RATE*(TAKE-LAND)
FRONT=AT2+STORY.back*SMALL
STOP=12+.5*STRIDE*.221-7
FINAL=hero.ROOT_X-STOP
SPEED=8.2
FRAME_OUT=2235

def rectangle(q,x,w):
 h=w*q.height/q.width
 return Rect(x,PARK_Y-h*q.y,w,h)
FRAME_A={STORY:rectangle(STORY,60,362),SQUARE:rectangle(SQUARE,482,632),
         AVATAR:centered(226,226,1518,331,113),WIDE:rectangle(WIDE,1174,686)}
FRAME_B={STORY:rectangle(STORY,58,326),SQUARE:rectangle(SQUARE,421,622),
         AVATAR:centered(292,292,1226,565,146),WIDE:rectangle(WIDE,1409,455)}
FRAME_C={STORY:rectangle(STORY,75,315),SQUARE:rectangle(SQUARE,442,558),
         AVATAR:centered(348,348,1226,574,174),WIDE:rectangle(WIDE,1452,393)}
FRAME_D={STORY:rectangle(STORY,80,374),SQUARE:rectangle(SQUARE,502,576),
         AVATAR:centered(239,239,1484,314,119.5),WIDE:rectangle(WIDE,1126,714)}
def unified(h=952,g=33):
 b=(h-g*.5)*6/5
 p=(b-g)/2
 w=h*9/16
 x=(W-b-w-g)/2
 y=(H-h)*.5
 return {STORY:Rect(x,y,w,h),WIDE:Rect(x+w+g,y,b,b/3),
         SQUARE:Rect(x+w+g,y+b/3+g,p,p),AVATAR:Rect(x+w+2*g+p,y+b/3+g,p,p,p*.5)}
FRAME_E=unified()
ROUTES=(FRAME_E,FRAME_A,FRAME_B,FRAME_C,FRAME_D)

def stage(t,q,num=0):
 a=linked.OUTPUT[q]
 b=ROUTES[num][q]
 if t<=START:return a
 if t>=PUSH:return b
 if num==0:
  d={AVATAR:17,STORY:4,WIDE:0,SQUARE:9}[q]
  f=quick(t,2009+d,2050+d)
  return Rect(*tween(a.parts(),b.parts(),f))
 d={AVATAR:0,STORY:0,WIDE:2,SQUARE:5}[q]
 if q==AVATAR:
  f=quick(t,2009,2062)
  k=quick(t,2019,2058)
  x=lerp(a.cx,b.cx,k)
  y=lerp(a.cy,b.cy,f)-29*arc(t,2010,2062)
  w=lerp(a.w,b.w,quick(t,2014,2059))
  return centered(w,w,x,y,w*.5)
 if q==STORY:
  f=smooth(t,2012,2060)
  return Rect(*tween(a.parts(),b.parts(),f))
 if q==WIDE:
  x=lerp(a.x,b.x,quick(t,2012,2043))
  w=lerp(a.w,b.w,quick(t,2012,2048))
  y=lerp(a.y,b.y,smooth(t,2025,2061))
  return Rect(x,y,w,w/3)
 # The smaller print slides into its new column before it takes its
 # full size. Its width and height always agree.
 x=lerp(a.x,b.x,smooth(t,2017,2056))
 v=smooth(t,2029,2061)
 w=lerp(a.w,b.w,v)
 y=lerp(a.y,b.y,v)
 return Rect(x,y,w,w)

def gravity(t):
 return lerp(PARK_Y,hero.GROUND,smooth(t,TAKE,DROP-8))

def take_aim(t):
 # A second burst of air through the ears after the running phase.
 lift=smooth(t,TAKE,TAKE+35)
 stretch=on(t,2164,2195,2246,DROP)
 return Acting(
  gaze=key(t,(2070,.94),(2097,.96),(2151,.86),(2179,.98),(2240,.8),(2275,.97)),
  gaze_y=key(t,(2065,-.4),(2086,.31),(2096,.61),(2119,-.56),(2146,.43),
             (2160,.51),(2192,-.63),(2221,-.82),(2254,-.54),(2277,-.6)),
  pitch=key(t,(2065,-6),(2093,2),(2104,4),(2120,-4),(2153,1),(2176,-4.8),
            (2224,-9),(2253,-3),(2266,-6)),
  head_y=key(t,(2073,-2),(2092,1.3),(2101,-.5),(2117,.3),(2161,3.8),(2220,-3.4),(2266,0)),
  tongue=.69+.11*hz(t,1.37),lid=eye(t,2104,2151,2269),
  alert=.4+.27*flick(t,2090,7)+.39*stretch,tip=.23*hz(t,2.1),
  tail=.42*hz(t,2.4,.15)+.15*stretch,curl=.57*hz(t,2.4,-.04),ear=.17*hz(t,2.1)+.26*flick(t,2103,6)+.19*stretch,
  breeze=.65+.22*stretch,bell=.13*hz(t,2.8),pant=.23*hz(t,2.2),scarf=.11*hz(t,1.89),smile=.4)

def entry(t,num=0):
 return linked.easel_pose(t,STORY,stage(t,STORY,num))
def first_flight(t,num):
 x0,y0,z0,g0,e0=entry(t,num)
 if t<=PUSH:return x0,y0,z0,g0,e0
 v=key(t,(PUSH,0),(2083,.406,.037),(LAND,1,RATE/(PX-x0)))
 p=lerp(STORY.motion,1,v)
 x=lerp(x0,PX,v)
 z=lerp(z0,SMALL,smooth(t,PUSH,LAND))
 y=lerp(y0,PARK_Y,v)
 height=lerp(STORY.height*.08/STORY.z,204,quick(t,PUSH,2087))
 g=flight(STORY.back,p,height,STRIDE)
 e=linked.bp.looking(e0,take_aim(t),quick(t,PUSH,2089))
 return x,y,z,g,e

def gallop(t):
 p=(t-LAND)/(TAKE-LAND)*N
 x=PX+RATE*(t-LAND)
 if p<.967:
  g=hurdle(STORY.back,720+p*STRIDE,204,720,STRIDE)
 else:
  g=hurdle(STORY.back,(p-N)*STRIDE,204,720,STRIDE)
 return x,PARK_Y,SMALL,g,take_aim(t)
def open_jump(t):
 v=u(t,TAKE,DROP)
 # Register the front with its future planted wrist. The changing rear
 # distance can be read in the newly inserted red courses throughout.
 end=FINAL+hero.BACK
 front=key(t,(TAKE,FRONT,RATE),(2169,FRONT+35,1.66),(2183,FRONT+46,-.1),
              (2226,end-58,-.38),(2250,end-62,.71),(2259,end-42,3.3),(DROP,end,SPEED))
 z=lerp(SMALL,1,smooth(t,2166,2258))
 back=lerp(STORY.back,hero.BACK,smooth(t,2179,2255))
 x=front-z*back
 y=gravity(t)
 h=186/z
 g=flight(back,v,h,STRIDE)
 return x,y,z,g,take_aim(t)

def landing(t):
 d=t-DROP
 # The far front foot has its last support in the first frame of the
 # landing. All four final contact coordinates are reached independently.
 x,y,z,g,e=hero.wearing(t)
 target=g.move(STOP)
 first=flight(hero.BACK,1,186,STRIDE)
 if t>=TARGET:return x,y,z,g,e
 v=key(d,(0,0,SPEED/STOP),(5,.486,.075),(13,.913,.021),(23,1))
 settle=first.ease(target,v)
 def root(fore,start,r,end):
  def foot(near):
   a=start.near if near else start.far
   b=end.near if near else end.far
   if fore and not near:return b
   delay=6.2 if fore else 14.2 if near else 18.3
   f=u(d,0,delay)
   if f>=1:return b
   # Wrist roll is positive as the toes fold back, then settles first
   # just ahead of the palm touching the ground.
   dx=hermite(f,a.x,b.x,(.4 if fore else 4.2)*delay,0)
   q=a.ease(b,smooth(f))
   return Foot(dx,q.y-arc(f,0,1,(4 if fore else 15)),q.roll,q.bend)
  dy=arc(d,0,11 if fore else 18,18 if fore else 8)-arc(d,12,23,3)
  return Root(r.x,r.y+dy,foot(True),foot(False))
 settled=replace(settle,pelvis=root(False,first.pelvis,settle.pelvis,target.pelvis),
             chest=root(True,first.chest,settle.chest,target.chest),
             arch=settle.arch-8*arc(d,0,10),recoil=settle.recoil+.36*arc(d,0,13),
             flap=settle.flap-.13*d*bell(d,7,3))
 acting=linked.bp.looking(take_aim(t),e,smooth(d,0,12))
 acting=replace(acting,ear=acting.ear+.31*flick(t,2275,5)*(1-smooth(d,13,22)))
 return FINAL,y,z,settled,acting
def player(t,num=0):
 if t<LAND:return first_flight(t,num)
 if t<TAKE:return gallop(t)
 if t<DROP:return open_jump(t)
 return landing(t)

def kind(t):
 return Knit(gap=48,seed=.083*t)
FIRST=2094.
SECOND=2155.
def bounce(t,end,amplitude=1):
 return amplitude*bell(t,end+.77,1.22)
def print_orb(t,num):
 x,y,r=linked.toys(STORY,stage(t,STORY,num),t,player(t,num))
 return x,y,r,0.
def on_nose(t):
 return hero.touch(*player(t),t)
def follow(t,num=0):
 if t<=OLD:return print_orb(t,num)
 b1=(910.,PARK_Y-23.,23.,0.)
 b2=(1488.,PARK_Y-33.,33.,0.)
 if t<FIRST:
  v=linked.airborne(t,OLD,FIRST,print_orb(OLD,num),b1,157)
 elif t<SECOND:
  v=linked.airborne(t,FIRST,SECOND,b1,b2,269)
 elif t<BALANCE:
  xx,yy,_=on_nose(BALANCE)
  v=linked.airborne(t,SECOND,BALANCE,b2,(xx,yy,hero.BALL_SIZE,0.),282)
 else:
  if t<2282.6 or t>2297:
   x,y,b=on_nose(t)
   return x,y,hero.BALL_SIZE,b
  x,y,b=on_nose(2282.6)
  xx,yy,_=on_nose(2297)
  p0=x,y,hero.BALL_SIZE,b
  p1=xx,yy,hero.BALL_SIZE,0.
  return linked.airborne(t,2282.6,2297,p0,p1,22)
 x,y,r,_=v
 b=bounce(t,FIRST,.84)+bounce(t,SECOND)
 return x,y+r*.138*b,r,b

def chase_eye(t,act,num=0):
 # At full stride let him see the next hop a little early, then give
 # the eye back to the balancing pose. Coordinates stay in his turning
 # head, including the ear and chest response during suspension.
 x,y,z,g,e=act
 strength=.76*on(t,2050,2074,2272,2297)
 if strength<=0:return e
 lead=key(t,(2050,0),(2080,2.1),(FIRST,0),(2128,3),(SECOND,0),
           (2176,3.8),(2234,2.3),(BALANCE,0))
 m,n=eyes(g,e)
 aim=(x+z*m,y+z*n)
 u,v=look_at(aim,follow(t+lead,num),motion(g,e).pitch)
 return replace(e,gaze=lerp(e.gaze,u,strength),gaze_y=lerp(e.gaze_y,max(-1.,v-.055),strength))
def contact_shadow(c,t,num=0):
 # The ground belongs to the invitations, even when Miso breaks their
 # edges. Resolve the soft occlusion near contact inside that ground.
 if t<2076 or t>2186:return
 x,y,r,b=follow(t,num)
 level=gravity(t)
 distance=max(0,level-y-r*(1-.138*b))
 factor=exp(-distance/(r*2.35))
 if factor>.006:
  shade(c,x+3,level+1,r*(1.71-.61*factor),r*(.43-.22*factor),hero.HERO.field.trunk,.23*factor)
  if distance<15:shade(c,x+2,level,r*.72,3.8,hero.HERO.field.trunk,.21*(1-distance/15))
def winning_ball(c,t,num=0):
 x,y,r,b=follow(t,num)
 if t<=OLD:
  spin=t*1.43
 elif t<SECOND:
  spin=key(t,(OLD,OLD*1.43,1.43),(FIRST,OLD*1.43+174,7.8),(SECOND,OLD*1.43+530,6.1))
 else:
  # Friction at the second bounce takes out most forward spin. Preserve
  # the direction until nose contact, where the ball rocks back.
  spin=key(t,(SECOND,OLD*1.43+530,1.32),(2221,3550,.94),(BALANCE,351+9*360,.54))
 if t>=BALANCE:spin=hero.spin(t)
 p=smooth(t,OLD,BALANCE)
 tumble=t*.02 if t<=OLD else t*.014 if t>=BALANCE else key(t,(OLD,OLD*.02,.02),(BALANCE,BALANCE*.014+2*tau,.014))
 ball(c,x,y,r,FLAME,spin,tumble,lerp(.038,.13,p),b)
