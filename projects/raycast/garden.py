"""Sunday Fetch's drawn park system. No external picture sources.

Tree crowns, clouds, meadow, bench, daisies and the wind in the stems are
all built from paths. The same palette supports a quiet invitation or an
expansive field. World-space origins let formats share a horizon.
"""
from clockwork import *
from brand import *
from dataclasses import dataclass
import random

@dataclass(frozen=True)
class Field:
 sky:int
 horizon:int
 sun:int
 cloud:int
 canopy:int
 side:int
 bright:int
 trunk:int
 turf:int
 light:int
 path:int
 deep:int
 petal:int
 far:int
 brush:int
 speck:int

SUNNY=Field(0xffefd0,0xffefd0,0xffbc59,0xfffcf4,0x276d51,0x14523e,0x85b84c,0x31543d,
            0xb9db81,0xd8ea97,0xffefbf,0x74ae59,0xff5644,0x9fca79,0x428054,0xf5a239)
RIVER=Field(0xbde2ed,0xe8f5e7,0xffb955,0xfff8df,0x236c55,0x105548,0x93bd67,0x3c4534,
            0x9bd06f,0xc3e984,0xfdebaf,0x55a664,0xfa6242,0x7bc294,0x317d62,0xffb449)
LAWN=Field(0xd0e9ce,0xedf2cf,0xffb34d,0xfff8e2,0x20805d,0x0e5542,0x79bb55,0x354f32,
           0xbadb7a,0xd7e989,0xffefbf,0x86b760,0xf4583e,0x93c582,0x40885e,0xffb345)
PLUM=Field(0xd5d3fb,0xffeadf,0xf9aa72,0xfff6e5,0x376354,0x215141,0x87a65c,0x3e4a42,
           0xc3da8b,0xe1e89a,0xfce9b9,0x91ba68,0xe76269,0x96bc8a,0x4e8662,0xf4b969)
FROST=Field(0xffd5c9,0xffe6d0,0xffac5b,0xfffbec,0x325d68,0x234f5b,0x96a872,0x374846,
            0xbcda92,0xe2edac,0xffefc6,0x7cb672,0xf55c4a,0xaac083,0x548368,0xfdb23b)
MORNING=Field(0xfff3db,0xfff3db,0xfdbc57,0xfffbee,0x267d58,0x206248,0x83b85e,0x354f37,
           0xd8e597,0xe4efb0,0xfff1c8,0x9bc56a,0xe95745,0xa9d08c,0x539765,0xfcb543)

def paint_cloud(c,x,y,scale,p,flip=False):
 with move(c,x,y,-scale if flip else scale,zy=scale):
  shape(c,svg('M-110 0 Q-107 -12 -81 -14 Q-73 -40 -39 -33 C-36 -60 8 -67 19 -50 Q32 -44 30 -28 C47 -38 72 -32 78 -15 Q106 -14 110 -2 Q53 2 -110 0 Z'),p.cloud)
  rr(c,-79,8,90,5.2,3,p.cloud)
  rr(c,22,8,22,5.2,3,p.cloud)
def sun(c,x,y,r,p):
 dot(c,x,y,r,p.sun)
def birds(c,x,y,z,t,p):
 for j,(a,b,m) in enumerate(((0,0,1),(57,26,.76),(-45,19,.47))):
  with move(c,x+a*z,y+b*z,z*m):
   f=hz(t,2.25,.39*j)
   shape(c,[(-16,-9-5*f),(-5,-10-f*7,0,-1,0,0),(2,-9,11,-11-4*f,17,-10-f*6)],p.side,1,3.8)

def branch(c,h,p):
 stem=p.trunk
 shape(c,[(-5,0),(-2,-h*.98),(2,-h),(4,0)],stem)
 shape(c,[(0,-h*.55),(-19,-h*.73),(-1,-h*.48)],stem)
 shape(c,[(0,-h*.70),(17,-h*.87),(1,-h*.63)],stem)
