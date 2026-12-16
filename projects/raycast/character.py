"""Miso. Original articulated illustration for the Sunday Fetch identity.

Body parts are vector drawings in local units. Use puppetry.py for contact
and locomotion. Use Acting for the gaze, expression and follow-through. No
raster puppet, flattened key pose or image deformation is used.
"""
from paint import *
from dataclasses import dataclass,replace
from puppetry import Body,Root,Foot,Joint,joint,rest,race,reflow,flight,hurdle,LEFT,RIGHT,BUST,MIN_BACK,rot,add,sub,four
from puppetry import PAW_PATH,toe_profile
from sweater import Knit,POPPY,POOL,PEACH,FERN,coat,space,stripes
from brand import CREAM,CLOUD,PEN,FLAME
from flag import layout as tail_paths

PITCH=0x20202a
DARK=0x181821
EAR=0x36333c
LIGHT=0x594e56
NIGHT=0x14141b
FUR=0xbf6737
LATTE=0xf59a55
FACE=0xec8d4c
MALT=0xb65d32
SHADE=0x663827
MILK=0xfff8e9
YARN=0xfbf0d8
RED0=0xf54435
RED1=0xaf2530
GOLD=0xf5b753

@dataclass(frozen=True)
class Acting:
 gaze:float=.93
 gaze_y:float=0.
 lid:float=0.
 alert:float=0.
 tongue:float=.58
 pant:float=0.
 pitch:float=0.
 head_x:float=0.
 head_y:float=0.
 ear:float=0.
 tip:float=0.
 tail:float=0.
 curl:float=0.
 scarf:float=0.
 bell:float=0.
 boop:float=0.
 breeze:float=0.
 smile:float=0.
 scarf_color:int=RED0

def motion(body,q):
 return replace(q,
  pitch=q.pitch+.43*body.angle+body.recoil*1.65-1.6*body.air,
  head_y=q.head_y+body.lead*2.4+3.4*body.drive-6*body.air,
  head_x=q.head_x+11*body.drive+2*body.recoil,
  ear=q.ear+.91*body.flap+.14*body.recoil,
  tip=q.tip+.46*body.lead+.32*body.recoil,
  tail=q.tail+.16*body.recoil+.38*body.air,
  curl=q.curl-.38*body.lead-.33*body.drive,
  scarf=q.scarf+.42*body.recoil+.61*body.drive,
  bell=q.bell+.45*body.lead+.32*body.recoil+.46*body.drive,
  pant=q.pant+.54*body.lead-.12*body.recoil)

def fleck(c,pts,k=LIGHT,w=2,o=.64):
 for x,y,a in pts:
  line(c,x,y,x+a,y-2.7,w,k,o)
def head_anchor(g,q):
 return g.chest.x+46+q.head_x,g.chest.y-140+q.head_y
def nose_fn(q):
 return 156-2*q.boop,-18+3.4*q.boop
def nose(g,e):
 q=motion(g,e)
 return add(head_anchor(g,q),rot(nose_fn(q),radians(q.pitch)))
def contact_point(x,y,z,g,e,r,at=.548):
 # Match the exact upper cubic of the nose below, including its nonuniform
 # squash. A compressed tennis ball is an ellipse; its vector of support
 # for this normal differs from its radius along the normal.
 q=motion(g,e)
 m,n=nose(g,e)
 s=1-at
 def segment(a,b,c,d):
  return s*s*s*a+3*s*s*at*b+3*s*at*at*c+at**3*d,3*s*s*(b-a)+6*s*at*(c-b)+3*at*at*(d-c)
 a,da=segment(-21,-19,23,22)
 b,db=segment(-10,-19,-21,-6)
 sx=1+.043*q.boop
 sy=1-.18*q.boop
 angle=radians(5+q.pitch)
 ox,oy=rot((a*sx,b*sy),angle)
 nx,ny=rot((db*sy,-da*sx),angle)
 ry=1-.138*q.boop
 rx=1/sqrt(ry)
 unit=r/hypot(rx*nx,ry*ny)
 return x+z*(m+ox)+rx*rx*nx*unit,y+z*(n+oy)+ry*ry*ny*unit,q.boop
def eyes(g,e):
 q=motion(g,e)
 return add(head_anchor(g,q),rot((38,-30),radians(q.pitch)))

