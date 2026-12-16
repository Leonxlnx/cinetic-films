"""Miso's contact model, pose solver and locomotion.

+X is forward. Local garment units are the same in all layouts. A foot is
specified by the pivot x, lowest visible point y, and the angle from a flat
plant. Ground is y=0. Distances during a stance remain in world units so that
planting a paw is independent of shot speed, playback rate or shutter phase.
"""
from project import *
from dataclasses import dataclass,replace
from functools import lru_cache
from math import hypot,sin,cos,tau,pi,sqrt,radians,degrees,atan2,asin,acos,ceil,floor,exp

def clamp(v,a=0,b=1):return min(b,max(a,v))
def mix(a,b,t):return a+(b-a)*t
def curve(a,b,x):
 q=clamp((x-a)/(b-a))
 return q*q*(3-2*q)
def pulse(x,x0,s):return exp(-((x-x0)/s)**2)
def hermite(t,a,b,ma,mb):
 return (1-t)**2*((1+2*t)*a+ma*t)+t**2*((3-2*t)*b+mb*(t-1))
def hermite_curve(x,keys):
 """Key poses (time, value, slope in units/time), with exact endpoint tangents."""
 if x<=keys[0][0]:return keys[0][1]
 for k in range(1,len(keys)):
  if x<=keys[k][0]:
   a,v,d=keys[k-1];b,w,e=keys[k]
   return hermite((x-a)/(b-a),v,w,d*(b-a),e*(b-a))
 return keys[-1][1]
def vec(a,b):return b[0]-a[0],b[1]-a[1]
def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def rot(p,a):
 co,si=cos(a),sin(a)
 return p[0]*co-p[1]*si,p[0]*si+p[1]*co
def four(a,b,t):
 return mix(a[0],b[0],t),mix(a[1],b[1],t)

# Nominal distance between the anchor and its fur extremity.
LEFT=192.0
RIGHT=226.0
MIN_BACK=178.0
BUST=LEFT+RIGHT

@dataclass(frozen=True)
class Foot:
 x:float
 y:float=0.
 roll:float=0.
 bend:float=0.
 def move(self,x=0,y=0):
  return Foot(self.x+x,self.y+y,self.roll,self.bend)
 def ease(self,b,t):
  return Foot(mix(self.x,b.x,t),mix(self.y,b.y,t),mix(self.roll,b.roll,t),mix(self.bend,b.bend,t))

@dataclass(frozen=True)
class Root:
 x:float
 y:float
 near:Foot
 far:Foot
 def move(self,x=0,y=0):
  return Root(self.x+x,self.y+y,self.near.move(x,y),self.far.move(x,y))
 def ease(self,b,t):
  return Root(mix(self.x,b.x,t),mix(self.y,b.y,t),self.near.ease(b.near,t),self.far.ease(b.far,t))

@dataclass(frozen=True)
class Body:
 pelvis:Root
 chest:Root
 arch:float=0.
 # Positive arch bows the back down. Secondary movement has its own phase.
 drive:float=0.
 recoil:float=0.
 flap:float=0.
 lead:float=0.
 air:float=0.
 def move(self,x=0,y=0):
  return replace(self,pelvis=self.pelvis.move(x,y),chest=self.chest.move(x,y))
 def ease(self,b,t):
  if t<=0:return self
  if t>=1:return b
  return Body(self.pelvis.ease(b.pelvis,t),self.chest.ease(b.chest,t),
              *(mix(getattr(self,k),getattr(b,k),t)for k in ('arch','drive','recoil','flap','lead','air')))
 @property
 def length(self):return self.chest.x-self.pelvis.x
 @property
 def center(self):return (self.pelvis.x+self.chest.x)/2
 @property
 def angle(self):
  return degrees(atan2(self.chest.y-self.pelvis.y,self.length))
 def legs(self):
  for fore,r in ((False,self.pelvis),(True,self.chest)):
   yield fore,False,r,r.far
   yield fore,True,r,r.near

def rest(back,breath=0,crouch=0,lean=0,reach=0,lift=0,tip=0):
 """A planted posture. The pivot at the wrist is free even in the deepest crouch."""
 x=lean
 y=breath*3
 h=Root(x,-144+9*crouch+y,Foot(-30),Foot(2))
 k=Root(x+back+reach,-146+26*crouch+3*breath+tip,
        Foot(back+39+lift*.52,-lift,lift*1.03,lift/64),Foot(back+7))
 return Body(h,k,2*crouch+breath*1.2)

