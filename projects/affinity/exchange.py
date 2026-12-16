"""Recompose the second half of a headline against a common baseline.

Two sets of words have exactly the outlines and spacing measured before and
after this brief exchange. The first word is shared, so the phrase changes
into its own answer. A returned bounding box is in the line's coordinates.
"""
from stock import *
from headlines import phrase

MODE='course'
BLU=0xff0f54d6
BEFORE='crop'
AFTER='reflow'

@lru_cache(1)
def words():
 a=phrase(BEFORE)
 b=phrase(AFTER)
 return tuple((a.select(x),b.select(y))for x,y in [('The','The'),('crop','text'),('changes.','reflows.')])

def footing(t):
 # Continuous change in cap height. Use the actual widths of the three letters.
 a,b=words()[0]
 k=(b.ink[2]-b.ink[0])/(a.ink[2]-a.ink[0])
 u=lead(t,1822,1858,.48)
 return u,mix(a.baseline,b.baseline,u),mix(1,k,u),k

def process(t,i,mode='course'):
 if mode=='parallel':return lead(t,1826+(i-1)*3,1848+(i-1)*3,.45)
 if mode=='immediate':return 1 if t>=1837 else 0
 return lead(t,1824+(i-1)*6,1846+(i-1)*6,.46)

@dataclass(frozen=True)
class Sort:
 w:object
 x:float
 y:float
 k:float
 color:int
 motion:float
 @property
 def bounds(self):
  a,b,d,e=self.w.ink
  return (self.x,self.y+(b-self.w.baseline)*self.k,
          self.x+(d-a)*self.k,self.y+(e-self.w.baseline)*self.k)
 def draw(self,c):
  x=self.w.ink[0]
  y=self.w.baseline
  with at(c,self.x,self.y,self.k,0,x,y):
   path(c,self.w.path,self.color,0,1.12*self.motion)

def line(t,mode):
 u,base,k,end=footing(t)
 pair=words()
 labels=[]
 ax=mix(pair[0][0].ink[0],pair[0][1].ink[0],u)
 head=Sort(pair[0][0],ax,base,k,INK,0.)
 labels.append(head)
 prev=head.bounds[2]
 # Measure between inks, including the changing sidebearings either side of
 # the first space. Give a receding word no influence once clear of the slot.
 for i in (1,2):
  a,b=pair[i]
  norm=process(t,i,mode)
  start=a.ink[0]
  finish=b.ink[0]
  gap=mix(start-pair[i-1][0].ink[2],finish-pair[i-1][1].ink[2],u)
  at_x=max(prev+gap,mix(start,finish,u))
  color=INK if i==2 else BLU
  shift=180*norm
  # The period stays in its own run and takes the exact same transform.
  d=1 if mode!='contrary' or i==1 else -1
  outgoing=alpha(color,1-smoothstep(norm,.4,.765))
  incoming=alpha(color,smoothstep(norm,.285,.62))
  t1=Sort(a,at_x,base+d*shift,k,outgoing,4*norm*(1-norm))
  t2=Sort(b,at_x,base+d*(shift-180),k/end,incoming,4*norm*(1-norm))
  if norm<1:labels.append(t1)
  if norm>0:labels.append(t2)
  prev=mix(t1.bounds[2],t2.bounds[2],smoothstep(norm,.38,.76))
 return labels

def smoothstep(x,a,b):
 k=clip((x-a)/(b-a))
 return k*k*(3-2*k)

def perform(c,t):
 labels=line(t,MODE)
 u,base,k,end=footing(t)
 labels[0].draw(c)
 # Even at maximum scale the highest capital clears the top of the course
 # and a descending p clears the lower edge with a 10+ pixel margin.
 with inside(c,(620,base-124,1030,169)):
  for w in labels[1:]:w.draw(c)
