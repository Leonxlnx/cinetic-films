"""Frame text becomes a live contour. Each shaped cluster travels at its own arc length."""
from stock import *
import measure
from banks import Bank, MAIN
from controls import ACTIVE
from headlines import cloud,typographic_ink,phrase,groups,held,middle
from functools import lru_cache as memo
import plate
import binding
import journal
import composition
import impression

TERRA=0xffac472d
BLUE_INK=0xff114bec
MID=915
MIDDLE=540
def crop(t):
 z=slip(t,(1004,1.42),(1119,1.83,.004),(1184,2.52),(1214,2.52),(1253,1))
 x=slip(t,(1004,-364),(1119,-685,-3),(1184,-385*2.52),(1214,-385*2.52),(1253,0))
 y=slip(t,(1004,-206),(1119,-532,-3),(1184,-367*2.52),(1214,-367*2.52),(1253,0))
 return x,y,z
def surface(t):
 # g changes the amplitude of the exact five-node path. Its center of pressure
 # remains in the same part of the reading line.
 a=slip(t,(1000,0),(1021,.225,.009),(1057,.363),(1092,.21),(1120,.453),(1159,.304))
 y=slip(t,(1000,657),(1040,712),(1077,688),(1103,640),(1136,642),(1157,482),(1176,310))
 return y,a

def moving_bank(t):
 w=fade(t,1010,1038)*(1-fade(t,1126,1165))
 return MAIN.transformed(1,112*w*sin((t-1053)*.06)).transformed(3,104*w*sin((t-1029)*.053))
def turn(t):
 return lead(t,1163,1186,.48)
def wave(t,offset=0):
 k=moving_bank(t)
 base,amplitude=surface(t)
 x,y,z=crop(t)
 b=turn(t)
 cx=mix(CX,x+z*MID,b)
 cy=mix(base,y+z*MIDDLE,b)
 sx=mix(max(.00009,amplitude),z,b)
 sy=mix(W/H,z,b)
 theta=.5*pi*(1-b)
 ct,st=cos(theta),sin(theta)
 xx,yx=ct*sx,st*sx
 xy,yy=-st*sy,ct*sy
 d=sk.Matrix.MakeAll(xx,xy,cx-xx*MID-xy*MIDDLE,yx,yy,cy-yx*MID-yy*MIDDLE+offset,0,0,1)
 p=k.clipping(True,-1600,3000,4800+2200/sx)
 p.transform(d)
 return p

def frame_words(t):
 return cloud('wrap',('In Layout,','wrap','your','text'),t,(934,951,958,964),(11,12,11,12),early=6,shift=15)
def box_bounds(t):
 # The labels inside the frame participate in one continuous reduction.
 # Anticipate their true widths. Opening the far handle in advance keeps
 # the same left-to-right tempo as the exchange between the two lines.
 y=slip(t,(918,411),(941,540),(995,540))
 z=slip(t,(931,.83),(937,1.42,.048),(941,1.532),(944,1.491,-.024),
            (952,1.244,-.026),(959,1.095,-.017),(966,1.006,-.003),(978,1))
 l=slip(t,(921,4),(931,254,46),(937,464,16),(943,524,6),(952,588,9),
            (959,696,15),(966,768,4),(978,803),(993,803),(1011,1043))
 r=slip(t,(921,4),(931,254,46),(937,464,16),(943,524,10),(952,656,6),
            (959,744,6),(966,824,1),(978,803),(993,803),(1011,1043))
 w=.5*(r+l)
 x=CX+.5*(r-l)
 h=slip(t,(921,0),(939,138),(979,117))
 return x,y,w,h,z
