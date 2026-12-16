"""A tapered jumper with ribbed hems. Repeat units are in intrinsic cloth space.

The center stripe pattern is generated analytically at fixed intervals.
No texture scales with the width. The reveal can move from either cuff, or
between authored swatches, without changing the underlying stroke widths.
"""
from paint import *
from dataclasses import dataclass, replace
from puppetry import Body
from brand import SHELL,CREAM

@dataclass(frozen=True)
class Yarn:
 base:int
 stripe:int
 deep:int
 edge:int
 accent:int
 twins:int=0

POPPY=Yarn(0xf15143,0xffefd7,0xa62430,0xf4483d,0xf98060)
POOL=Yarn(0x3354c9,0xffefd7,0x24307d,0x2d48a4,0x789dd4)
FERN=Yarn(0x216d51,0xfff0cc,0x124437,0x257354,0x6dad7e,1)
ELDER=Yarn(0x564164,0xffe6ce,0x38263d,0x55435b,0x8c7088)
PEACH=Yarn(0xf5c1a8,0xd94736,0xb67565,0xeeab90,0xffecd4)
AZURE=Yarn(0x4768e1,0xc0e4ff,0x2a4398,0x2d55b9,0xa2c8ef)
CLASSIC=Yarn(0xf15143,0xfff1de,0xaa2730,0xf24539,0xffad7d)

@dataclass(frozen=True)
class Knit:
 yarn:Yarn=POPPY
 gap:float=64.
 thickness:float=13.8
 edge:float=41.
 reveal:float=1.
 slip:float=0.
 count:float=100.
 second:Yarn=None
 wave:float=0.
 seed:float=0.
 flip:float=0.

def shade(a,b,v):
 if v<.001:return a
 if v>.999:return b
 return Yarn(*(tint(getattr(a,k),getattr(b,k),v)for k in('base','stripe','deep','edge','accent')),b.twins if v>.5 else a.twins)

def axis(q,begin,end,arch):
 return 4*arch*(q-begin)*(end-q)/max(1,(end-begin)**2)
@memo(768)
def side_curve(x,b,e,a,depth0=-79,depth1=74):
 v=sat((x-b)/(e-b))
 top=depth0+axis(x,b,e,a+5)-v
 bot=depth1+axis(x,b,e,a*.88-5)+v*5
 slant=a*(.5-v)*.45
 return ((x+slant,top),(x-15+slant,top+41),(x-14-slant,bot-53),(x+6-slant,bot))
def reverse_cubic(p):
 return (*p[2],*p[1],*p[0])
def cubic(p):
 return (*p[1],*p[2],*p[3])
def hem_position(p,t):
 a=1-t
 return tuple(p[0][j]*a*a*a + 3*p[1][j]*a*a*t + 3*p[2][j]*a*t*t+p[3][j]*t*t*t for j in (0,1))
@memo(256)
def stitching(a):
 guides=[]
 for i in range(15):
  t=(.42+i)/15
  x,y=hem_position(a,t)
  l,yd=hem_position(a,max(0,t-.004))
  dy=clamp_rib((l-x)/max(.2,y-yd)*6)
  guides.append((x,y,dy))
 return path([a[0],cubic(a)]),tuple(guides)
def rib(c,a,pal):
 cr,guides=stitching(a)
 shape(c,cr,pal.deep,.49,20.7)
 shape(c,cr,pal.edge,1,18.3)
 with move(c,2,0):shape(c,cr,pal.accent,.49,13.3)
 with move(c,0,2):shape(c,cr,pal.edge,.9,15.2)
 for x,y,dy in guides:
  line(c,x-6.3,y-dy,x+6.3,y+dy,2.4,pal.deep,.84)
  line(c,x-5.8,y+1.6-dy,x+6,y+1.6+dy,1.35,pal.accent,.60)
def clamp_rib(y):
 return max(-1.5,min(2.4,y))
@memo(192)
def main_shape(b,e,a):
 l=side_curve(b,b,e,a);r=side_curve(e,b,e,a)
 p=path([l[0],((b+e)*.5,-79+2*(5+a),*r[0]),cubic(r),
      ((b+e)*.5,76+2*(-5+a*.88),*l[3]),reverse_cubic(l)],True)
 return p,l,r
