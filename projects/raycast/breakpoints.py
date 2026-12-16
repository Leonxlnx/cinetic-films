"""Wefto breakpoint audition.

Each destination is its own drawn layout. The editor keeps one stage, one
header, a compact breakpoint switcher and four precisely art-directed sizes.
A park grows out of the selected object. Two words and one moving full stop
reconcile four aspect ratios, including a half-beat crop match to the avatar.
"""
from controls import *
from character import *
from typeplay import word,layout,baseline
from tennis import ball
from dataclasses import dataclass,replace,fields
import pinning as pin
import invites as art
import garden
from invites import AVATAR,STORY,SQUARE,WIDE,FORMS,Page

BACKGROUND=0xf9f8f6
LIFT=651
FIRST=804
SECOND=923
THIRD=1044
PROFILE=1067
FULL=1140
PAGE_Y=512
DOCK_Y=965
DOCK_W=1246
SEG=232
RULE_CX=960-DOCK_W/2+299+SEG/2
RULER=(240,540,960,1584)
@dataclass(frozen=True)
class Rect:
 x:float
 y:float
 w:float
 h:float
 rad:float=0.
 @property
 def cx(self):return self.x+.5*self.w
 @property
 def cy(self):return self.y+.5*self.h
 @property
 def bottom(self):return self.y+self.h
 @property
 def right(self):return self.x+self.w
 def place(self,q,pt):
  return (self.x+self.w*pt[0]/q.width,self.y+self.h*pt[1]/q.height,
          *tuple(self.w*r/q.width for r in pt[2:]))
 def parts(self):
  return self.x,self.y,self.w,self.h,self.rad
 def xy(self,a,b):return self.x+self.w*a,self.y+self.h*b
def centered(w,h,x=960,y=PAGE_Y,rad=0):
 return Rect(x-w/2,y-h/2,w,h,rad)

SLOTS={WIDE:centered(1584,528),SQUARE:centered(732,732),STORY:centered(732*9/16,732),
       AVATAR:centered(530,530,rad=265)}

def title(q,slot=None):
 # Positions are ink centers horizontally and one baseline vertically.
 if slot is None:slot=SLOTS[q]
 _,_,a,b,orb=art.title_points(q)
 detail=(q.width*.5,q.info*q.height,q.info_size)
 return tuple(slot.place(q,item)for item in (a,b,detail,orb))
def looking(a,b,v):
 if v<=0:return a
 if v>=1:return b
 return Acting(**{f.name:(lerp(getattr(a,f.name),getattr(b,f.name),v) if f.name!='scarf_color'
                    else tint(a.scarf_color,b.scarf_color,v))for f in fields(a)})
def setup(q,t):
 g,e=art.outfit(q,t)
 x,y,z=SLOTS[q].place(q,art.position(q,g))
 return x,y,z,g,e
def selection(t):
 # Width progresses one *authored* breakpoint at a time.
 return 3-quick(t,791,831)-quick(t,912,948)-quick(t,1030,1064)
def blend(t):
 return smooth(t,805,856),quick(t,930,973),quick(t,1046,1068)
def interp(t,a,b,c):
 f,g,h=blend(t)
 return tween(tween(a,b,f),c,g)
def geometry(t):
 f,g,h=blend(t)
 aw,bw,cw,dw=[SLOTS[q] for q in (WIDE,SQUARE,STORY,AVATAR)]
 width=key(t,(797,aw.w),(806,aw.w+8),(829,1075,-26),(850,bw.w-7),(861,bw.w),
          (922,bw.w),(938,647,-14),(956,cw.w-5),(968,cw.w),
          (1046,cw.w),(1067,dw.w))
 height=key(t,(810,aw.h),(828,aw.h+162,7.1),(842,bw.h+5),(856,bw.h),
            (1041,cw.h),(1067,dw.h))
 rounding=smooth(t,1043,1066)*min(width,height)*.5
 return centered(width,height,rad=rounding)
def title_unit(c,j,pt,col=PEN):
 # Recompose an existing outline at its physical size. This avoids
 # quantizing a vector or changing kerning while positions move.
 x,y,z=pt
 with move(c,x,y,z*.01):
  word(('Sunday','Fetch')[j],100,541,-.046).draw(c,0,0,.5,col)

def stand_search(t):
 x,y,z,g,e=setup(WIDE,t)
 look=on(t,748,781,805,846)
 e=replace(e,gaze=lerp(e.gaze,-.72,look),gaze_y=lerp(e.gaze_y,-.58,look),
           lid=eye(t,753,853),pitch=e.pitch-6.3*look+3.1*flick(t,806,7),
           ear=e.ear+.52*flick(t,810,10),tongue=e.tongue-.41*look,alert=e.alert+.28*look)
 return x,y,z,g,e

