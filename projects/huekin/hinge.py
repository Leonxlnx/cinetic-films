"""The counters. Two interlocking layers trimmed by an arch and its inverse."""
from identity import *

def die(x,y,w,b=1200,r=170,side=1,skew=0):
 # Cut against the actual shoulder of the arch, with one straight land.
 k=x+w
 return path((x,b),(x,y+r),(x,y+.39*r,x+.28*w,y,k,y),(k,b)) if side==1 else path(
     (x, b),(x,y),(x+.72*w,y,k,y+.39*r,k,y+r),(k,b))
def wing(x,y,w,h,top=True,k=.58):
 # The pressure face of one half of Huekin. A mirrored pair makes a counter.
 bottom=-80 if top else 1160
 sign=1 if top else -1
 return path((x,bottom),(x,y),(x+w*k,y,x+w,y-sign*h*(1-k),x+w,y-sign*h),(x+w,bottom))
def notch(x0,x1,y0,y1,top=True,d=.58):
 # One precise dividing curve. The outside edge is shared by the two readings.
 edge=-300 if top else 1380
 return path((-500,edge),(-500,y0),(x0,y0),
  (x0+(x1-x0)*d,y0,x1-(x1-x0)*d,y1,x1,y1),(2500,y1),(2500,edge))
def terminal(x,y,w,h,direction=1,k=.552):
 return path((x,y),(x+direction*w*k,y,x+direction*w,y+h*(1-k),x+direction*w,y+h),
             (x+direction*w,y+h*(1+k),x+direction*w*k,y+2*h,x,y+2*h))
def gradient(c,rect,colors,stops=None,vert=False):
 l,t,r,b=rect;blk=linear_fill((l,t,l if vert else r,b if vert else t),colors,stops)
 block(c,l,t,r,b,blk)
def cutout(c,bg,fg,pen):
 # Ground, ink and locally reversed lettering. Draw the whole run at each
 # boundary to keep letterspacing and the holes of letters registered.
 canvas(c,bg.field)
 pen(bg.ink)
 for shape,style in fg:
  with clip(c,shape):
   canvas(c,style.field)
   pen(style.ink)
def overlay(c,mask,fn,rev=False):
 with clip(c,mask,rev):fn()
def axis_guides(c,x,y,width,offset=0):
 line(c,x,y,x+width,y,BERRY,1)
 for i in range(41):
  centerx=x+i*width/40
  line(c,centerx,y,centerx,y+20*(1 if i%5==0 else .5),BERRY,1)
def coved(l,t,r,b,rx,ry=None,orient='nw'):
 if ry is None:ry=rx
 w,h=r-l,b-t
 x=min(rx,w);y=min(ry,h)
 p=path((0,h),(0,y),(0,(1-K)*y,(1-K)*x,0,x,0),(w,0),(w,h))
 if 'e' in orient:p=affine(p,w,0,-1,0,zy=1)
 if 's' in orient:p=affine(p,0,h,1,0,zy=-1)
 return shifted(p,l,t)
def bend(x,y,w,h,rot=0):
 p=path((0,h),(0,h*(1-K),w*(1-K),0,w,0),(w,h))
 return affine(p,x,y,1,rot)
def portal(l,t,r,b,k=1):
 # Asymmetrical arch with the turn of the 'h' in the identity.
 w=r-l
 h=min(w*.76,b-t)
 return path((l,b),(l,t+h),(l,t+h*(1-k*.63),l+w*(1-k*.51),t,r,t),(r,b))
def transit(order,f):
 for (t,p),(u,q) in zip(order,order[1:]):
  if f<=u:return p.towards(q,s(f,t,u))
 return order[-1][1]
def outline(c,shape,progress,ink,w=3,begin=0,opacity=1,reverse=False):
 m=sk.PathMeasure(shape,False,4)
 n=m.getLength()
 if reverse:begin,progress=1-progress,1-begin
 line=sk.Path()
 if progress>begin and m.getSegment(clamp(begin)*n,clamp(progress)*n,line,True):colorpath(c,line,ink,opacity,w)
def shape_lerp(a,b,t):
 assert a.countVerbs()==b.countVerbs()
 p=sk.Path()
 for (v,A),(w,B) in zip(a,b):
  assert v==w
  points=[(blend(x[0],y[0],t),blend(x[1],y[1],t)) for x,y in zip(A,B)]
  if v==sk.Path.kMove_Verb:p.moveTo(*points[0])
  if v==sk.Path.kLine_Verb:p.lineTo(*points[-1])
  if v==sk.Path.kQuad_Verb:p.quadTo(*(z for q in points[1:] for z in q))
  if v==sk.Path.kCubic_Verb:p.cubicTo(*(z for q in points[1:] for z in q))
  if v==sk.Path.kClose_Verb:p.close()
 return p
def label(c,text,x,y,col,scale=1,a=1):
 write(c,text,31*scale,x,y,col,485,tr=-.011,a=a)
def corner(c,x,y,l,w,col,ang=0):
 with local(c,x,y,1,ang):
  colorpath(c,sk.Path().moveTo(0,l).lineTo(0,0).lineTo(l,0),col,1,w)
def frame_marks(c,l,t,r,b,col,progress=1,gap=0):
 ll=16+9*progress;w=3
 for x,y,angle in [(l-gap,t-gap,0),(r+gap,t-gap,90),(r+gap,b+gap,180),(l-gap,b+gap,270)]:
  corner(c,x,y,ll*progress,w,col,angle)
def selection(c,l,t,r,b,col,light,width=2.2,k=1):
 block(c,l,t,r,b,col,1,1,width)
 for x,y in [(l,t),(l,b),(r,t),(r,b)]:
  a=7.8*k
  block(c,x-a,y-a,x+a,y+a,light,2)
  block(c,x-a,y-a,x+a,y+a,col,2,1,width)
def shape_stretch(x1,x2,mid,y,r=88):
 p=sk.Path().moveTo(x1,1450).lineTo(x1,y+r)
 p.cubicTo(x1,y+r*(1-K),x1+(mid-x1)*(1-K),y,mid,y)
 p.cubicTo(mid+(x2-mid)*K,y,x2,y+r*(1-K),x2,y+r)
 return p.lineTo(x2,1450).close()
def power(x):return x*x*(3-2*x)
def serifless(c,g,x,y,col):
 with local(c,x,y):colorpath(c,g.path,col)
