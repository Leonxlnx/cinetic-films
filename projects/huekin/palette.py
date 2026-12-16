"""Huekin's working sRGB model. All ratio decisions use unrounded WCAG values."""
from math import *
from dataclasses import dataclass
from functools import lru_cache

BOOK=0xfff8ec
CHALK=0xfffdfb
BLANC=0xffffff
BERRY=0x420a29
BILBERRY=0x260d31
NIGHT=0x220f28
BEET=0x72013a
POP=0xf73875
PINK=0xffa6ca
BLUSH=0xffd0e8
LIGHT=0xffdcea
PEAR=0xdff596
AUBERGINE=0x4c183b
TOAST=0xff8e47
IRIS=0x4221ac
PERI=0xccbdff
POOL=0x81ead4
SPRUCE=0x00483f
CORN=0xffcd6d
OLD=0x730d39

def clamp(a,lo=0.,hi=1.):return min(hi,max(lo,a))
def blend(a,b,t):return a+(b-a)*t
def rgb(v):return (v>>16&255,v>>8&255,v&255)
def u24(r,g,b):return round(clamp(r,0,255))*65536+round(clamp(g,0,255))*256+round(clamp(b,0,255))
def web(v):return '#%06X'%v
def tolin(t):return t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4
def fromlin(t):return 12.92*t if t<=.0031308 else 1.055*(t**(1/2.4))-.055
LUT=tuple(tolin(i/255.) for i in range(256))
@lru_cache(maxsize=16384)
def light(v):
 r,g,b=rgb(v)
 return .2126*LUT[r]+.7152*LUT[g]+.0722*LUT[b]
def ratio(a,b):
 x,y=light(a)+.05,light(b)+.05
 return max(x,y)/min(x,y)
def dark_or_light(v,wanted=4.5):
 # Neutral ink for the changing control surface, separate from the sample.
 if ratio(BERRY,v)>=wanted:return BERRY
 if ratio(BOOK,v)>=wanted:return BOOK
 return 0 if ratio(0,v)>=ratio(BLANC,v) else BLANC
@lru_cache(maxsize=16384)
def quantized_signal(value):
 # Additional preview check for solid fields on the linked hue ramp.
 # Project to ideal, rounded, limited-range Rec.709 codes and back to
 # 8-bit RGB. This does not model compression, edges or a display.
 r,g,b=rgb(value)
 y=.2126*r+.7152*g+.0722*b
 y1=round(y*219/255)*255/219
 b1=y1+round((b-y)*224/255/1.8556)*1.8556*255/224
 r1=y1+round((r-y)*224/255/1.5748)*1.5748*255/224
 return u24(r1,(y1-.2126*r1-.0722*b1)/.7152,b1)
def change(a,b,t):
 if t<=0:return a
 if t>=1:return b
 return u24(*(blend(x,y,t) for x,y in zip(rgb(a),rgb(b))))
@lru_cache(maxsize=16384)
def lab(v):
 r,g,b=map(LUT.__getitem__,rgb(v))
 l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3)
 m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3)
 s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
 return (.2104542553*l+.793617785*m-.0040720468*s,
         1.9779984951*l-2.428592205*m+.4505937099*s,
         .0259040371*l+.7827717662*m-.808675766*s)
def linear(L,a,b):
 l=(L+.3963377774*a+.2158037573*b)**3
 m=(L-.1055613458*a-.0638541728*b)**3
 s=(L-.0894841775*a-1.291485548*b)**3
 return (4.0767416621*l-3.3077115913*m+.2309699292*s,
         -1.2684380046*l+2.6097574011*m-.3413193965*s,
         -.0041960863*l-.7034186147*m+1.707614701*s)
def color(L,a,b):
 x=linear(L,a,b)
 if min(x)<-1.e-7 or max(x)>1.0000001:
  u,v=0.,1.
  for i in range(11):
   q=(u+v)/2
   p=linear(L,q*a,q*b)
   if min(p)<0 or max(p)>1:v=q
   else:u=q
  x=linear(L,u*a,u*b)
 return u24(*(fromlin(c)*255. for c in x))
def glide(a,b,t):
 if t<=0:return a
 if t>=1:return b
 return color(*(blend(x,y,t) for x,y in zip(lab(a),lab(b))))
def note(v):return f'{ratio(*v):.2f}∶1'
@dataclass(frozen=True)
class Pair:
 ink:int
 field:int
 @property
 def value(self):return ratio(self.ink,self.field)
 @property
 def readout(self):return f'{int(self.value*100)*.01:.2f}:1'
 @property
 def space(self):return log(self.value)/log(21)
 def reach(self,target=4.5,lock='field',check_signal=False):
  if lock not in ('field','ink'):raise ValueError('Unknown pin')
  fixed,moving=(self.field,self.ink) if lock=='field' else (self.ink,self.field)
  def passes(v):
   if ratio(v,fixed)<target:return False
   return (not check_signal or
           ratio(quantized_signal(v),quantized_signal(fixed))>=target)
  if passes(moving):return self
  # First passing lightness along the chosen light/dark branch, keeping hue.
  # The seeded swatches are in gamut. Restore chroma as lightness permits.
  start,a,b=lab(moving)
  floor=0. if passes(0) else 1.
  if floor and not passes(BLANC):raise ValueError("No solid-color solution for this target.")
  lo,hi=0.,1.
  def at(u):
   t=blend(start,floor,u)
   q=1+1.50*sin(pi*u)
   return color(t,a*q,b*q)
  result=at(hi)
  for _ in range(17):
   p=(lo+hi)*.5
   c=at(p)
   if passes(c):hi=p;result=c
   else:lo=p
  out=Pair(result,self.field) if lock=='field' else Pair(self.ink,result)
  assert out.value>=target
  return out
 def towards(self,other,t):return Pair(glide(self.ink,other.ink,t),glide(self.field,other.field,t))
 def __iter__(self):return iter((self.ink,self.field))
 def summary(self):return (web(self.ink),web(self.field),self.value,self.readout)
FIRST=Pair(LIGHT,OLD)
LOST=Pair(LIGHT,PINK)
FIXED=LOST.reach()
WHITE=Pair(BLANC,PINK)
PAPER=WHITE.reach(lock='ink')
OTHER=Pair(BLANC,0xc0adff).reach(lock='ink')
if __name__=='__main__':
 assert light(0)==0 and light(BLANC)==1 and ratio(0,BLANC)==21
 for p in (FIRST,LOST,FIXED,WHITE,PAPER,OTHER,Pair(BERRY,PINK),Pair(BERRY,PERI),Pair(SPRUCE,POOL),Pair(BERRY,BOOK),Pair(BLANC,POP)):print(p.summary())