def treetop(c,p,k,t,kind):
 # Long lollipop or broad pollard. Ellipses have distinct cropped lights.
 if kind==0:
  limb=svg('M-21 -48 C-42 -69 -32 -154 -23 -189 Q-15 -227 -1 -227 C26 -227 35 -144 33 -102 C31 -60 24 -41 5 -33 Q-11 -28 -21 -48Z')
 elif kind==1:
  limb=svg('M-17 -43 C-61 -46 -78 -92 -59 -130 C-70 -161 -50 -187 -32 -194 Q-24 -216 -4 -215 Q29 -219 36 -195 Q64 -186 60 -156 Q86 -122 59 -92 Q57 -57 31 -55 C15 -34 -9 -35 -17 -43Z')
 elif kind==2:
  limb=svg('M0 -244 L48 -133 L28 -137 L69 -73 L38 -76 L76 -38 H-75 L-34 -80 L-66 -73 L-28 -138 L-48 -134Z')
 else:
  limb=svg('M-15 -49 Q-43 -51 -60 -73 C-81 -116 -36 -204 -17 -215 Q3 -226 15 -214 C39 -202 72 -122 65 -81 Q56 -43 -15 -49Z')
 shape(c,limb,k)
 with mask(c,limb):
  shade=tint(p.side,k,.3)
  shape(c,[(-110,-239),(-43,-231,7,-206,4,-154),(-6,-138,7,-101,35,-85),
           (13,-31,65,-40,112,-25),(101,-5),(-110,-8)],shade)
  shape(c,[(89,-106),(45,-132,37,-189,26,-201),(16,-223,-10,-240,-31,-230),
          (-49,-278),(77,-277)],p.bright,.44)
  for j in range(5):
   x=8+sin(j*3.1+.4)*18
   y=-183+j*15
   line(c,x,y,x+7,y-7,3.9,p.cloud,.16)
 branch(c,128 if kind else 164,p)
def tree(c,x,y,z,p,t=0,kind=1,shade=0,flip=0,shadow=True):
 if z<=.003:return
 with move(c,x,y,z*(-1 if flip else 1),zy=z):
  if shadow:ellipse(c,8,0,52 if kind else 33,4.7,p.deep,.73)
  sw=hz(t,.56,x*.0011)
  with move(c,0,0,1,sw*.74):
   treetop(c,p,tint(p.canopy,p.bright,shade),t,kind)

def parkbench(c,x,y,z,p):
 with move(c,x,y,z):
  ellipse(c,14,1,135,6,p.deep,.6)
  for a in [-82,82]:
   line(c,a,0,a+14,-53,7,p.side)
   line(c,a+24,0,a+7,-38,7,p.side)
  for b in (-67,-48):rr(c,-103,b,208,15,4,0xbb6d3e)
  rr(c,-111,-32,228,12,4,0xd58947)
  rr(c,-111,-22,228,4,2,p.side)

def tuft(c,x,y,z,k,a=0):
 with move(c,x,y,z,a):
  shape(c,svg('M-2 0 Q-7 -12 -18 -17 Q-4 -14 -2 -6 Q-9 -19 -3 -28 Q3 -18 1 -7 Q10 -22 18 -20 Q6 -13 5 0Z'),k)
def blade(c,x,y,size,rot0,col):
 with move(c,x,y,size,rot0):
  shape(c,svg('M0 0 C-11 -11 -18 -32 -4 -55 Q9 -40 8 -28 Q11 -8 0 0Z'),col)
def daisies(c,x,y,z,p,t=0,red=True,i=0):
 if z<=.006:return
 with move(c,x,y,z,1.8*hz(t,.93,i)):
  dy=-55-i*9
  swing=4*hz(t,1.2,i*.22)
  shape(c,[(0,0),(-1,-16,3+swing,-27,swing,dy)],p.brush,1,3.5)
  shape(c,[(0,-8),(-14,-9,-18,-17,-20,-25),(-12,-25,-2,-19,0,-8)],p.brush)
  shape(c,[(0,-14),(3,-24,14,-30,19,-27),(15,-20,7,-14,0,-14)],p.canopy)
  with move(c,swing,dy,1,swing*1.7):
   petals=6 if red else 5
   petal=p.petal if red else 0xfffcf1
   for j in range(petals):
    with move(c,0,0,1,j*360/petals-6):
     ellipse(c,0,-11,8.5,11,petal)
   dot(c,0,0,7,p.speck if not red else 0xffdf8a)