def step_foot(total,d,fore,near,count):
 """A finite series of individually planted steps from rest back to rest.

 The first foot behind its joint steps earlier. All interior stance durations
 are fixed in travelled distance. The final foothold is exact at any width.
 """
 sign=1 if total>=0 else -1
 total=abs(total);d=clamp(d,0,total)
 base=23 if fore else -14
 shift=(16 if near==fore else -16)*sign
 if total<.01:return Foot(base+shift*sign)
 unit=total/max(1,count)
 neg=shift<0
 a=0
 f0=shift
 # Traverse support islands. Each tuple holds start, end and the actual
 # fixed world x of the planted wrist. The intervals between are swing.
 contacts=[(0,(.046 if neg else .26)*unit,shift)]
 if neg:
  contacts.extend(((i+.284)*unit,(i+.709)*unit,(i+.484)*unit)for i in range(count))
 else:
  contacts.extend(((i+.786)*unit,(i+1.21)*unit,(i+.99)*unit)for i in range(count-1))
 contacts.append((total-(.038 if neg else .219)*unit,total,total+shift))
 for j,(t0,t1,f1) in enumerate(contacts):
  if d<t0:
   p=clamp((d-a)/(t0-a))
   u=p*p*(3-2*p)
   x=mix(f0,f1,u)
   weight=min(1.,(abs(f1-f0)/90)**.54)
   v=sin(p*pi)
   roll=weight*v*((47 if fore else 56)*max(.05,1.18-p*1.25))
   return Foot(base+(x-d)*sign,-weight*(v**1.25)*(49 if fore else 41),roll,weight*v)
  if d<=t1:
   return Foot(base+(f1-d)*sign)
  a=t1
  f0=f1
 return Foot(base+sign*shift)

def reflow_root(total,f,fore,cycles=None):
 """Trot one end of the dog to a new constraint position."""
 d=abs(total)*clamp(f)
 count=cycles if cycles else max(1,ceil(abs(total)/326))
 x=total*clamp(f)
 amp=curve(0,.14,count*f)*curve(0,.16,count*(1-f))*min(1,abs(total)/130)
 q=count*f
 h=(6 if fore else 5)*cos(2*tau*(q-(.01 if fore else -.012)))*amp
 return Root(x,(-146 if fore else -144)+h,
        *(step_foot(total,d,fore,n,count).move(x)for n in (True,False)))
def reflow(back0,pelvis,front,f_p,f_c):
 """The two independent ends follow separate rules during responsive changes."""
 p=reflow_root(pelvis,f_p,False)
 q=reflow_root(front,f_c,True).move(back0)
 phase=max(1,ceil(abs(front)/326))*f_c*tau
 speed=curve(0,.19,f_c)*curve(0,.19,1-f_c)*min(1,abs(front)/190)
 return Body(p,q,-abs(p.y-q.y)*.22,speed,sin(phase)*speed,(.42+.47*cos(phase*2))*speed,cos(phase)*speed)

def track_foot(ph,fore,near,gallop,stride):
 """Diagonal trot and rotary gallop at continuous phase.

 In gallop the far forearm meets the floor first. The order reverses at the
 hips. The two suspended phases have independent shapes. Stance travels at
 exactly -stride in root space on every limb.
 """
 if gallop:
  onset=((.116 if near else 0)if fore else(.476 if near else .598))
  contact=((.249 if near else .221)if fore else(.222 if near else .245))
  neutral=(21 if fore else -15)+(9 if near==fore else -9)
 else:
  onset=.5 if near==fore else 0
  contact=.421
  neutral=(23 if fore else -14)+(3 if near==fore else -3)
 p=(ph-onset)%1
 half=stride*contact*.5
 if p<=contact:
  return Foot(neutral+half-stride*p)
 t=(p-contact)/(1-contact)
 # Return path has matching derivatives at the start and end. The heel
 # rolls off, folds under the body, then swings through for the next plant.
 D=stride*(1-contact)
 if gallop:
  if fore:
   ext=116
   tx=((0,-half,-D),(.145,-ext,0),(.38,-67,400),(.58,28,535),(.822,ext,0),(1,half,-D))
   hy=((0,0,0),(.17,29,148),(.44,43,0),(.69,44,-36),(.836,38,-166),(1,0,0))
   rr=((0,0,0),(.19,64,318),(.31,101,0),(.58,49,-313),(.8,-13,0),(1,0,0))
  else:
   tx=((0,-half,-D),(.165,-119,0),(.35,-81,390),(.56,23,506),(.824,111,0),(1,half,-D))
   hy=((0,0,0),(.16,24,147),(.384,42,0),(.65,39,-33),(.848,31,-179),(1,0,0))
   rr=((0,0,0),(.222,122,0),(.42,76,-212),(.798,5,-100),(1,0,0))
 else:
  tx=((0,-half,-D),(.10,-half-7,0),(.50,0,stride*.61),(.90,half+7,0),(1,half,-D))
  hy=((0,0,0),(.22,33,90),(.46,47,0),(.805,24,-110),(1,0,0))
  rr=((0,0,0),(.31,61,0),(.73,7,-73),(1,0,0))
 return Foot(neutral+hermite_curve(t,tx),-hermite_curve(t,hy),hermite_curve(t,rr),sin(t*pi))

