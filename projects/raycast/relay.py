"""A volley from crop to crop. No hidden animation frames.

The ball uses the supporting cubic of each illustrated nose as its incoming
and outgoing constraint. Three independently timed expressions finish the
catch. The same ball finally occupies the editor's Poppy paint position.
"""
from jump import *
from invites import AVATAR,STORY,SQUARE,WIDE
import garden
from breakpoints import Rect,centered
from controls import ui,emblem,toolface,PRIMARY,CARBON,SELECT
from sweater import Yarn
from dataclasses import dataclass,replace

CUT=1380
PICKUP=1369
ROLL=1255
LAUNCH=1284
HITS=(1380,1437,1493)
CONTACT=2.78
SET=1554
SIZE=32
SAMPLE=25
LAST=1571
# Equal inset on either side of the five swatches, between the link
# divider (739) and the name clip (1299). That also lets the returning
# ball clear the N of North Park on its way down.
AX=823
STEP=98
DOCK_Y=958
SHAPES=(AVATAR,SQUARE,STORY)
STAGE={
 STORY:centered(390.375,694,321,516),
 SQUARE:centered(648,648,930,516),
 AVATAR:centered(476,476,1567,516,238),
}
@dataclass(frozen=True)
class Ink:
 name:str
 chip:int
 field:int
 collar:int
 cloth:Yarn

Poppy=Ink('Poppy',FLAME,0xff5644,RED0,POPPY)
Cobalt=Ink('Cobalt',0x4768e1,0x4561c6,0x365ce3,POOL)
Moss=Ink('Moss',0x43966b,0x41865c,0x1e7558,FERN)
Mango=Ink('Mango',0xffb03d,0xf39439,0xfb9224,Yarn(0xffad43,0xfff0d7,0xa15432,0xfa9338,0xffc15e))
Lavender=Ink('Iris',0xb899ed,0x9c6fde,0x9362d5,Yarn(0xac82e0,0xffefdd,0x624b87,0x986cd3,0xe3b5f6))
FAN=(Poppy,Mango,Moss,Cobalt,Lavender)

@dataclass(frozen=True)
class ColorState:
 base:Ink=Poppy
 change:Ink=None
 factor:float=0.
 @property
 def front(self):return self.change if self.change is not None else self.base
 def tone(self,prop):
  return tint(getattr(self.base,prop),getattr(self.front,prop),self.factor)

def badge_pose(t):
 g,q=jump_logo(t)
 return g,q
def jump_logo(t):
 return art.badge_pose(t)

def expressions(q,t):
 i=SHAPES.index(q)
 h=HITS[i]
 g,e=badge_pose(t)if q==AVATAR else art.outfit(q,t)
 # Distinct catches. The third uses the far edge of the nose to return
 # the ball toward the selected color below.
 impulse=key(t-h,(0,0),(1.43,1),(3.8,0))
 wind=on(t,h-18,h-3,h+6,h+23)
 swing=key(t-h,(-18,0),(-6,2.1),(-1,-1.7),(1.8,2.1),(5,-1.65),(15,0))
 left=on(t,h+4,h+24,1498+i*12,1543+i*8) if q!=STORY else 0
 tail=.36*flick(t,h+4,8)
 low=on(t,1496+i*7,1548+i*5,1570+i*5,1617+i*2)
 # The visible expressions carry the successive actions around the stage.
 tip=(-1.5,-8.7,7.3)[i]
 e=replace(e,boop=impulse,
    pitch=e.pitch+wind*tip+swing-6.7*left+(14 if q==AVATAR else 12)*low,
    gaze=lerp(e.gaze,-.72,max(left,low*(q!=STORY))),
    gaze_y=lerp(e.gaze_y,-.81,wind)*(1-low)+.76*low,
    alert=e.alert+.28*wind+.16*left,lid=max(eye(t,h+3,1569+i*6,1685+i*7,1760-i*5),e.lid*(1-wind)),
    ear=e.ear+.37*flick(t,h+3,7),tongue=max(0,e.tongue-.71*wind),
    tail=e.tail+tail,head_y=e.head_y+1.44*swing-.6*low,
    bell=e.bell+.35*flick(t,h+6,10),breeze=e.breeze+.41*wind,smile=.3)
 return g,e

def place(q,t,slot):
 g,e=expressions(q,t)
 if q==AVATAR:x,y,z=badge_figure(slot.cx,slot.cy,slot.w*.5)
 else:x,y,z=slot.place(q,art.position(q,g))
 return x,y,z,g,e