def face(c,q):
 # Anchor behind the eye, on the crown-side of the cheek.
 skull=shape(c,svg('M-42 -68 C14 -103 57 -68 72 -39 Q77 -27 111 -26 L153 -26 C179 -25 175 9 144 25 C118 40 77 41 45 39 C20 37 25 72 -5 76 L-69 49 Q-69 -52 -42 -68Z'),PITCH)
 # Throat, chin and lower lip rotate around the jaw, independently of the tongue.
 t=sat(q.tongue)
 shape(c,[(31,16),(68,36,116,25,142,19),(141,42+17*t,121,52+14*t,91,51+13*t),
    (70,51+8*t,52,49+5*t,46,46+2*t),(36,41,31,28,31,16)],FACE)
 shape(c,[(61,19),(84,29,116,24,142,19),(145,36+14*t,114,42+11*t,92,37+10*t),
          (79,34+9*t,68,31,61,19)],DARK)
 if t>.005:
  # The root remains behind the cheek. A pendulum at the root deflects
  # the tip in the opposite direction from the head on the run.
  # Tuck the round end *behind* the upper lip. Retraction must not
  # flatten a full-width tongue into a floating coral hairline.
  rise=max(.42,t)
  with move(c,100,33-68*(rise-t),1,-3+8*q.pant+6*q.breeze,zy=rise):
   d=6.7*q.pant+4*q.breeze
   shape(c,[(0,-10),(30,-10),(26,21,30-d,53,10-d,52),(-11-d,50,-2,17,0,-10)],0xfc6b70)
   shape(c,[(12,13),(12,23,11-.36*d,28)],0xd54953,1,1.9)
 shape(c,svg('M9 10 C22 5 31 -15 57 -18 C77 -19 106 -24 141 -23 Q171 -25 165 -6 C160 18 143 29 107 32 C65 36 38 29 23 31 Q5 33 9 10Z'),LATTE)
 shape(c,[(61,20-1.9*q.smile),(69,29,84,34,101,33),(92,39+2*t,69,34,61,20)],DARK)
 shape(c,[(61,20-1.9*q.smile),(74,35,95,35,104,32.7)],DARK,1,3.7)
 shape(c,[(58,25-2*q.smile),(55,18-2*q.smile,65,15-2*q.smile)],DARK,1,3)
 # An eyelid is a mask moving across a full pupil. Keep the iris round.
 open_eye=sat(1-q.lid)
 xeye=38;yeye=-30
 with move(c,xeye,yeye,1,0,zy=1+.09*q.alert):
  if open_eye>.025:
   # Ellipse height shrinks. The unscaled iris is occluded.
   hh=21*(open_eye**.91)
   oy=(1-open_eye)*3
   g=P().addOval(R(-17,oy-hh,34,hh*2))
   shape(c,g,MILK)
   with mask(c,g):
    px=1+4.8*q.gaze
    py=1+6.6*q.gaze_y
    ellipse(c,px,py,10.8,14,DARK)
    dot(c,px+3,py-6,3.3,WHITE)
  if open_eye<.27:
   shape(c,[(-12,3),(0,9,12,3)],MILK,1-smooth(open_eye,.04,.27),3.7)
  with move(c,-6,-29-7*q.alert+4*q.lid,1,-6-12*q.gaze_y+5*q.lid):
   shape(c,[(-14,-1),(-9,-7,12,-7,10,1),(8,7,-9,5,-12,6),(-16,6,-17,2,-14,-1)],LATTE)
 # Nose squash is isolated to the moment of contact.
 with move(c,*nose_fn(q),1+.043*q.boop,5,zy=1-.18*q.boop):
  shape(c,svg('M-21 -10 C-19 -19 23 -21 22 -6 C21 11 6 22 1 21 C-5 20 -24 1 -21 -10Z'),DARK)
  shape(c,[(-10,-10),(-4,-13,7,-12)],0x807682,.74,3.5)
 for a,b in [(94,3),(103,-6),(115,3)]:dot(c,a,b,2.8,MALT)
 # The ear has a soft tip. Its two pivot coordinates differ from the
 # head and the helix, so that a turn does not look like a rigid plate.
 d=-11*q.tip
 cut=[(-15,-19),(-34,-11,-34,0,-49,21),(-67,47,-88+d,59,-80+d,82),
      (-75+d,102,-53+d,111,-32+d,101),(-6+d,87,7,28,4,2),(0,-23,-15,-19)]
 with mask(c,skull),move(c,-23,-46,1,29*q.ear):
  shape(c,cut,DARK,.61)
 with move(c,-29,-48,1,29*q.ear):
  shape(c,cut,EAR)
  shape(c,[(-15,-12),(-40,3,-37,31,-68+.4*d,58)],LIGHT,.73,3)
  with move(c,d):fleck(c,[(-58,87,6),(-50,91,5),(-45,84,7),(-61,74,7)],0x766871,2.1,.55)