def race(back,phase,gallop=True,stride=None):
 """A periodic gait. The arm drives fast, the head follows later."""
 if not stride:stride=650 if gallop else 283
 q=phase%1
 if gallop:
  # Contraction in the gathered phase, then push off into extension.
  arc=cos((q-.406)*tau)
  flex=-11*arc
  py=-145+10*cos((q-.620)*tau)-5*cos(2*tau*(q-.273))
  cy=-145+12*cos((q-.184)*tau)-4*cos(2*tau*(q-.30))
  # Speed couples fore and aft through a curved back.
  bend=-11*arc+2
  flutter=.5+.4*cos((q-.086)*tau)
 else:
  flex=0
  py=-146+6*cos(2*(q-.218)*tau)
  cy=-145+8*cos(2*(q-.219)*tau)
  bend=-2*cos(2*(q-.18)*tau)
  flutter=.3+.3*cos(2*(q-.35)*tau)
 def end(f):
  x=back if f else 0
  return Root(x+(flex if f else -flex),cy if f else py,
         *(track_foot(q,f,n,gallop,stride).move(x)for n in (True,False)))
 return Body(end(False),end(True),bend,1,sin((q-.35)*tau),flutter,cos((q-.21)*tau))

def flight(back,p,height=220,stride=650):
 """Extend the aerial part of a stride into a ballistic jump.

 p=0 is the release of the final rear paw. p=1 is the first foreleg
 landing. The incoming and outgoing pose match the planted gait.
 """
 p=clamp(p)
 q=.843+.157*p
 g=race(back,q,True,stride)
 amp=curve(0,.177,p)*curve(0,.191,1-p)
 v=sin(p*pi)
 tilt=sin(tau*p)
 h=-4*p*(1-p)*height
 # Draw the paws back while clearing the edge. The lead pair then extend.
 def flying(root,fore):
  dx=g.center+(1 if fore else -1)*(.5*back+6+9*v)-root.x
  dy=(-1 if fore else 1)*min(39,.124*back)*tilt
  def pose(paw,near):
   t=clamp(p+(0 if near else -.055))
   if fore:
    pos=((0,19,0),(.158,51,190),(.33,106 if near else 85,345),(.55,167 if near else 133,0),
         (.795,132 if near else 107,-131),(1,79,-300))
    span=((0,94,0),(.19,79 if near else 107,0),(.47,78 if near else 114,0),(.737,96 if near else 120,71),(1,125,0))
    curl=((0,65,0),(.115,86,0),(.36,31,-288),(.571,-6,0),(.86,-12,0),(1,0,0))
   else:
    pos=((0,-83,-300),(.173,-137 if near else -99,0),(.42,-149 if near else -113,0),(.714,-55,415),(1,36,0))
    span=((0,138,0),(.21,93 if near else 118,-72),(.476,91 if near else 121,0),(.677,116,76),(.854,121,0),(1,97,0))
    curl=((0,9,0),(.23,144,0),(.527,129,-65),(.76,60,-213),(1,12,0))
   trial=Foot(root.x+dx+hermite_curve(t,pos),root.y+dy+hermite_curve(t,span),
              hermite_curve(t,curl),1-curve(.23,.48,t) if fore else curve(.42,.85,t))
   return paw.ease(trial,amp)
  return Root(root.x+amp*dx,root.y+amp*dy,pose(root.near,True),pose(root.far,False))
 return Body(flying(g.pelvis,False),flying(g.chest,True),mix(g.arch,8*cos(p*pi),amp),1.,
             mix(g.recoil,-.93*tilt,amp),mix(g.flap,.51+.57*sin(pi*p),amp),
             mix(g.lead,-cos(pi*p),amp),v).move(0,h)

def hurdle(back,distance,height=222,flight_width=830,stride=650):
 """A continuous run through a single jump. Add distance to the rendered x."""
 if 0<=distance<=flight_width:return flight(back,distance/flight_width,height,stride)
 if distance<0:
  q=.843+distance/stride
  r=race(back,q,True,stride)
  compress=curve(-.38,-.16,distance/stride)*curve(0,-.12,distance/stride)
  return replace(r,pelvis=replace(r.pelvis,y=r.pelvis.y+14*compress),
                 chest=replace(r.chest,y=r.chest.y+6*compress),arch=r.arch-5*compress)
 q=(distance-flight_width)/stride
 r=race(back,q,True,stride)
 compress=curve(0,.115,q)*curve(.35,.163,q)
 return replace(r,chest=replace(r.chest,y=r.chest.y+17*compress),
                pelvis=replace(r.pelvis,y=r.pelvis.y+5*compress),arch=r.arch-6*compress)