def draw_box(c,t):
 if not 921<t<1016:return
 x,y,w,h,z=box_bounds(t)
 amt=fade(t,921,931)*(1-lead(t,989,1006,.5))
 color=alpha(ACTIVE,amt)
 white=alpha(WHITE,amt)
 l,r=x-w,x+w
 a,b=y-h,y+h
 size=11.2*fade(t,921,939)
 # The two square-ended text-flow markers are triangles on the live frame.
 if t<1007:
  line(c,l,a,r,a,color,2.8)
  for sx in (l,r):line(c,sx,a,sx,b,color,2.8)
  line(c,x,a,x,a-4.39*size,color,2.5)
  for i,j in [(l,a),(x,a),(r,a),(l,y),(r,y),(l,b),(x,b),(r,b),
              (x,a-4.39*size),(r+2.01*size,b+2.01*size)]:
   circle(c,i,j,size,white)
   circle(c,i,j,size,color,2.6)
  if t>930:
   for mx,my in [(l,y-.58*h),(r,y+.58*h)]:
    tri=[(mx-size,my-.97*size),(mx+1.04*size,my),(mx-size,my+.97*size)]
    points(c,tri,white)
    points(c,tri,color,2.65)
 if t<=1000:
  reach=mix(w-size,CX+14,lead(t,990,1000))
  line(c,x-reach,b,x+reach,b,ACTIVE,2.65,False)
def seed(c,t):
 draw_box(c,t)
 if t>933:
  x,y,w,h,z=box_bounds(t)
  with inside(c,(x-w+17,y-h+10,2*w-34,2*h-20)):
   v=frame_words(t)
   with at(c,CX,y,z,0,CX,CY):
    typographic_ink(c,v,[tint(TERRA,INK,fade(t,972,995)),INK,INK,BLUE_INK],style='appear')

# Extra arc length in pixels at marked left bearings. The flat heading has
# normal spacing. Its gap between the r and the second t must stay open in
# the upstroke. See leading.py for the stroke-to-stroke measurements.
BEARINGS={
 'wrap':((1,1.4),(3,8.5),(4,2.1),(8,.9),(11,1.6),(12,3.5),(13,1.1),(16,8.4),(21,19.),(24,3.2)),
 'bend':((1,1.1),(7,7.8),(8,2.4),(11,3.4),(13,4.2))}
@lru_cache(120)
def compensation(name,index):
 steps=BEARINGS[name]
 return sum(v for i,v in steps if i<=index)-sum(v for i,v in steps)*.5

@dataclass
class Guide:
 t:float
 def __post_init__(self):
  self.k=moving_bank(self.t)
  base,amp=surface(self.t)
  self.amplitude=amp
  self.base=base-slip(self.t,(1000,117),(1039,162),(1084,171),(1116,191),(1159,173))
  self.xs=np.linspace(-160,2080,211)
  us=H*(1-self.xs/W)
  ys=(self.k.mesh(us)-MID)*amp
  ds=np.hypot(self.xs[1:]-self.xs[:-1],ys[1:]-ys[:-1])
  lengths=np.concatenate(([0.],np.cumsum(ds)))
  self.length=lengths-np.interp(CX,self.xs,lengths)
 def locate(self,center):
  x=np.interp(center-CX,self.length,self.xs)
  ysrc=H*(1-x/W)
  y=self.base+(self.k.x(ysrc)-MID)*self.amplitude
  angle=atan2(-self.k.dx(ysrc)*self.amplitude*H/W,1)*180/pi
  return float(x),float(y),float(angle)
 def clearance(self,name,index):
  return compensation(name,index)*(fade(self.t,1000,1025)if name=='wrap' else 1)
 def perform(self,c,name,alt=False,in_water=False):
  source=phrase(name)
  for gl in source.clusters:
   if gl.path.isEmpty():continue
   p=gl.left+.5*gl.advance
   px,py,thet=self.locate(p+self.clearance(name,gl.start))
   # Words pass behind the moving picture from left to right. The next line
   # inherits the same velocity at the same location along the contour.
   if name=='wrap':
    q=lead(self.t,1073+p*.0065,1086+p*.0065,.60)
    if q>=1:continue
    shift=310*q
    opacity=1-fade(q,.57,.99)
    col=tint(BLUE_INK,INK,fade(self.t,1007,1037)) if gl.start>=source.text.index('text') else INK
    focus=q*1.35 if impression.wet_ink(self.t) else q*4
    if in_water:
     opacity=impression.reversal(q)
     if not opacity:continue
     col=MILK
     focus=q*1.35
   else:
    q=lead(self.t,1083+p*.0065,1099+p*.0065,.34)
    if q<=0:continue
    e=lead(self.t,1159+p*.0028,1168+p*.0028,.61)
    if e>=1:continue
    shift=-132*(1-q)-224*e
    opacity=(q**1.52)*(1-e)
    col=tint(INK,BLUE_INK,fade(self.t,1110,1138)) if gl.start>=source.text.index('bend') else INK
    focus=(1-q)*4.7+4*e
   with at(c,px,py+shift,1,thet,p,CY):
    path(c,gl.path,alpha(col,opacity),blur=focus)