def soft_tail(c,g,q):
 h=g.pelvis
 root,overlap,end,p=tail_paths(q.tail,q.curl)
 with move(c,h.x-54,h.y-31,1,.4*g.angle):
  shape(c,root,PITCH)
  shape(c,overlap,LATTE)
  dot(c,*end,7.7,LATTE)
  shape(c,[p[0],(*p[1],*p[2],*p[3])],0x7d6760,.54,1.9)
def scarves(c,x,y,q):
 L=98+21*q.scarf
 d=4*q.scarf+3*q.breeze
 k=q.scarf_color
 shadow=tint(k,0x561833,.46)
 with move(c,x,y,1,-5+5*q.bell+q.scarf*11):
  shape(c,[(0,1),(-23,-19,-59,-21,-L,-6-d*4),
      (-84,6,-73,17,-72,23),(-51,12,-26,20,0,8)],shadow)
  shape(c,[(3,4),(-16,21,-45,15,-79,42-q.scarf*11),
      (-57,45,-49,48,-46,56),(-30,42,-15,36,4,6)],k)
  ellipse(c,4,0,21,16,k)
  line(c,-7,7,-24,22,2.4,shadow,.75)
def tag(c,x,y,q):
 with move(c,x,y,1,-9+q.bell*22+q.scarf*7):
  ellipse(c,0,7,7,12,PITCH,1,3)
  dot(c,0,31,16,0xba6227)
  dot(c,1.5,30,15,GOLD)
  dot(c,2,30,10.5,0xc9742f,.66,1.5)
  dot(c,3,21,2.5,DARK)
  shape(c,[(-5,31),(-4,26,-2,26,0,27)],0xffdda1,1,2.6)
def pelvis(c,g):
 h=g.pelvis
 with move(c,h.x,h.y,1,.58*g.angle):
  shape(c,svg('M69 -71 C41 -76 24 -81 -7 -79 C-47 -78 -81 -49 -81 -12 Q-80 46 -53 58 Q-12 75 55 61 Z'),PITCH)
  shape(c,svg('M-75 24 C-70 31 -68 44 -55 46 Q-41 47 -43 34 Q-43 26 -49 22 Q-58 15 -52 7 Q-47 1 -55 -8 Q-68 -19 -75 -5 Q-80 8 -75 24Z'),FACE)
  fleck(c,[(-47,-41,5),(-37,-34,5),(-54,-31,5),(-30,-44,7)],0x534b54)
def chest(c,g,q):
 r=g.chest
 dx=q.head_x;dy=q.head_y
 with move(c,r.x,r.y):
  # Keep the throat attached during a hard turn or downward glance.
  shape(c,[(-59,-73),(-25,-76,-9+dx,-115+dy,-5+dx,-151+dy),
    (97+dx,-131+dy),(89,-72,82,-16,73,4),(67,68,14,69),(-60,72)],PITCH)
  shape(c,[(93+dx,-118+dy),(87,-80,81,-53),(81,-25,78,-7,73,7),
    (59,50,42,46),(28,13,40,-28),(45,-91)],LATTE)
def collar(c,g,q):
 r=g.chest
 with move(c,r.x,r.y,1,.11*g.angle):
  scarves(c,-7,-96,q)
  k=q.scarf_color
  shade=tint(k,0x45182d,.5)
  shape(c,svg('M-17 -111 C8 -88 53 -78 89 -83 L84 -54 Q18 -46 -23 -82 Z'),shade)
  shape(c,svg('M-15 -111 C9 -88 53 -81 89 -83 L86 -56 Q17 -49 -23 -87 Z'),k)
  line(c,44,-68,62,-67,3,tint(k,0xffddb5,.42))
  tag(c,68,-55,q)

@memo(384)
def flesh(points):
 # Join tapered capsules as a common silhouette. The outline winding also
 # protects thin inner elbows in the folded phase, with no angular mitres.
 # Round the inner bend before offsetting the rails. Endpoints remain
 # exact so the planted contact patch and wrist do not move.
 arcs=[points[0]]
 for j in range(1,len(points)-1):
  a,r=points[j-1];b,s=points[j];d,t=points[j+1]
  arcs.extend(((four(a,b,.79),lerp(r,s,.8)),(four(b,four(a,d,.5),.09),s),(four(b,d,.235),lerp(s,t,.235))))
 arcs.append(points[-1])
 points=arcs
 p=P()
 for i,(a,r) in enumerate(points):
  p.addCircle(a[0],a[1],r)
  if i==0:continue
  b,s=points[i-1]
  hx=a[0]-b[0];hy=a[1]-b[1]
  h=max(.01,hypot(hx,hy))
  nx=-hy/h;ny=hx/h
  p.moveTo(b[0]+nx*s,b[1]+ny*s)
  p.lineTo(b[0]-nx*s,b[1]-ny*s)
  p.lineTo(a[0]-nx*r,a[1]-ny*r)
  p.lineTo(a[0]+nx*r,a[1]+ny*r)
  p.close()
 return p
