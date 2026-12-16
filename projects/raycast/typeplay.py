"""Measured typography. All offsets are physical advances or true ink bounds.

A word occupies one object. Keep the final outlines at the chosen type
size when a neighboring image grows. Multiple groups retain one baseline.
"""
from paint import *
from brand import *
from dataclasses import dataclass

@dataclass(frozen=True)
class Word:
 title:str
 path:object
 w:float
 y0:float
 y1:float
 advance:float
 left:float
 def draw(self,c,x,y,align=0,k=PEN,o=1):
  with move(c,x-self.w*align,y):
   shape(c,self.path,k,o)
 def set(self,c,x,y,align=.5,k=PEN,o=1):
  self.draw(c,x,y-(self.y0+self.y1)/2,align,k,o)
 def reveal(self,c,x,y,v,align=.5,k=PEN,dir=1,raise_by=9):
  if v<=0:return
  left=x-align*self.w
  width=(self.w+5)*sat(v)
  start=left-2 if dir>0 else left+self.w+2-width
  with cropped(c,start,y+self.y0-14,width,self.y1-self.y0+28):
   self.draw(c,x+(1-v)*raise_by*dir,y,align,k)

@memo(512)
def word(t,z=64,wt=LETTER_WEIGHT,ls=-.035,f=FAMILY,opt=14):
 p,l,m=run(t,f,wt,ls,opt)
 b=p.computeTightBounds()
 s=z/m
 return Word(t,convert(p,-b.left()*s,0,s),b.width()*s,b.top()*s,b.bottom()*s,l*z,b.left()*s)
def baseline(y,*words):
 return y-(min(w.y0 for w in words)+max(w.y1 for w in words))/2
def layout(x,y,gap,p,q,tail=0):
 span=p.w+gap+q.w+tail
 base=baseline(y,p,q)
 return x-span*.5+p.w,x-span*.5+p.w+gap,base
def phrase(c,x,y,gap,p,q,tail=0,k=PEN):
 left,right,base=layout(x,y,gap,p,q,tail)
 p.draw(c,left,base,1,k)
 q.draw(c,right,base,0,k)
 return left,right,base
def show_widths(c,title,t,labels,y,z=58):
 # Stationary, aligned type samples for isolated art-direction boards.
 parts=[word(label,z)for label in labels]
 g=22
 length=sum(a.w for a in parts)+g*(len(parts)-1)
 x=960-length/2
 b=baseline(y,*parts)
 for p in parts:
  p.draw(c,x,b)
  x+=g+p.w