# One contour for the drawing, pose solver, letter clearance and shadows.
# The flat plant occupies [-5,20] at y=17 in ankle space.
PAW_PATH=((-16,-5),(-13,-12,-6,-15,2,-11),(9,-8,9,-5,18,-5),
          (34,-5,36,13,27,16),(24,17,20,17),(-5,17),(-15,17,-18,8,-16,-5))
PAW_EDGES=tuple((a[-2:],*tuple(zip(b[::2],b[1::2])))for a,b in zip(PAW_PATH,PAW_PATH[1:]))
def casteljau(points,t):
 p=points
 while len(p)>1:p=tuple(four(u,v,t)for u,v in zip(p,p[1:]))
 return p[0]
EDGE_POINTS=tuple(casteljau(p,k/6)for p in PAW_EDGES for k in range(6))

@lru_cache(maxsize=1024)
def toe_profile(roll):
 """Exact lowest point and contact x on the rotated quadratic and cubics."""
 if abs(roll)<1.e-9:return 17.,7.5
 angle=radians(roll)
 s,c=sin(angle),cos(angle)
 best=(-1.e6,0.)
 for p in PAW_EDGES:
  h=tuple(s*x+c*y for x,y in p)
  if max(h)<=best[0]:continue
  for j in (0,-1):
   if h[j]>best[0]:best=h[j],c*p[j][0]-s*p[j][1]
  if len(h)==2 or max(h)<=best[0]:continue
  a,b,d=h[:3]
  if len(h)==3:q,w,e=0.,a-2*b+d,b-a
  else:q,w,e=-a+3*(b-d)+h[3],2*(a-2*b+d),b-a
  if abs(q)<1.e-10:
   if abs(w)<1.e-10:continue
   roots=(-e/w,)
  else:
   delta=w*w-4*q*e
   if delta<0:continue
   z=sqrt(delta)
   roots=((-w-z)/(2*q),(-w+z)/(2*q))
  for f in roots:
   if not 0<f<1:continue
   x,y=casteljau(p,f)
   if s*x+c*y>best[0]:best=s*x+c*y,c*x-s*y
 return best

@dataclass(frozen=True)
class Joint:
 shoulder:tuple
 elbow:tuple
 wrist:tuple
 ankle:tuple
 extension:float
 roll:float
 sole:float

def joint(root,sole,fore,near):
 """The upper and lower long bones meet at the elbow or stifle.

 First aim the shorter wrist or hock segment. If necessary rotate it back
 underneath the leg to respect the reach of the two larger bones. Solve
 these from a triangle with the elbow bending aft and knee bending ahead.
 """
 lowest=toe_profile(sole.roll)[0]
 ground=sole.y-(0 if near else 3.4)
 toe=(sole.x,ground-lowest)
 a=(root.x+(25 if fore else -13)+(1 if near else 4),root.y+(12 if fore else 4))
 # The girdle rides higher in a relaxed stance. It follows the swing a
 # fraction of its travel, preserving the limb length without telescoping.
 dx=toe[0]-a[0]
 dz=curve(19,111,abs(dx))
 a=(a[0]+dx*dz*.106,a[1]-(20 if fore else 13)*(1-dz))
 hip=vec(a,toe)
 r=max(.001,hypot(*hip))
 n=(hip[0]/r,hip[1]/r)
 u,v,w=(60.,69.,29.) if fore else (61.,66.,38.)
 aim=radians(6+55*sole.bend if fore else -22-35*sole.bend)
 limit=acos(clamp((r*r+w*w-(u+v-2)**2)/(2*r*w),-1.,1.))
 target=clamp(aim,-limit,limit)
 ex,ey=rot(n,target)
 wr=(toe[0]-w*ex,toe[1]-w*ey)
 bone=vec(a,wr)
 length=max(.001,hypot(*bone))
 hinge=(bone[0]/length,bone[1]/length)
 gain=max(1,length/(u+v-.5))
 d=(length**2+(u*u-v*v)*gain**2)/(2*length)
 off=sqrt(max(0,(u*gain)**2-d*d))*(1 if fore else -1)
 bend=(a[0]+d*hinge[0]-off*hinge[1],a[1]+d*hinge[1]+off*hinge[0])
 return Joint(a,bend,wr,toe,gain,sole.roll,ground)