def muzzle(q,t,slot):
 x,y,z,g,e=place(q,t,slot)
 mu=(.544,.487,.796)[SHAPES.index(q)]
 return contact_point(x,y,z,g,e,SIZE,mu)

@memo(1)
def matched_offset():
 # The exact contact point and the previous shot's full-size dog agree
 # on the very first pitch, even though the body poses are different.
 t=HITS[0]
 x,y,_=muzzle(AVATAR,t,STAGE[AVATAR])
 a,b,_=contact_point(*vault(t),SIZE)
 return a-x,b-y

def slot_at(q,t):
 b=STAGE[q]
 if q==AVATAR:
  x,y=matched_offset()
  v=1-quick(t,1384,1427)
  return replace(b,x=b.x+x*v,y=b.y+y*v)
 if q==SQUARE:
  return replace(b,y=b.y+72*(1-snapin(t,1394,1424,.084,.74)))
 if q==STORY:
  return replace(b,y=b.y+91*(1-snapin(t,1442,1478,.062,.77)))
 return b

def tap(q,t):
 return muzzle(q,t,slot_at(q,t))
@memo(24)
def launch_target(q,t):
 return tap(q,t)

def airborne(t,start,end,p0,p1,h):
 d=u(t,start,end)
 x,y,r=tween(p0[:3],p1[:3],d)
 y-=4*d*(1-d)*h
 return x,y,r,p0[3]*(1-smooth(t,start,start+2.4))+p1[3]*smooth(t,end-2.4,end)
def launch_point(q,t):
 x,y,f=launch_target(q,t)
 return x,y,SIZE,f

def track(t):
 if t<ROLL:return punctuation(t)
 a=HITS[0]
 if t<LAUNCH:
  q=cap()
  source=(q[0],q[1]+step_down(ROLL),q[2],0)
  return airborne(t,ROLL,LAUNCH,source,(1399,716,21,0),53)
 if t<a:
  start=1399,716,21,0
  stop=launch_point(AVATAR,a)
  x,y,r,k=airborne(t,LAUNCH,a,start,stop,344)
  b=.7*bell(t,LAUNCH+.75,1.16)
  return x,y+.138*r*b,r,k+b
 for i,h in enumerate(HITS):
  end=HITS[i+1] if i<2 else SET
  q=SHAPES[i]
  if h<=t<h+CONTACT:
   x,y,k=tap(q,t)
   return x,y,SIZE,k
  if t<end:
   p0=launch_point(q,h+CONTACT)
   p1=launch_point(SHAPES[i+1],end)if i<2 else (AX,DOCK_Y,SAMPLE,0)
   return airborne(t,h+CONTACT,end,p0,p1,(241,253,269)[i])
 return AX,DOCK_Y,SAMPLE,0
def circle_ball(c,t):
 if t>LAST:return
 x,y,r,k=track(t)
 v=quick(t,1255,1294)*(1-quick(t,1549,1566))
 spin=-21+1142*.52+5.7*(1224-1142)
 spin+=key(t,(1254,0),(1284,212,7),(1380,634,3.8),(1385,636,-2),
               (1437,414,-5.5),(1493,133,-5),(1496,127,1.6),(1554,411,6),(1563,432))
 ball(c,x,y,r,spin=spin,tumble=.02*t,bounce=k,seam=v,texture=v,light=.72*v)

def eyes_on_ball(actor_pose,t,q=AVATAR):
 # Each character has its own look-ahead. Project the same moving point
 # into the local head coordinates, including the angle of the chest.
 # Ease back to the authored look at the linked-color control.
 x,y,z,g,e=actor_pose
 i=SHAPES.index(q)
 dt=t-HITS[i]
 lead=key(dt,(-27,3.8-.5*i),(-6,1.3),(0,0),(3,0),(10,2.2+i*.45))
 target=track(t+lead)
 a,b=eyes(g,e)
 aim=(x+a*z,y+b*z)
 u,v=look_at(aim,target,motion(g,e).pitch)
 strength=.81*on(t,1238,1263,1530+i*4,1567+i)
 e=replace(e,gaze=lerp(e.gaze,u,strength),gaze_y=lerp(e.gaze_y,max(-1.,v-.08),strength))
 return x,y,z,g,e

