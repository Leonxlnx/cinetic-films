"""Two early pieces of iron. Use real letter edges and their exact destinations."""
from paper import *

AMOUNT=1.
UNTIL=1689.
@memo(2)
def lead_indices(style=0):
 import ironwork
 strokes=ironwork.trusses(style)[0].mean(axis=1)
 pick=[]
 # Last strip of the upper arm of E, and the last 6 px of the final upright.
 for p in ((797.75,525.5),(1109.,569.5)):
  d=np.linalg.norm(strokes-p,axis=1)
  j=int(np.argmin(d))
  if d[j]>1.:raise ValueError(('Missing first member',p,float(d[j])))
  pick.append(j)
 return tuple(pick)
def suppressed(group,f,style):
 if AMOUNT and f<UNTIL:group[list(lead_indices(style))]=-1
def trajectory(f,index,style=0):
 import ironwork as iron
 j=lead_indices(style)[index]
 src=iron.trusses(style)[0][j]
 a0,b0,_=iron.drawing_origin()
 a,b=iron.extents(f)
 center=src.mean(axis=0)+[a-a0,b-b0]
 start=1609 if index==0 else 1629
 duration=1677-start
 progress=unit((f-start)/duration)
 t=soft(progress)
 # Hinge on a letter edge, then rise into a deeper plane. The second release
 # is shorter and slightly later, with a different roll and direction.
 rise=(.46*t+.54*t*t)*AMOUNT
 if index==0:
  center+=np.asarray([-14*t,-12*rise])
  angle=1.03*t
 else:
  center+=np.asarray([19*t,13*rise])
  angle=.49*t
 length=lerp(np.linalg.norm(src[1]-src[0]),23. if index==0 else 17.,t)
 dx=.5*length*math.cos(angle);dy=.5*length*math.sin(angle)
 stroke=center+np.array(((-dx,-dy),(dx,dy)))
 w=lerp(1.42,2.7,t)
 ink=lerpk(INK,0x405352,t)
 alpha=step(f,start,start+6,soft)
 if f>1675:
  p,ws,flight,z=iron.projection(f,style)
  join=step(f,1675,UNTIL,soft)
  stroke=stroke*(1.-join)+p[j]*join
  w=lerp(w,ws[j],join)
  ink=lerpk(ink,0x132331,join)
 return stroke,w,ink,alpha
def early(c,f,style=0):
 if not AMOUNT or f<=1609 or f>=UNTIL:return
 for index in (0,1):
  xy,w,col,alpha=trajectory(f,index,style)
  if alpha<=0:continue
  p=ink(col,alpha,w)
  p.setStrokeCap(sk.Paint.kButt_Cap)
  c.drawLine(*xy[0],*xy[1],p)


