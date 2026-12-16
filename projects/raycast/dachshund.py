"""Miso · an original responsive dachshund for Sunday Fetch.

The paws have separate stance and suspension phases. Front and rear joints
bend in opposite directions and solve against the same floor. The shoulders,
head, ears, tags and tail are separate bodies. More room in the layout adds
space between the shoulders without scaling Miso's head, fur, or paws.
"""
from paint import *
from dataclasses import dataclass
PITCH=0x20202a
DARK=0x191a22
EAR=0x35323b
FUR=0xbf6737
LATTE=0xf29a55
FACE=0xe88e50
MALT=0xb65d32
SHADE=0x321f20
LEAF=0x496132
MILK=0xfff8e9
YARN=0xfbf0d8
RED0=0xf54837
RED1=0xaf2530
BLUE0=0x334ba9
BLUE1=0x253889
GOLD=0xf5b753
@dataclass
class Pose:
 phase:float=0.
 run:float=0.
 head:float=0.
 pitch:float=0.
 wag:float=.15
 swing:float=0.
 blink:float=0.
 gaze:float=1.
 gaze_y:float=0.
 breath:float=0.
 tongue:float=0.
 crouch:float=0.
 lift:float=0.
 ear:float=0.
 surprise:float=0.
 scarf:float=0.
 clothes:int=2
def polar(a,r):
 a=radians(a)
 return (r*cos(a),r*sin(a))
def texture(c,pts,k,w=2,o=.64):
 for x,y,a in pts:
  line(c,x,y,x+a,y-2.7,w,k,o)
def wag(c,x,y,q):
 sw=q.wag
 with move(c,x,y,1,7*sw):
  dx=sw*18
  p=shape(c,[(-12,10),(-61-3*sw,4,-117,-27,-134+dx,-85-17*sw),
      (-138+dx,-107-17*sw,-125+dx,-113-17*sw,-119+dx,-94-17*sw),
      (-105+dx,-54,-78,-26,-19,-25),(12,-23,9,10,-12,10)],PITCH)
  with mask(c,p):
   shape(c,[(-154,-110),(-111,-115),(-93,-62),(-107,-67,-116,-60,-121,-56),(-153,-49)],LATTE)
  shape(c,[(-121+dx,-78-16*sw),(-107+dx,-45,-89,-28,-58,-19)],0x706264,.43,2)
def paws(c,x,y,front,near,q):
 # Foot follows a flat stance on ground, then a short rounded return arc.
 # Foreleg and diagonal hindleg alternate at a trot.
 ph=(q.phase+(.5 if near==front else 0)+(.045 if front else 0))%1
 v=q.run
 contact=.54-.09*v
 span=83
 if ph<contact:
  slide=1-2*ph/contact
  lift=0
  curl=0
 else:
  z=(ph-contact)/(1-contact)
  slide=-cos(z*pi)
  lift=(sin(z*pi))**1.4
  curl=sin(z*pi)*cos(z*pi)*32
 X=x+(2 if near else 32)+(span*slide-(0 if near else 17))*v
 if not front:X-=16
 Y=-18-lift*(28+6*v)*v-q.lift
 # Align the elbow against the animated torso while locking the paw.
 ax=x+(12 if front else -7)
 ay=y+25
 dx=X-ax;dy=Y-ay
 d=max(1,hypot(dx,dy));tx=dx/d;ty=dy/d
 bend=1 if front else -1
 dist=max(0,58*58-(d*.50)**2)**.5
 bx=ax+dx*.5-ty*dist*bend
 by=ay+dy*.5+tx*dist*bend
 dark=PITCH if near else 0x14141b
 tan=LATTE if near else MALT
 shape(c,[(ax,ay),(bx,by),(X,Y)],dark,1,32)
 line(c,ax,ay,bx,by,40,dark)
 # Tight, continuous curve from hock to wrist.
 shape(c,[(ax,ay-16),(ax+18,ay,bx+14,by,X+12,Y),(X-13,Y),
         (bx-17,by,ax-22,ay-4,ax,ay-16)],dark)
 with move(c,X,Y,1,-v*curl+v*lift*5):
  shape(c,[(-16,-5),(-13,-12,-6,-15,2,-11),(9,-8,9,-5,18,-5),
      (35,-5,36,13,28,16),(22,18,4,18,-5,17),(-15,16,-18,8,-16,-5)],tan)
  if near:
   shape(c,[(23,14),(24,9,21,5,18,4)],MALT,.85,2.2)
   shape(c,[(14,15),(15,11,13,7,9,6)],MALT,.85,2.2)