def place_dog(t):
 # Continuous early editorial handoff, with the old guides still visible.
 xa,ya,za,a,ea=stand_search(t)
 if t<739:
  g0,e0=pin.body_act(t)
  v=smooth(t,658,708)
  x=lerp(pin.ANCHOR-pin.TRAVEL,xa,v)
  y=lerp(pin.FLOOR,ya,v)
  z=lerp(pin.Z,za,v)
  g=g0.move(pin.RETREAT).ease(a,smooth(t,686,733))
  return x,y,z,g,looking(e0,ea,smooth(t,691,732))
 if t<798:return xa,ya,za,a,ea
 xb,yb,zb,b,eb=setup(SQUARE,t)
 eb=replace(eb,lid=eye(t,853,915),alert=eb.alert+.16*flick(t,857,9))
 if t<871:
  # Converge *through steps*. The two ends step in from opposite
  # directions. They reacquire the illustrator's authored trot in the air.
  dx=(WIDE.back-SQUARE.back)/2
  hind=pin.stride(t,801,848)
  fore=pin.stride(t,812,852)
  v=smooth(t,798,857)
  g=reflow(WIDE.back,dx,-dx,hind,fore)
  g=a.ease(g,smooth(t,798,812))
  z=lerp(za,zb,v)
  # Hold the indicated title point. Scaling is local to the artboard
  # change and does not distort the dog or affect the ruler.
  x=lerp(xa,xb-dx*zb,v)
  y=lerp(ya,yb,v)
  flight_arc=arc(t,841,862)
  g=g.ease(b.move(dx),smooth(t,841,861)).move(0,-flight_arc*26)
  g=replace(g,air=max(g.air,.34*flight_arc))
  e=looking(ea,eb,smooth(t,804,850))
  return x,y,z,g,e
 if t<916:return xb,yb,zb,b,eb
 xc,yc,zc,k,ek=setup(STORY,t)
 ek=replace(ek,lid=eye(t,982,1063),gaze_y=ek.gaze_y-.16*flick(t,1032,9))
 if t<981:
  f=quick(t,931,974)
  pose=key(t,(924,0),(931,-.014),(953,.914,.011),(971,1))
  g=b.ease(k,pose)
  fli=arc(t,941,973)
  g=g.move(0,-35*fli)
  e=looking(eb,ek,quick(t,932,979))
  # One glance first at the departing word and then back to the ball.
  # The head follows the pupil. The ear follows the head.
  watch=on(t,916,922,940,948)
  elevate=lerp(-.81,.69,smooth(t,930,946))
  e=replace(e,gaze=lerp(e.gaze,-.81,watch),gaze_y=lerp(e.gaze_y,elevate,watch),
            ear=e.ear+.24*fli+.17*flick(t,946,6),
            pitch=e.pitch-5*fli+5.9*flick(t,941,6),
            alert=e.alert+.19*watch,breeze=e.breeze+.32*fli)
  x,y,z=tween((xb,yb,zb),(xc,yc,zc),f)
  return x,y,z,g,e
 if t>=1040:
  # Register the old pose to the new muzzle before the profile cut.
  # Keep both the ball and nose in place at 1067. The earlier, single-
  # point match allowed the growing ball to briefly cover Miso's eye.
  v=smooth(t,1040,PROFILE)
  slot=SLOTS[AVATAR]
  ax,ay,az=art.badge_transform(slot.cx,slot.cy,slot.w*.5)
  g1,e1=art.badge_pose(t)
  e=looking(ek,e1,v)
  e=replace(e,lid=max(eye(t,1063),e.lid))
  x0,y0=nose(k,e)
  x1,y1=nose(g1,e1)
  x=lerp(xc,ax+x1*az-x0*zc,v)
  y=lerp(yc,ay+y1*az-y0*zc,v)
  return x,y,zc,k,e
 return xc,yc,zc,k,ek

def brake(c,offset_x,y,dial):
 # Four view states, each represented by its actual crop plus a target width.
 emblem(c,'format',offset_x+54,y,34,WHITE)
 ui(c,'Breakpoints',offset_x+86,y,29,WHITE,a=0,w=555)
 line(c,offset_x+283,y-20,offset_x+283,y+20,1.7,WHITE,.26)
 x0=offset_x+299+.5*SEG
 d=209
 rx=x0+dial*SEG
 rr(c,rx-d/2,y-35,d,70,17,WHITE)
 def labels(k):
  for i,q in enumerate(FORMS):
   x=x0+i*SEG
   name=str(RULER[i])+' px'
   w=word(name,28,545,-.022).w+49
   emblem(c,q.profile,x-w/2+17,y,34,k)
   ui(c,name,x+w/2,y,28,k,1,545,-.022)
 labels(WHITE)
 with cropped(c,rx-d/2,y-35,d,70,17):labels(CARBON)