def club_text(c,q,slot,t):
 start=1449 if q==SQUARE else 1511
 if t<=start:return
 # Resolve the entrances inside the same local transform as the exported
 # poster. That keeps the settled strokes on exactly the same samples.
 g1,g2,a,b,_=art.title_points(q)
 with move(c,slot.x,slot.y,slot.w/q.width):
  for i,(g,(x,y,z)) in enumerate(((g1,a),(g2,b))):
   if t<=start+i*7:continue
   p=quick(t,start+i*7,start+22+i*7)
   h=1 if i and q==STORY else -1
   with cropped(c,x-4*z,y-.89*z,8*z,1.24*z):
    g.draw(c,x,y+h*1.1*z*(1-p),.5,PEN)
  v=quick(t,start+11,start+36)
  x,y,z=q.width*.5,q.info*q.height,q.info_size
  if v>0:
   with cropped(c,x-7*z,y-.85*z,14*z,1.8*z):art.event_info(c,q,x,y+1.7*z*(1-v),z)

def view(c,q,t,slot,cloth=None,neck=RED0,petal=None,orb=None,print_type=True,actor_pose=None,avatar_bg=LILAC,
         hide=False,relay_text=True,live=True):
 # Each layout is an independent editor output. The live proof has one
 # ball passing between versions instead of a separate ball in each.
 if hide:return
 if cloth is None:cloth=Knit(gap=48,seed=t*.083)
 x,y,z,g,e=actor_pose or place(q,t,slot)
 e=replace(e,scarf_color=neck)
 if q==AVATAR:
  with mask(c,P().addCircle(slot.cx,slot.cy,slot.w*.5)):
   rr(c,*slot.parts()[:4],0,avatar_bg)
   actor(c,x,y,z,g,e,cloth,shadow=False)
   if orb is not None:
    a,b,r=bp.badge_ball(t,slot)
    ball(c,a,b,r,orb,spin=-21+t*.52,tumble=.02*t)
  return
 p=q.field if petal is None else replace(q.field,petal=petal)
 zz=slot.w/q.width
 local=replace(q,field=p)
 with cropped(c,*slot.parts()):
  with move(c,slot.x,slot.y,zz):art.sky(c,local,t)
  if print_type:
   if relay_text:club_text(c,q,slot,t)
   else:
    with move(c,slot.x,slot.y,zz):
     art.poster_title(c,q,spin=t*1.6,ball_tint=orb or FLAME)
     art.event_info(c,q)
  actor(c,x,y,z,g,e,cloth,shadow_color=p.trunk)
  if orb is not None and q!=WIDE:
   a,b=nose(g,e)
   ball(c,x+(a+7)*z,y+(b-98-8*hz(t,.94))*z,38*z,orb,spin=t*1.43,tumble=.02*t)
  with move(c,slot.x,slot.y,zz):garden.foreground(c,q.width,q.height,q.height*q.y,p,t,q.family)
def window(c,q,t,**kwargs):
 if (q==SQUARE and t<=1391) or (q==STORY and t<=1441):return
 slot=slot_at(q,t)
 if 'actor_pose' not in kwargs:
  kwargs['actor_pose']=eyes_on_ball(place(q,t,slot),t,q)
 if q==AVATAR:
  view(c,q,t,slot,**kwargs)
 elif q==SQUARE:
  j=quick(t,1391,1423)
  if j>0:
   width=slot.w*j
   with cropped(c,slot.right-width,slot.y,width,slot.h):
    view(c,q,t,slot,**kwargs)
 elif q==STORY:
  d=quick(t,1441,1471)
  if d>0:
   with cropped(c,slot.x,slot.y,slot.w,slot.h*d):view(c,q,t,slot,**kwargs)

def choose(c,t,y=DOCK_Y,pick=0,name=None,picked=True,with_face=True,arc_height=0):
 z=1092
 if with_face:toolface(c,960,y,z,108)
 emblem(c,'link',469,y,34,WHITE)
 ui(c,'Linked color',511,y,30,WHITE,a=0,w=550)
 line(c,739,y-19,739,y+19,1.6,WHITE,.26)
 for i,v in enumerate(FAN):
  if i==0 and t<SET:continue
  x=AX+i*STEP
  dot(c,x,y,SAMPLE,v.chip)
 k=AX+STEP*pick
 if picked:
  dot(c,k,y-arc_height,33.2,WHITE,1,3.5)
 name=FAN[round(pick)].name if name is None else name
 if isinstance(name,tuple):
  old,new,v=name
  # Reserve one ink line. The intermediate positions of the
  # traveling ring never commit other colors or spell other names.
  with cropped(c,1299,y-18,166,36):
   ui(c,old,1382,y-42*v,27,WHITE,w=495)
   ui(c,new,1382,y+42*(1-v),27,WHITE,w=495)
 else:ui(c,name,1382,y,27,WHITE,w=495)
def bar_entry(c,t):
 v=quick(t,1515,1553)
 if v>0:choose(c,t,lerp(1182,DOCK_Y,v))