def jumper(c,L,y0,y1,q):
 # Fixed-pitch bands remain attached to the chest as the sweater grows.
 pal=[
   (0x263345,0x354460,0x111623),
   (0x294cb5,0xf6e8cd,0x26367f),
   (0xec5145,0xf8ebd3,0xba362d),
   (0xf9eac7,0x294cb5,0xd4ba96),
 ][q.clothes]
 cloth,band,under=pal
 sag=7+q.crouch*6
 top0=y0-79;top1=y1-79
 end=L-25
 def top(x):
  v=sat((x-19)/max(1,end-19))
  return lerp(top0,top1,v)+sin(pi*v)*sag
 def bottom(x):
  v=sat((x-19)/max(1,end-19))
  return lerp(y0+71,y1+76,v)-sin(pi*v)*5
 cm=shape(c,[(24,top0),(L*.38,top0+sag*1.35,L*.67,top1+sag*1.35,end,top1),
       (end-18,y1-41,end-9,y1+28,end+16,y1+76),
       (L*.70,y1+78,L*.27,y0+56,30,y0+71),(6,y0+19,7,y0-49,24,top0)],cloth)
 with mask(c,cm):
  if q.clothes:
   for j in range(max(1,ceil(end/66)+1)):
    x=end-47-66*j
    w=13.5
    a=top(x)-3;b=bottom(x)+5
    k=-11+1.6*sin(j*pi/8+q.phase*tau)*q.run
    pt=[(x,a),(x+k,a+42,x+k,b-56,x+7,b),(x+w+7,b),
       (x+k+w,b-56,x+k+w,a+42,x+w,a)]
    shape(c,pt,band)
  rr(c,-18,y0-104,L+40,212,0,grad(0,y0-86,0,y0+80,[(WHITE,.09),(WHITE,0),(under,0),(under,.23)],[0,.14,.67,1]))
 for x,yt,yb in [(19,top0,bottom(22)),(end,top1,bottom(end))]:
  shape(c,[(x,yt+2),(x-16,yt+46,x-10,yb-39,x+9,yb-2)],cloth,1,20)
  for j in range(16):
   v=(j+.55)/16
   X=x+v*9-10*sin(pi*v)
   Y=lerp(yt+1,yb-1,v)
   line(c,X-8,Y,X+6,Y-1.6,2.3,under,.8)
  shape(c,[(x-10,yt+2),(x-25,yt+48,x-21,yb-39,x-1,yb-1)],under,.66,1.9)
def scarf(c,x,y,q):
 # Knot sits behind the near ear, above the sweater.
 L=99+22*q.scarf
 with move(c,x,y,1,-5+6*q.swing+q.scarf*11):
  shape(c,[(0,1),(-23,-19,-59,-21,-L,-6-q.scarf*25),
      (-84,6,-73,17,-72,23),(-51,12,-26,20,0,8)],RED1)
  shape(c,[(3,4),(-16,21,-45,15,-79,42-q.scarf*11),
      (-57,45,-49,48,-46,56),(-30,42,-15,36,4,6)],RED0)
  ellipse(c,4,0,22,17,RED0)
  line(c,-7,7,-24,22,2.4,RED1,.75)