def arm(c,f,near,j,short=False):
 k=PITCH if near else NIGHT
 a,b,h,d=j.shoulder,j.elbow,j.wrist,j.ankle
 if f:
  pts=((a,24),(b,19),(h,14.2),(d,12.5))
 else:
  pts=((a,32),(b,23),(h,15.8),(d,13))
 shape(c,flesh(pts[1:]if short else pts),k)
def paw(c,j,near):
 with move(c,*j.ankle,1,j.roll):
  k=LATTE if near else MALT
  shape(c,PAW_PATH,k,close=True)
  if near:
   shape(c,[(23,14),(24,9,21,5,18,4)],MALT,.88,2.05)
   shape(c,[(14,15),(15,11,13,7,9,6)],MALT,.88,2.05)

def shade(c,x,y,rx,ry,k=SHADE,o=.14,soft=True):
 if soft:
  with move(c,x,y,rx,zy=ry):
   dot(c,0,0,1,radial(0,0,1,[(k,o),(k,o*.74),(k,0)],[0,.49,1]))
 else:ellipse(c,x,y,rx,ry,k,o)
def shadows(c,g,floor=0,k=SHADE,strength=1):
 h=g.pelvis;q=g.chest
 d=max(0,floor-min(h.y,q.y)-148)
 low=exp(-d/198)
 shade(c,g.center+6,floor+5,.52*g.length+104+d*.04,10+10*(1-low),k,.078*strength*low,False)
 for f,n,r,sole in g.legs():
  dist=max(0,floor-sole.y)
  weight=exp(-dist/37)
  if weight<.002:continue
  y=floor+1-(0 if n else 3.4)
  shade(c,sole.x+8,y,48+dist*.17,6.6+dist*.097,k,weight*strength*(.18 if n else .14))
  if dist<9:
   x=lerp(7.5,toe_profile(sole.roll)[1],smooth(abs(sole.roll),0,18))
   shade(c,sole.x+x,y-1,31,2.9,k,.2*strength*(1-dist/9))

def draw(c,g,e=Acting(),cloth=Knit(),shadow=True,floor=0,shadow_color=SHADE):
 q=motion(g,e)
 if shadow:shadows(c,g,floor,shadow_color)
 soft_tail(c,g,q)
 js=[(f,n,joint(r,a,f,n))for f,n,r,a in g.legs()]
 for f,n,j in js:
  arm(c,f,n,j)
  if not n:paw(c,j,n)
 pelvis(c,g)
 chest(c,g,q)
 for f,n,j in js:
  if n:
   arm(c,f,n,j,True)
   paw(c,j,n)
 coat(c,g,cloth)
 collar(c,g,q)
 with move(c,*head_anchor(g,q),1,q.pitch):
  face(c,q)
def actor(c,x,y,z,g,e=Acting(),cloth=Knit(),shadow=True,**kw):
 # x is the nominal pelvis coordinate. Place the feet at y.
 with move(c,x,y,z):
  draw(c,g,e,cloth,shadow,**kw)
def pose(c,x,y,w,z,e=Acting(),cloth=Knit(),shadow=True,**kw):
 z=min(z,w/(MIN_BACK+BUST))
 back=w/z-BUST
 actor(c,x+LEFT*z,y,z,rest(back),e,cloth,shadow,**kw)
def character_board(c):
 for j in range(4):
  for i in range(4):
   k=i+4*j
   x=245+i*521
   y=282+j*310
   if j==0:
    g=rest(297,lean=6*i,lift=(0,47,12,0)[i],crouch=(.0,.2,1,-.28)[i])
    e=Acting(tongue=.26*i,pitch=(0,-16,15,-12)[i],gaze_y=(-.1,-.7,1,-1)[i],ear=(0,.7,-.32,.56)[i],alert=.36*i)
   elif j==1:
    g=race(291,i*.25,False)
    e=Acting()
   elif j==2:
    g=race(291,.08+i*.25,True)
    e=Acting()
   else:
    g=hurdle(291,i*251+46,75,820)
    e=Acting(tongue=.89)
   with move(c,x,y,.619):
    draw(c,g.move(-148,0),e)
if __name__=='__main__':
 s,c=dest(2080,1242,CREAM)
 character_board(c)
 write_snapshot(s,D/'proof/acting.png')