def clump(c,x,y,z,p,t=0,flip=False,front=False):
 with move(c,x,y,z*(-1 if flip else 1),zy=z):
  shadow=p.side if front else p.brush
  shape(c,svg('M-204 5 Q-199 -68 -160 -72 C-128 -151 -25 -146 -7 -76 C27 -98 84 -84 90 -45 Q137 -42 147 5Z'),shadow)
  shape(c,svg('M-87 5 C-82 -67 -29 -97 7 -39 C43 -68 74 -14 70 4Z'),p.canopy if front else p.bright)
  for j in range(5):
   blade(c,48,3,.8+.19*j,(j-1)*23+hz(t,1,j)*3,p.brush if j%2 else p.canopy)
  for j in range(4):
   line(c,-91+18*j,-72-j%2*13,-78+18*j,-79-j%2*13,4.3,p.cloud,.18)

def sprig(c,x,y,z,p,t=0,flip=False):
 with move(c,x,y,z*(-1 if flip else 1),zy=z):
  for j,(px,dy,a,s) in enumerate([(-38,-5,-54,2.2),(-21,2,-25,2.7),(1,0,-5,2.16),(26,4,26,2.1),(43,7,56,1.8)]):
   blade(c,px,dy,s,a+hz(t,.78,j*.073)*4,(p.brush,p.canopy,p.bright,p.brush,p.canopy)[j])
  daisies(c,-17,0,1.55,p,t,True,1)
  daisies(c,18,0,1.11,p,t,False,0)
def bean(c,x,y,w,k,o=1):
 with move(c,x,y,w/38):
  shape(c,svg('M-20 1 Q-14 -4 -1 -3 Q18 -3 20 1 Q11 3 0 3 Q-15 3 -20 1Z'),k,o)
def field_base(c,w,h,p,wind,t):
 # A nearly flat illustrative sky. Hero formats use distinct settings.
 rr(c,0,0,w,h,0,p.sky if p.horizon==p.sky else grad(0,0,0,h,[p.sky,p.horizon]))
def hillside(c,w,h,base,p,family,amount=1,wide=None,slim=None,meadow=0):
 d=base
 # The rounded fields are level at the feet. At the edges the eye can
 # follow a continuous contour between the three final campaign formats.
 with move(c,0,base,w/1000,zy=h/660):
  if family!=0:
   # The final park has a gentler right ridge. Keep a little sky
   # between the far paw and the distant field at full extension.
   m=6*meadow
   shape(c,[(-5,-68),(180,-153,298,-73+m,462,-83+m),(685,-98+m,797,-174+4*m,1005,-103),
           (1005,660),(-5,660)],p.far,.73*amount)
   shape(c,[(-5,-45),(168,-109,347,-73,502,-47),(688,-18,941,-105,1005,-85),
           (1005,660),(-5,660)],p.light,amount)
  shape(c,[(-5,-56 if family else -18),(210,-37,777,-29,1005,-72 if family else -17),
         (1005,663),(-5,663)],p.turf,amount)
  if family>0:
   if wide is None:wide=float(w/h>1.45)
   if slim is None:slim=float(w/h<.79)
   lean=1.-.4*slim-.06*wide
   shape(c,[(-6,-18),(272,-42,777,-23,1005,-26),(1005,68*lean),
       (797,38*lean,413,31*lean,264,62*lean),(161,87*lean,56,98*lean,-6,106*lean)],p.path,amount)
   shape(c,[(-9,113*lean),(189,111*lean,290,68*lean,561,63*lean), (787,60*lean,1017,100*lean,1010,103*lean),
           (1009,663),(-7,663)],p.light,.7*amount)
  else:
   shape(c,[(-7,0),(201,-12,659,-24,1004,-2),(1004,660),(-9,660)],p.light,amount)
   shape(c,[(-5,18),(218,-25,733,-11,1011,22),(1009,662),(-7,662)],p.path,.82*amount)
def sun_frame(w,h,wide,slim):
 def w3(a,b,c):return b+wide*(a-b)+slim*(c-b)
 s=min(w/1050,h/870)
 return w*w3(.204,.175,.166),h*w3(.201,.274,.271),s*(71+11*wide)