def header(c,t,export=0):
 v=quick(t,1518,1558)
 if v>0:toolkit(c,lerp(-106,68,v),preview=export*0,export=export,solid=0)
def close_up(t):
 # Carry the actual runner through the circular crop instead of
 # repositioning two faces. Interpolate the skeleton and local muscles
 # with a rigid optical change. Compensate with the measured support
 # of the nose, where the ball and the viewer are both arriving.
 if t<=PICKUP:return vault(t)
 if t>=CUT:return place(AVATAR,t,slot_at(AVATAR,t))
 old=vault(t)
 new=place(AVATAR,t,slot_at(AVATAR,t))
 go=smooth(t,PICKUP,CUT)
 z=old[2]*(new[2]/old[2])**go
 g=old[3].ease(new[3],go)
 e=Acting(**{k:lerp(getattr(old[4],k),getattr(new[4],k),go)
             for k in Acting.__dataclass_fields__ if k!='scarf_color'})
 a=contact_point(*old,SIZE)
 b=contact_point(*new,SIZE,.544)
 x,y,_=tween(a,b,go)
 dx,dy,_=contact_point(0,0,z,g,e,SIZE,lerp(.548,.544,go))
 return x-dx,y-dy,z,g,e

def iris_bounds(t):
 # On landing the complete figure fits inside the counter. Only then
 # does that exact edge become the live crop. Follow the face as the
 # circle settles to its destination. No detached occluding mattes.
 g=slogan().one(21)
 s=slot_at(AVATAR,HITS[0])
 w=1365,559,388
 if t<1366:
  return (lerp(g.cx,w[0],quick(t,1350,1366)),
          lerp(g.cy+128,w[1],smooth(t,1349,1366)),
          lerp(14,w[2],smooth(t,1347,1366)))
 return tween(w,(s.cx,s.cy,s.w*.5),smooth(t,1366,CUT))

def through(c,t):
 cx,cy,r=iris_bounds(t)
 x,y,z,g,e=eyes_on_ball(close_up(t),t)
 with mask(c,P().addCircle(cx,cy,r)),move(c,x,y,z):
  if t<1376:shadows(c,g,strength=1-smooth(t,1372,1376))
  draw(c,g,e,Knit(gap=48,seed=t*.083),shadow=False)

def curtain(c,t,variant=0):
 if not variant:return
 if variant>=2:
  if t<1336:return
  g=slogan().one(21)
  s=slot_at(AVATAR,HITS[0])
  x=lerp(g.cx,s.cx,quick(t,1350,CUT))
  y=lerp(g.cy+128,s.cy,quick(t,1349,CUT))
  r=lerp(14,s.w*.5,quick(t,1347,CUT))
  if variant==3:x,y,r=iris_bounds(t)
  shape(c,aperture(21,x,y,r,smooth(t,1347,1355)),LILAC,quick(t,1336,1343))
  return
 if t<1342:return
 # Alternate handoff. The final round counter of "illustration"
 # develops into the next picture. The regular cut omits this layer.
 g=slogan().one(21)
 s=slot_at(AVATAR,HITS[0])
 p=quick(t,1346,CUT)
 x,y,r=tween((g.cx,g.cy+128,14),(s.cx,s.cy,s.w*.5),p)
 dot(c,x,y,r,LILAC,smooth(t,1346,1355))
def passage(c,t,variant=0):
 if t<CUT:
  if t<1225:leap(c,t)
  elif not variant:leap(c,t,False)
  else:
   rr(c,0,0,W,H,0,CREAM)
   claim(c,t,variant>=2)
   curtain(c,t,variant)
   if variant==3 and t>=1366:through(c,t)
   else:actor(c,*eyes_on_ball(vault(t),t),Knit(gap=48,seed=t*.083))
 else:
  rr(c,0,0,W,H,0,tint(CREAM,bp.BACKGROUND,smooth(t,1384,1421)))
  for q in SHAPES:window(c,q,t)
  header(c,t)
  bar_entry(c,t)
 if t>=1225:circle_ball(c,t)

if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'board'
 if arg=='board':
  s,c=dest(1539,869,PEN)
  for i,t in enumerate((1320,1380,1437,1493)):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):passage(c,t)
 elif arg=='join':
  s,c=dest(1539,869,PEN)
  for i,(t,take)in enumerate(((1368,0),(1368,1),(1375,1),(1382,0))):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):passage(c,t,take)
 else:
  s,c=dest(W,H,CREAM)
  passage(c,float(arg),len(sys.argv)>2)
 print('noses',*(track(t)for t in HITS),'matching offset',matched_offset())
 write_snapshot(s,D/f'proof/relay-{arg}.png')