@memo(512)
def stripe_path(x,b,e,a,w,seed=0):
 # Extend both ends under a shared boundary. Every stripe reads as a
 # wrapped band on the same curved object, including during a leap.
 p=side_curve(x,b,e,a,-92,91)
 top=(p[0][0]+2,p[0][1])
 bot=(p[3][0]+6,p[3][1])
 t=(top,(p[1][0]-2+seed,p[1][1]+11),(p[2][0]-1+seed,p[2][1]-14),bot)
 return path([t[0],cubic(t),(t[3][0]+w,t[3][1]),
      (t[2][0]+w,t[2][1],t[1][0]+w,t[1][1],t[0][0]+w,t[0][1])],True)

def thread_front(k,b,e):
 # Allow room for the curve outside both of the actual cuff outlines.
 return b-76+(e-b+144)*k.wave if k.flip else e+38-(e-b+79)*k.wave

def yarn_pass(c,body,L,k,a,pal,b,e,outline,l,r,phase):
 y=pal
 shape(c,outline,y.base)
 with mask(c,outline):
  n=ceil((e-b+k.slip)/k.gap)+2
  for i in range(-1,n):
   if i<0 and k.slip<k.edge-14:continue
   x=e-k.edge-i*k.gap+k.slip
   factor=1 if k.count>=i+1 else smooth(k.count,i,i+1)
   if i>=1:factor*=smooth((k.reveal*(e-b+k.gap)-k.gap*(i-.86))/k.gap)
   if factor<=.00001:continue
   w=k.thickness*factor
   sway=phase*sin(i*.36+k.seed)
   if k.flip and 0<k.wave<1:
    # A short raised fold passes through neighbouring ribs in turn.
    # Both colors use the same bend at their common leading edge.
    d=thread_front(k,b,e)
    pull=on(k.wave,0,.12,.87,1)
    lead=pull*bell(x,d+k.gap*.23,k.gap*.88)
    relax=pull*bell(x,d-k.gap*1.1,k.gap*.89)
    w*=1+.76*lead-.28*relax
    x+=7*lead-3*relax
    sway+=14*lead-8*relax
   sp=stripe_path(x-w*.5,b,e,a,w,sway)
   shape(c,sp,y.stripe)
   if y.twins:
    d=stripe_path(x-w*.5-9,b,e,a,3.8*factor,sway)
    shape(c,d,y.accent)
  # Selective shadow under the band. The dropped ribs stay brighter on top.
  rr(c,b-37,-128,L+80,270,0,grad(0,-84,0,79,
      [(WHITE,.085),(WHITE,0),(y.deep,0),(y.deep,.21)],[0,.14,.67,1]))
  for edge in (l,r):shape(c,path([edge[0],cubic(edge)]),y.deep,.11,34)
  for edge in (l,r):shape(c,path([edge[0],cubic(edge)]),y.deep,.09,27)
 rib(c,l,y);rib(c,r,y)
def space(body):
 h,q=body.pelvis,body.chest
 length=hypot(q.x-h.x,q.y-h.y)
 return h.x,h.y,body.angle,length,20.,length-26.
def coat(c,body,k=Knit()):
 x,y,angle,L,b,e=space(body)
 a=body.arch
 outline,l,r=main_shape(b,e,a)
 with move(c,x,y,1,angle):
  def paint(yarn):
   yarn_pass(c,body,L,k,a,yarn,b,e,outline,l,r,body.drive*1.6*body.recoil)
  if k.second is None or k.wave<=0:paint(k.yarn)
  elif k.wave>=1:paint(k.second)
  else:
   paint(k.yarn)
   d=thread_front(k,b,e)
   seam=side_curve(d,b,e,0,-140,140)
   side=b-85 if k.flip else e+85
   wave=path([seam[0],cubic(seam),(side,165),(side,-165)],True)
   with mask(c,wave):paint(k.second)
 return outline
def stripes(body,k=Knit()):
 # Returning these actual centers allows the closing graphic to reuse
 # the same interval and position before the graphic changes material.
 x,y,a,L,b,e=space(body)
 r=radians(a)
 n=ceil((e-b)/k.gap)+1
 centers=[]
 for i in range(n):
  t=e-k.edge-i*k.gap+k.slip
  if t<b+18:continue
  t-=9
  dy=axis(t,b,e,body.arch)
  centers.append((x+t*cos(r)-dy*sin(r),y+t*sin(r)+dy*cos(r)))
 return centers