@memo(8)
def line_runs(mode):
 rows=journal.layout(MAIN,mode)
 return tuple([w for r in rows if r.column for w in r.words])
def column_reflow(c,t):
 prior=line_runs('square')
 final=line_runs('tight')
 for n,(a,b)in enumerate(zip(prior,final)):
  assert a.text==b.text
  dx=b.left-a.left
  dy=b.baseline-a.baseline
  lag=(a.baseline-404)*.012
  if abs(dy)<.003:
   more(c,a,journal.ARTICLE,dx*lead(t,1196+lag,1206+lag,.4))
  else:
   out=fade(t,1192+lag,1198+lag)
   inc=fade(t,1203+lag,1213+lag)
   more(c,a,alpha(journal.ARTICLE,1-out),-6*out,-3*out)
   more(c,b,alpha(journal.ARTICLE,inc),6*(1-inc),5*(1-inc))

def metal(c,t):
 x,y,z=crop(t)
 with at(c,x,y,z):
  if 1184<=t<=1214:plate.register(c,2,sharp=True)
  else:plate.place(c,2,sharp=True)
def body(c,t):
 x,y,z=crop(t)
 with at(c,x,y,z):
  if t>1211:
   journal.furniture(c)
   for r in journal.layout():
    if r.column==0:ink(c,r.run,journal.ARTICLE)
  if t<1192:
   for r in journal.layout(MAIN,'square'):
    if not r.column:continue
    amount=lead(t,1169+(r.y-404)*.017,1182+(r.y-404)*.017,.39)
    more(c,r.run,alpha(journal.ARTICLE,amount),-36*(1-amount))
  elif t<1218:
   if measure.MODE=='prior':column_reflow(c,t)
   else:measure.typeset(c,t)
  else:
   for r in journal.layout():
    if r.column:ink(c,r.run,journal.ARTICLE)
def contour(t):
 if impression.active(t):
  return impression.bend(Guide(t),surface(t)[0])
 return wave(t)

def immersion(c,p,t,alt=False):
 with inside(c,p):
  Guide(t).perform(c,'wrap',alt,True)

def dry_ink(c,p,t,alt=False):
 g=Guide(t)
 with inside(c,p,True):
  if t<1099:g.perform(c,'wrap',alt)
  if t>=1080:g.perform(c,'bend',alt)

def setting(c,t,alt=False):
 c.clear(MILK)
 p=contour(t)
 if t>=1162:
  with inside(c,p,True):body(c,t)
 with inside(c,p):
  if t<1034:
   with inside(c,wave(t,lead(t,1004,1034,.49)*742),True):
    metal(c,t)
  else:metal(c,t)
 if impression.wet_ink(t):immersion(c,p,t,alt)
 if t<1168:
  path(c,p,alpha(ACTIVE,1-fade(t,1028,1064)),2.65)
 if t<1007:draw_box(c,t)
 if t<1178:dry_ink(c,p,t,alt)
 if t>=1138:
  composition.show_wrap(c,t)
 if t>1225:
  with at(c,*crop(t)):journal.gutter(c,weight=lead(t,1225,1253))
def show(c,t,alt=False):
 if t<915:binding.show(c,t,alt)
 elif t<954:binding.hierarchy(c,t,alt,seed)
 elif t<=1000:
  c.clear(MILK);seed(c,t)
 else:setting(c,t,alt)