def tag(c,x,y,q):
 with move(c,x,y,1,-9+q.swing*20+q.scarf*19):
  ellipse(c,0,7,7,12,PITCH,1,3)
  dot(c,0,31,16,0xba6227)
  dot(c,1.5,30,15,GOLD)
  dot(c,2,30,10.5,0xc9742f,.66,1.5)
  dot(c,3,21,2.5,DARK)
  shape(c,[(-5,31),(-4,26,-2,26,0,27)],0xffdda1,1,2.6)
def face(c,q,stamp=False):
 # Local origin at the back of the muzzle. Visible eye is independent of head angle.
 yaw=-4+q.gaze*2
 with move(c,0,0,1,yaw):
  shape(c,svg('M-42 -68 C14 -103 57 -68 72 -39 Q77 -27 111 -26 L153 -26 C179 -25 175 9 144 25 C118 40 77 41 45 39 C20 37 25 72 -5 76 L-69 49 Z'),PITCH)
  # Mouth, chin and tongue move underneath the upper jaw.
  with move(c,36,17,1,9*q.tongue):
   shape(c,svg('M-6 2 C12 9 72 22 107 3 Q106 32 64 34 L13 32 Q-3 27 -6 2Z'),FACE)
   shape(c,[(3,0),(58,17,107,0),(108,20,67,20),(22,22,3,0)],DARK)
   if q.tongue>.01:
    with move(c,65,21,1,-10,zy=q.tongue):
     shape(c,[(0,-9),(30,-10),(26,16,30,47,10,46),(-11,44,-2,17,0,-9)],0xfd6e70)
     line(c,12,8,11,23,2,0xd54953)
  shape(c,svg('M9 10 C22 5 31 -15 57 -18 C77 -19 106 -24 141 -23 Q171 -25 165 -6 C160 18 143 29 107 32 C65 36 38 29 23 31 Q5 33 9 10Z'),LATTE)
  shape(c,svg('M61 20 Q73 37 107 32'),DARK,1,3.8)
  shape(c,svg('M58 25 Q55 18 65 15'),DARK,1,3)
  # Brow, white and pupil.
  with move(c,38,-30,1,0,zy=1+.09*q.surprise):
   if q.blink<.9:
    with move(c,0,0,1,zy=max(.06,1-q.blink)):
     ellipse(c,0,0,17,21,MILK)
     with mask(c,P().addOval(R(-17,-21,34,42))):
      px=1+4*q.gaze
      py=1+6*q.gaze_y
      ellipse(c,px,py,10.8,14,DARK)
      dot(c,px+3,py-6,3.3,WHITE)
   else:shape(c,[(-12,3),(0,9,12,3)],MILK,1,3.6)
   with move(c,-6,-29-7*q.surprise,1,-6-12*q.gaze_y):
    shape(c,[(-14,-1),(-9,-7,12,-7,10,1),(8,7,-9,5,-12,6),(-16,6,-17,2,-14,-1)],LATTE)
  # Nose has an independent squash in the contact shot.
  with move(c,156,-18,1,5):
   shape(c,svg('M-21 -10 C-19 -19 23 -21 22 -6 C21 11 6 22 1 21 C-5 20 -24 1 -21 -10Z'),DARK)
   shape(c,[(-10,-10),(-4,-13,7,-12)],0x7d7480,.74,3.5)
  for a,b in [(94,3),(103,-6),(115,3)]:dot(c,a,b,2.8,MALT)
  # Long, soft ear. Its lag is independent of the head and ribcage.
  with move(c,-29,-48,1,7*q.swing+23*q.ear+3*q.breath):
   shape(c,svg('M-9 -14 C-27 -12 -32 2 -47 23 C-60 40 -79 62 -74 82 C-70 107 -42 117 -19 101 C5 84 16 21 9 2 Q5 -11 -9 -14Z'),DARK,.62)
   shape(c,svg('M-15 -19 C-34 -11 -34 0 -49 21 C-67 47 -88 59 -80 82 C-75 102 -53 111 -32 101 C-6 87 7 28 4 2 Q0 -23 -15 -19Z'),EAR)
   shape(c,[(-15,-12),(-40,3,-37,31,-68,58)],0x554955,.7,3)
   texture(c,[(-58,87,6),(-50,91,5),(-45,84,7),(-61,74,7)],0x72626b,2.1,.55)
