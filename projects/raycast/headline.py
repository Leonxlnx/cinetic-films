"""HarfBuzz glyph runs staged in deliberate groups with measured counters."""
from typeplay import *
from dataclasses import dataclass

@dataclass(frozen=True)
class Glyph:
 ch:str
 index:int
 path:object
 x:float
 y:float
 w:float
 h:float
 @property
 def cx(self):return self.x+self.w*.5
 @property
 def cy(self):return self.y+self.h*.5
 @property
 def right(self):return self.x+self.w
 @property
 def bottom(self):return self.y+self.h
@dataclass(frozen=True)
class Phrase:
 glyphs:tuple
 w:float
 h:float
 ascent:float
 x:float
 y:float
 base:float
 def one(self,k):
  return next(g for g in self.glyphs if g.index==k)
 def piece(self,a,b=None):
  return tuple(g for g in self.glyphs if g.index>=a and (b is None or g.index<b))
 def show(self,c,a=0,b=None,x=0,y=0,k=PEN):
  with move(c,x,y):
   for g in self.piece(a,b):shape(c,g.path,k)
 @property
 def right(self):return self.x+self.w

@memo(64)
def phrase_run(line,z=76,wt=515,sp=-.045,x=960,y=540,tail=0):
 sf,hbtype,m=fontface(FAMILY,wt,14)
 b=hb.Buffer()
 b.add_str(line)
 b.guess_segment_properties()
 hb.shape(hbtype,b,{'kern':True,'liga':True})
 glyphs=[q.codepoint for q in b.glyph_infos]
 assert all(glyphs)
 paths=sf.getPaths(glyphs)
 advance=0
 outline=P()
 runs=[]
 for p,v,info in zip(paths,b.glyph_positions,b.glyph_infos):
  if p is not None and not p.isEmpty():
   at=p.computeTightBounds()
   if at.width()>0 and at.height()>0:
    letter=convert(p,advance+v.x_offset,-v.y_offset)
    outline.addPath(letter)
    runs.append((line[info.cluster],info.cluster,letter))
  advance+=v.x_advance+sp*m
 box=outline.computeTightBounds()
 s=z/m
 left=x-.5*(s*box.width()+tail)
 top=y-.5*s*box.height()
 base=top-s*box.top()
 groups=[]
 for letter,index,p in runs:
  path=convert(p,left-s*box.left(),base,s)
  r=path.computeTightBounds()
  groups.append(Glyph(letter,index,path,r.left(),r.top(),r.width(),r.height()))
 return Phrase(tuple(groups),box.width()*s,box.height()*s,-box.top()*s,left,top,base)

def slogan():
 return phrase_run('Responsive illustration',76,512,-.043,960,540,31)
def cap(q=None):
 q=slogan()if q is None else q
 return q.right+19,q.base-9.,11.

@memo(2)
def inside(i):
 # Recover the enclosed counter of this particular lowercase o. A small
 # disk whose perimeter is completely in the ink leaves just the hole.
 g=slogan().one(i)
 assert g.ch=='o'
 disk=P().addCircle(g.cx,g.cy,min(g.w,g.h)*.43)
 return sk.Op(disk,g.path,sk.PathOp.kDifference_PathOp)

@memo(2)
def spokes(i):
 # Solve the radial distance to the true outline, rather than assuming
 # a circular counter. The narrow cross-section is 13.45 px, the longer
 # one 14.40. Store the unscaled unit vectors and the measured lengths.
 g=slogan().one(i)
 p=inside(i)
 samples=[]
 n=48
 for k in range(n):
  angle=tau*k/n
  dx,dy=cos(angle),sin(angle)
  lo,hi=0.,min(g.w,g.h)*.465
  for _ in range(17):
   r=(lo+hi)*.5
   if p.contains(g.cx+dx*r,g.cy+dy*r):lo=r
   else:hi=r
  samples.append((dx,dy,(lo+hi)*.5))
 return tuple(samples)

def aperture(i,x,y,r,circular):
 if circular>=.9999:return P().addCircle(x,y,r)
 if circular<=.0001 and abs(r-14)<.002:
  g=slogan().one(i)
  return convert(inside(i),x-g.cx,y-g.cy)
 points=[]
 for dx,dy,m in spokes(i):
  s=r*lerp(m/14,1,circular)
  points.append((x+dx*s,y+dy*s))
 segments=[points[0]]
 for j in range(len(points)):
  a,b,d,e=(points[(j+k)%len(points)]for k in (-1,0,1,2))
  first=tuple(b[k]+(d[k]-a[k])/6 for k in (0,1))
  second=tuple(d[k]-(e[k]-b[k])/6 for k in (0,1))
  segments.append((*first,*second,*d))
 return path(segments,True)

if __name__=='__main__':
 q=slogan()
 print(q.x,q.right,q.y,q.base,'period',cap())
 print([(g.ch,g.index,round(g.cx),round(g.cy),round(g.w),round(g.h)) for g in q.glyphs])
 g=q.one(4)
 for v,p in g.path:
  if v==sk.Path.kMove_Verb:print('move',p)
 s,c=dest(W,H,CREAM)
 q.show(c)
 dot(c,*cap(),FLAME)
 write_snapshot(s,D/'proof/slogan.png')