def speedbar(c,t):
 ap=quick(t,655,698)
 width=lerp(918,DOCK_W,ap)
 y=lerp(CY,DOCK_Y,ap)
 left=960-width/2
 toolface(c,960,y,width,98)
 if t>=699:
  brake(c,left,y,selection(t))
  return
 with cropped(c,left+4,y-44,width-8,88,24):
  if t<=693:dock_guts(c,501,y-106*quick(t,655,689),918,.18,1,48)
  if t>=663:brake(c,960-DOCK_W/2,y+105*(1-quick(t,663,699)),3)

def print_spin(t):
 # Carry the same seam as the head study cuts in. Three accumulated
 # turns leave the aerial transfer just under a quarter turn to gain.
 return lerp(1.43*t,1080-21+.52*t,smooth(t,1043,1067))

def start_type(c,t,a,b,d,bead):
 for i,pt in enumerate((a,b)):
  at=(669,680)[i]
  x,y,z=pt
  k=snapin(t,at,at+38,.03,.77)
  if k<=0:continue
  # Words appear behind the already level line of the long sweater.
  title_unit(c,i,(x+(i*2-1)*23*(1-k),y+253*(1-k),z))
 if t>689:
  v=snapin(t,689,721,.024,.72)
  x,y,z=d
  art.event_info(c,WIDE,x,y+(1-v)*84,z)
 if t>692:
  x,y,r=bead
  fly=key(t,(691,110),(710,y),(715,y-15),(720,y),(723,y-4),(726,y))
  ball(c,x+22*(1-smooth(t,693,710)),fly,r,spin=print_spin(t),tumble=.02*t,texture=0,light=.11,seam=.48,
       bounce=.6*flick(t,710.5,1.7))

def letter_positions(t):
 aw,bw,dw,bead=title(WIDE)
 aq,bq,dq,_=title(SQUARE)
 at,bt,dt,_=title(STORY)
 # Move the first and second words around Miso as the aspect ratio changes.
 # Only the active piece of type moves at full speed.
 # Fetch ducks beneath the descender of Sunday before Sunday centers.
 # Its route runs behind the sweater and out below the airborne paws,
 # wide of the eye and the ball. A slight lift signals the release.
 ax,ay,az=tween(tween(aw,aq,quick(t,814,857)),at,snapin(t,930,966,.031,.78))
 bx,by,bz=tween(bw,bq,quick(t,817,858))
 x2,y2,z2=bt
 bx+=key(t,(916,0),(923,4),(930,2,-2.5),(933,-18,-10.7),(939,-88,-11),
           (949,-157),(960,x2-bq[0]-11,1.96),(967,x2-bq[0]+1.4),(974,x2-bq[0]))
 # Send the h past the left edge of the ear before the word ducks
 # behind the sweater. Give the birds a little extra lead below.
 bx-=key(t,(929.6,0),(932,15,14),(935,62,11),(938.7,80),(942,66,-7),
           (947,29,-5.7),(954,5,-2.1),(962,0))
 by+=key(t,(916,0),(920,-6),(924,3,5.2),(932,86,11.67),(938,159,17.2),
           (947,372,20.43),(955,473,5.33),(962,y2-bq[1]+6),(973,y2-bq[1]))
 bz=lerp(bz,z2,smooth(t,916,974))
 dx,dy,dz=tween(tween(dw,dq,quick(t,821,854)),dt,quick(t,922,954))
 drop=leave(t,1038,1060)
 ay-=drop*72
 by+=drop*72
 dy+=drop*83
 return (ax,ay,az),(bx,by,bz),(dx,dy,dz)
def glyphs(c,t):
 if t<733:
  start_type(c,t,*title(WIDE))
  return
 a,b,d=letter_positions(t)
 title_unit(c,0,a)
 title_unit(c,1,b)
 art.event_info(c,WIDE,*d)
def badge_ball(t,slot=None):
 slot=SLOTS[AVATAR]if slot is None else slot
 z=slot.w/512
 return slot.cx+125*z,slot.cy+z*(-128+10*hz(t,.76,.1)),47*z
def page_orb(q,t):
 x,y,z,g,e=setup(q,t)
 a,b=nose(g,e)
 return x+z*(a+7),y+z*(b-98-8*hz(t,.94)),38*z