def distance(c,w,h,base,p,t,family=1,wide=None,slim=None,cloud_offset=0,aperture=0,lift=0,spread=0,early=0):
 # Small scale cue behind the flat plane. Stable dark-on-light title room.
 s=min(w/1050,h/870)
 if family==0:
  sun(c,w*.215,h*.218,68*s,p)
  paint_cloud(c,.188*w+5*hz(t,.27),.257*h,s*.73,p)
  paint_cloud(c,.72*w+8*hz(t,.19),.28*h,s*.72,p,True)
  return
 if wide is None:wide=float(w/h>1.45)
 if slim is None:slim=float(w/h<.79)
 def w3(a,b,c):return b+wide*(a-b)+slim*(c-b)
 view=lambda x,y:lerp(x,y,aperture)
 sx,sy,sr=sun_frame(w,h,wide,slim)
 sun(c,view(sx,224),view(sy,349),view(sr,71),p)
 paint_cloud(c,view(w*w3(.176,.106,.117),178)+(10-wide)*hz(t,.13),view(h*w3(.253,.296,.295),382),view(s*(.86+.02*wide),.75),p)
 paint_cloud(c,view(w*w3(.702,.747,.736)+cloud_offset,1518)+(10+wide)*hz(t,.11)-77*lift,view(h*w3(.306,.25,.253),361)-37*lift,view(s*(.726+.104*wide),.805),p,True)
 birds(c,view(w*(.374-.081*wide),752)+(17+4*wide)*hz(t,.13)+42*lift-67*early,
       view(h*(.312-.046*wide),346)-89*lift+32*early,s*(.9+.063*wide),t,p)
 for j,(px,k,z) in enumerate([(.041,0,.81),(.125,1,.48),(.18,0,.43),(.213,0,.29),(.692,3,.45),(.736,1,.63),(.867,3,.42),(.947,0,.94)]):
  offset=spread if j in (4,5) else 0
  tree(c,w*px+offset,base-.077*h,s*z,p,t,j%3,.29+.3*(j%2),j%2,False)
def borders(c,w,h,base,p,t,family=1,wide=None,parallax=0):
 s=min(w/960,h/624)
 if wide is None:wide=float(w/h>1.45)
 if family>0:
  # Edge shapes, cut into the live frame. Avoid obstructing the silhouette.
  if wide<1:
   tree(c,-(.066+wide*.19)*w,base-.058*h,s*1.48,p,t,1,.06)
   tree(c,w*(.978+wide*.14),base-.067*h,s*.895,p,t,0,.18)
   parkbench(c,(.855+wide*.32)*w,base-.061*h,s*.38,p)
  if wide>0:
   tree(c,(.014-(1-wide)*.126)*w+parallax,base-.062*h,s*1.67,p,t,0,.05)
   tree(c,w*(1.013+(1-wide)*.15),base-.069*h,s*1.54,p,t,1,.12)
  clump(c,0,base-.013*h,.78*s,p,t)
  clump(c,w,base-.031*h,s*.7,p,t,True)
 else:
  clump(c,0,base+.008*h,.41*s,p,t)
  clump(c,w,base+.012*h,.34*s,p,t,True)
 for j in range(11):
  xx=((.174+j*.219)%1)*w
  yy=base+(.055+.088*(.5+.5*sin(j*12.7)))*h
  if abs(xx-w*.5)<w*.23:continue
  bean(c,xx,yy,(18+11*cos(j*5))*s,p.deep,.72)
 for j,x in enumerate((.11,.162,.232,.375,.604,.783,.862,.9)):
  tuft(c,x*w,base+s*(7+11*sin(j*2.7)),s*(.65+.24*cos(j*1.8)),p.brush,4*hz(t,.74,j*.12))
def foreground(c,w,h,base,p,t,family=1):
 s=min(w/970,h/790)
 if family>0:
  clump(c,7,h,s*1.38,p,t,False,True)
  clump(c,w-11,h,s*.95,p,t,True,True)
  sprig(c,w*.149,h+8,s*.99,p,t)
  sprig(c,w*.875,h,s*1.18,p,t,True)
  for i,x in enumerate((.051,.235,.916,.972)):
   daisies(c,x*w,h-8*s,(.94+.28*cos(i*2.4))*s,p,t,i%2,i%3)
 else:
  for i,x in enumerate((.081,.103,.872,.91)):
   daisies(c,x*w,base+11*s,(.71+.28*cos(i*2.4))*s,p,t,i%2,i%3)
