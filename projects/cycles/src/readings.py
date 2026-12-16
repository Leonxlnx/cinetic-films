"""Exact path intersections to choose the last readable pose before a physical cover enters."""
from ink import *
import opening,triage,merge,intercom,news,reply
from countertest import transform,move,scale,rotation
from plates import along,brand_shape
def contact(text,covers):
 for path in covers:
  if not sk.Op(text,path,sk.PathOp.kIntersect_PathOp).isEmpty():return True
 return False
def centered(text,x,y,z,dx=0.,dy=0.):
 return transform(text.path,move(x+dx,y+dy)@scale(z)@move(-x,-y))
def invite(f):
 p=ease(f,267.,301.);q=ease(f,305.,333.)
 ink=centered(opening.PROMISE,X,Y,1.-.172*p-.035*q,0.,-308.*p-19.*q)
 a=ease(f,266.,299.);b=ease(f,305.,340.)
 l=mix(opening.ONCE.ink[0],218.,a)-284.*b
 r=mix(opening.ONCE.ink[2],W-218.,a)+284.*b
 top=644.-213.*a-492.*b
 h=3.+a**1.36*889.+b*484.
 return [contact(ink,[pathrect(l,top,r-l,h,min(44.,h*.5))])]
def carried(f):
 p=ease(f,853.,878.)
 switch=ease(f,848.,883.)
 edge=1260.-switch*1420.
 out=[]
 for text in [merge.FIRST,merge.KEEPS,merge.SUPPORT]:
  shape=centered(text,X,Y,1.-.083*p,0.,-86.*p)
  out.append(shape.computeTightBounds().bottom()>=edge-21.)
 return out
def support(f):
 depart=ease(f,1976.,1999.)
 text=centered(intercom.HEAD,X,Y,1.,0.,-89.*depart)
 u=ease(f,1945.,1987.)
 h=intercom.TRACK_H+1390.*ease(f,1963.,2002.)
 right=mix(intercom.TRACK_X+71.,2010.,u)
 left=mix(intercom.TRACK_X-71.,-189.,u)
 center=intercom.TRACK_Y-180.*ease(f,1956.,2002.)
 rad=mix(42.,0.,ease(f,1950.,1990.))
 return [contact(text,[pathrect(left,center-.5*h,right-left,h,rad)])]
def gates(f):
 if f<2356:return []
 result=[]
 for i in range(3):
  section=reply.plate_at(f,i)
  if section is not None:result.append(section[2])
 return result
def lettering(f):
 every=centered(news.EVERY,X,573.,118./238.,news.LIFT.anchor()[0]-X,news.LIFT.anchor()[1]-573.)
 return [news.PRINT.path,every]+[item.path for item in news.GOOD]
def breakin(f):
 cover=gates(f)
 return [contact(ink,cover) for ink in lettering(f)]
def hidden(f):
 cover=gates(f)
 out=[]
 for ink in lettering(f):
  shape=sk.Path(ink)
  for q in cover:shape=sk.Op(shape,q,sk.PathOp.kDifference_PathOp)
  out.append(shape.isEmpty())
 return out
def waves(fn,a,b):
 starts=[None]*len(fn(a))
 for f in range(a,b):
  hits=fn(f)
  for i,q in enumerate(hits):
   if starts[i] is None and q:starts[i]=f
 return starts
def clearances():
 # Keep the whole mark within a moving edge. The camera is rigid, so compare all four
 # distances in the local coordinates of the cut. Include both shutter extremes.
 from exposure import shutter
 audit=[]
 for i in range(3):
  margins=[]
  born=2356.+2.*i
  for index in range(int(born)+2,2397):
   span=shutter(index)
   for dt in ((0.,) if span<.004 else (-.5*span,0.,.5*span)):
    f=index+dt
    _,_,size,angle=news.mark(f,i)
    posed=transform(brand_shape(i),rotation(-45.+angle)@scale(size/100.))
    l,t,r,b=pathbounds(posed)
    w,up,down=reply.opening_sizes(f,born,i,ease(f,born,born+30.))
    axes=[along(*news.mark(f,k)[:2],X,news.REPLY_Y) for k in range(3)]
    left=abs(axes[i]-axes[i-1])*.5 if i else 1500.
    right=abs(axes[i+1]-axes[i])*.5 if i<2 else 1500.
    margins.append((min(up+t,down-b,min(w,left)+l,min(w,right)-r),f))
  minimum,when=min(margins)
  audit.append(dict(min_pixels=round(minimum,3),time=round(when,4)))
 return audit
if __name__=='__main__':
 guard.budget(proj,10)
 info={}
 for fn,first,last in [(invite,304,339),(carried,855,879),(support,1969,2001),
    (breakin,2356,2390),(hidden,2356,2390)]:
  info[fn.__name__]=waves(fn,first,last)
 info['mark_clearance']=clearances()
 print(info)
 (proof/'overlap.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