def orb(t):
 bead=title(WIDE)[3]
 if t<799:return bead
 q=page_orb(SQUARE,t)
 if t<=861:
  x,y,r=tween(bead,q,smooth(t,799,856))
  x+=49*arc(t,800,854)
  y-=75*arc(t,802,856)
  return x,y,r+5*arc(t,804,855)
 k=page_orb(STORY,t)
 x,y,r=tween(q,k,quick(t,925,970))
 x-=13*on(t,937,955,957,972)
 y-=52*arc(t,927,970)
 if t<1043:return x,y,r
 dest=badge_ball(t)
 x,y,r=tween((x,y,r),dest,smooth(t,1043,1067))
 return x,y-22*arc(t,1043,1067),r

def opening_gate(w,h,base,t):
 # A low first horizon then a quick secondary wave across the sky.
 top=smooth(t,660,693)
 bottom=quick(t,658,692)
 k=min(1.,4*top*(1-top))
 ty=base*(1-top)
 by=lerp(base,h+1,bottom)
 return path([(-1,ty+99*k),(w*.24,ty-15*k,w*.36,ty-98*k,w*.55,ty-90*k),
           (w*.86,ty-83*k,w*.949,ty+46*k,w+1,ty+70*k),
           (w+1,by-19*k),(w*.68,by+9*k,w*.28,by+72*k,-1,by-7*k)],True)
def park(t):
 a,b,h=blend(t)
 def val(field):
  lag=field.name in ('sky','horizon','cloud','sun')
  u=smooth(t,810,846)if lag else smooth(t,823,855)
  v=quick(t,921,955)if lag else smooth(t,935,964)
  attr=field.name
  return tint(tint(getattr(WIDE.field,attr),getattr(SQUARE.field,attr),u),getattr(STORY.field,attr),v)
 return garden.Field(*(val(f)for f in fields(garden.Field)))
def matte(c,slot,t):
 x,y,w,h,r=slot.parts()
 d=quick(t,660,716)
 if d:
  rr(c,x,y+5,w,h,r,PEN,d*.044)
def plant(c,slot,world_base,p,t,fore=False):
 x,y,w,h,r=slot.parts()
 base=world_base-y
 a,b,_=blend(t)
 with move(c,x,y):
  if fore:
   if t<=681:return
   lag=smooth(t,681,716)
   with move(c,y=(1-lag)*135):
    garden.foreground(c,w,h,base,p,t,1)
  else:
   garden.field_base(c,w,h,p,0,t)
   sun=quick(t,672,714)
   with move(c,y=(1-sun)*186):
    garden.distance(c,w,h,base,p,t,1,1-a,b,early=1.72*on(t,911,937,943,974))
   garden.hillside(c,w,h,base,p,1,1,1-a,b)
   rise=quick(t,666,707)
   with move(c,0,(1-rise)*179):garden.borders(c,w,h,base,p,t,1,1-a)

def breakpoint_scene(c,t,mat=BACKGROUND,pale=0,progress=0):
 slot=geometry(t)
 fill=tint(CREAM,mat,smooth(t,657,715))
 rr(c,0,0,W,H,0,fill)
 if t<PROFILE:
  x,y,z,g,e=place_dog(t)
  p=park(t)
  if t>=658:
   matte(c,slot,t)
   with cropped(c,*slot.parts()):
    if t<693:
     with move(c,slot.x,slot.y),mask(c,opening_gate(slot.w,slot.h,y-slot.y,t)),move(c,-slot.x,-slot.y):
      plant(c,slot,y,p,t)
    else:plant(c,slot,y,p,t)
    glyphs(c,t)
  if t<688:pin.studio(c,t,isolated=True)
  def subject():
   # Let the ground carry its new shadow color in with the first grass.
   occlusion=tint(SHADE,p.trunk,smooth(t,658,681))
   actor(c,x,y,z,g,e,pin.knit_stage(t),shadow_color=occlusion)
   if t>=733:
    px,py,pr=orb(t)
    v=quick(t,795,834)
    ball(c,px,py,pr,spin=print_spin(t),tumble=.02*t,seam=.48+.52*v,texture=v,light=.11+.61*v)
   if t>681:plant(c,slot,y,p,t,True)
  if t>=700:
   with cropped(c,*slot.parts()):subject()
  else:subject()
  if t>=690:
   rr(c,*slot.parts(),PEN,.073*(1-smooth(t,1041,1067)),1.6)
 else:
  art.portrait(c,slot.cx,slot.cy,slot.w,t)
 toolkit(c,68,preview=progress,solid=pale)
 speedbar(c,t)
if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'study'
 if arg=='study':
  s,c=dest(1539,869,CARBON)
  choices=[(765,BACKGROUND,0),(891,CREAM,0),(1006,0xf5f2fb,0),(1090,CLOUD,1)]
  for i,(t,b,a) in enumerate(choices):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):
    breakpoint_scene(c,t,b,a)
 else:
  s,c=dest(W,H,CREAM)
  breakpoint_scene(c,float(arg))
 write_snapshot(s,D/f'proof/stops-{arg}.png')