def render(c,x,y,w,z,q,shade=True):
 # s = pixel height factor. Keep enough room for both pairs of paws at smaller widths.
 z=min(z,w/494.)
 L=w/z-358
 with move(c,x+143*z,y,z):
  a=q.phase*tau
  y0=-144+sin(2*a+.5)*5*q.run+7*q.crouch+3*q.breath-q.lift
  y1=-146+sin(2*a-.52)*7*q.run+15*q.crouch+3*q.breath-q.lift
  if shade:
   ellipse(c,L*.49,5,L*.5+84,10,0x673e27,.075)
   for X in (10,L+4):ellipse(c,X,3,71,7.5,0x673e27,.103)
  wag(c,-56,y0-32,q)
  paws(c,-11,y0,False,False,q)
  paws(c,L+6,y1,True,False,q)
  with move(c,0,y0):
   shape(c,svg('M69 -71 C41 -76 24 -81 -7 -79 C-47 -78 -81 -49 -81 -12 Q-80 46 -53 58 Q-12 75 55 61 Z'),PITCH)
   shape(c,svg('M-75 24 C-70 31 -68 44 -55 46 Q-41 47 -43 34 Q-43 26 -49 22 Q-58 15 -52 7 Q-47 1 -55 -8 Q-68 -19 -75 -5 Q-80 8 -75 24Z'),FACE)
   texture(c,[(-47,-41,5),(-37,-34,5),(-54,-31,5),(-30,-44,7)],0x4d464e)
  with move(c,L,y1):
   shape(c,svg('M-51 -72 C-14 -73 -7 -101 1 -146 L98 -129 C89 -72 82 -16 73 4 Q67 68 14 69 L-52 72 Z'),PITCH)
   shape(c,svg('M93 -118 Q87 -80 81 -53 C81 -25 78 -7 73 7 Q59 50 42 46 Q28 13 40 -28 L45 -91 Z'),LATTE)
  paws(c,-16,y0,False,True,q)
  paws(c,L+9,y1,True,True,q)
  jumper(c,L,y0,y1,q)
  with move(c,L,y1):
   scarf(c,-7,-96,q)
   shape(c,svg('M-17 -111 C8 -88 53 -78 89 -83 L84 -54 Q18 -46 -23 -82 Z'),RED1)
   shape(c,svg('M-15 -111 C9 -88 53 -81 89 -83 L86 -56 Q17 -49 -23 -87 Z'),RED0)
   line(c,44,-68,62,-67,3,0xff7964)
   tag(c,68,-55,q)
   with move(c,46,-140+q.head+4*q.breath,1,q.pitch):
    face(c,q)
def stamp(c,x,y,side,pose=None):
 q=pose if pose is not None else Pose(gaze=.75,surprise=.35)
 with move(c,x,y,side/260):
  with cropped(c,-130,-130,260,260,65):
   rr(c,-130,-130,260,260,0,0xf7a64b)
   with move(c,-59,13,1.16,-11):
    shape(c,[(-66,5),(21,9),(16,118),(-88,118)],PITCH)
    shape(c,[(-72,38),(33,68),(23,98),(-77,68)],RED0)
    face(c,q)
if __name__=='__main__':
 s,c=dest(1920,1080,0xffedcc)
 render(c,258,452,1400,1.04,Pose(.72,.76,0,-4,.64,.22,0,.8,.2,.08,.54,0,0,.36,.25,.3,1))
 render(c,114,948,702,.88,Pose(clothes=0,head=5))
 render(c,1063,948,702,.88,Pose(clothes=2,head=-4,pitch=-9,surprise=.85,tongue=.7))
 stamp(c,109,144,112)
 write_snapshot(s,D/'proof/miso.png')
