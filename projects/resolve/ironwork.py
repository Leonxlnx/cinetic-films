"""The second request becomes its own structural drawing.

Every visible iron member has a specific part of the letterpress to come
from. The little dot of type and the antenna share their own trajectory.
"""
from paper import *
from sheet import CAPSULE,APP,span,stem
from elevation import tick,BASE,METRE
from iron import network,tower,NIGHT,SLATE,FOIL
from collections import defaultdict
import heapq
import tips
import elevation as graph

SIZE=65.
WEIGHT=445
TRACK=-1.05
PIVOT='Eiffel Tower'
SECOND='Add the Eiffel Tower for scale.'
PAD=56.
YLINE=547.
XLINE=960.
TOWER_S=2.445
TOWER_BASE=932.
TOWER_X=960.
MAST=TOWER_BASE-330*TOWER_S
def net_width(s):return tw(s,SIZE,WEIGHT,TRACK)
def drawing_origin(s=PIVOT):
 _,x,y,bb,adv=laid(s,XLINE,YLINE,SIZE,WEIGHT,TRACK)
 return x,y,bb

@memo(1)
def contours():
 # Plain source geometry from the very text on screen, sampled once. Using a
 # typographic stencil here keeps dot detection and the structural start exact.
 x,y,(l,t,r,d)=drawing_origin()
 s,c,img=canvas(1920,1080,k=0)
 label(c,PIVOT,XLINE,YLINE,SIZE,0xffffff,WEIGHT,TRACK)
 left,top,right,bottom=int(l)-4,int(t)-4,int(r)+5,int(d)+5
 mask=np.ascontiguousarray(img[top:bottom,left:right,0]>115,np.uint8)
 n,ids,box1,cents=cv.connectedComponentsWithStats(mask,connectivity=8)
 # The dot on i is the sole small upper component.
 small=sorted([(j,bb[4]) for j,bb in enumerate(box1) if j>0 and bb[2]<16 and bb[3]<16 and bb[1]<21],key=lambda p:-p[1])
 if len(small)!=1:raise RuntimeError(('Could not isolate dot',small,box1[:12]))
 dot_id=small[0][0]
 xy=cents[dot_id];hot=(xy[0]+left+.5,xy[1]+top+.5)
 region=box1[dot_id];rad=(region[2]+region[3])/4
 mask[ids==dot_id]=0
 # Position one run on every stroke at its real height, then partition the fat
 # runs until every principal truss has a piece of the phrase to carry.
 cells=[]
 for row,run in enumerate(mask):
  bounds=np.flatnonzero(np.diff(np.r_[0,run,0]))
  for a,b in bounds.reshape((-1,2)):
   heapq.heappush(cells,(float(a-b),left+float(a),top+row+.5))
 n=len(network())
 if len(cells)>n:raise RuntimeError((len(cells),n))
 while len(cells)<n:
  negw,x,y=heapq.heappop(cells)
  heapq.heappush(cells,(negw*.5,x,y))
  heapq.heappush(cells,(negw*.5,x-negw*.5,y))
 src=np.asarray([[[x,y],[x-w,y]] for w,x,y in cells],np.float64)
 return src,hot,rad
def long_axis(poly):
 # Planar quadrilaterals use the axis through the shorter pair of opposing ends.
 pts=np.asarray(poly,float)
 mid=(pts+np.roll(pts,1,axis=0))*.5
 h=np.linalg.norm(mid[2]-mid[0]);w=np.linalg.norm(mid[3]-mid[1])
 return (mid[[0,2]],w) if h>w else (mid[[1,3]],h)

@memo(3)
def trusses(style=0):
 src,hot,r=contours()
 pairs=[];widths=[];inks=[];marks=[]
 for k,d,pts,bias,level in network():
  if d:q=np.asarray(pts)
  else:q,d=long_axis(pts)
  pairs.append(q)
  widths.append(d*TOWER_S)
  inks.append(k);marks.append((bias,level))
 dst=np.asarray(pairs,np.float64)
 dst[:,:,0]=TOWER_X+TOWER_S*dst[:,:,0]
 dst[:,:,1]=TOWER_BASE-TOWER_S*dst[:,:,1]
 # Keep the direction of every pair consistent before projecting the flight.
 reverse=dst[:,1,0]<dst[:,0,0]
 dst[reverse]=dst[reverse,::-1,:]
 sx,sy=src.mean(axis=1).T
 dx,dy=dst.mean(axis=1).T
 load,reach=np.asarray(marks,float).T
 # Correlate coherent groups by their major axis. The first sort gives the
 # lifted columns a broad diagonal grain. The second keeps the arch together.
 if style==1:
  begin=np.argsort((sx-XLINE)*.64+(sy-YLINE)*3.)
  end=np.argsort((dx-TOWER_X)*.8+(dy-YLINE)*.42)
 else:
  begin=np.argsort((sx-XLINE)+.34*(sy-YLINE))
  end=np.argsort((dx-TOWER_X)+.35*(dy-YLINE))
 src=src[begin[np.argsort(end)]]
 sx,sy=src.mean(axis=1).T
 ff=(sx-XLINE)/199.
 at=(sy-YLINE)/26.
 cut=1658.+13.5*(1.-np.abs(ff))+(1.-at)*3.3
 if style==1:cut=1651.+19.*(.5+ff*.5)+at*4.8
 finish=1748.+load*.8-reach*.044+ff*3
 # Members travel in planes of increasing depth according to their position
 # along the type. The camera, background and full work area stay fixed.
 z=.42+np.cos(sx*.061+at*.7)*.4
 return src,dst,np.asarray(widths),np.asarray(inks),cut,finish,ff,at,z,load,reach
def projection(f,style=0):
 src,dst,widths,inks,start,finish,xs,ys,depth,load,reach=trusses(style)
 u=np.clip((f-start)/(finish-start),0,1)
 # A shoulder in the motion preserves a beat of readable shapes at both ends.
 t=u*u/(u*u+(1.-u)**2)
 p=t[:,None]
 arc=np.sin(t*np.pi)
 angle=arc*(.54+.17*np.tanh(xs))*(ys*.9+np.tanh(xs*4.4))
 if style==1:angle=arc*(.71-.52*ys)*np.sin(xs*2.7+.61)
 centers=(1-p)*src.mean(axis=1)+p*dst.mean(axis=1)
 source=src[:,1,:]-src[:,0,:];goal=dst[:,1,:]-dst[:,0,:]
 spin=np.arctan2(goal[:,1],goal[:,0])
 lengths=np.linalg.norm(goal,axis=1)
 # Rotation in yaw and roll is evaluated before perspective. Project both ends
 # individually, keeping taller braces wider than short pieces of pinwork.
 size=np.linalg.norm(source,axis=1)*(1-t)+lengths*t
 travel=arc*(.66+.48*depth)
 centers[:,0]+=arc*(np.tanh(xs*3.1)*(244+62*ys)+31*ys)
 centers[:,1]+=arc*(ys*145.-52.+(40.*xs))
 if style==1:
  centers[:,0]+=arc*(122.*np.sin(ys*3.+xs*1.6))
  centers[:,1]+=arc*(110.*np.cos(xs*4.-ys*1.7))
 z=arc*(depth-.4)*674
 # A tall iron member leads its rails by a little.
 phi=spin*t+angle
 yaw=arc*xs*1.24
 length=size*(1.+travel*1.81)
 vx=.5*length*np.cos(phi)*np.cos(yaw)
 vy=.5*length*np.sin(phi)
 vz=.5*length*np.cos(phi)*np.sin(yaw)
 center=np.asarray([960,540.])
 vertices=np.empty_like(src)
 depth_scale=1320./(1320.-z)
 for j,d in enumerate([-1.,1.]):
  sc=1320./(1320.-z-d*vz)
  vertices[:,j,:]=center+((centers-center)+d*np.stack([vx,vy],axis=1))*sc[:,None]
 thick=(1-t+np.minimum(widths,14.)*t+travel*.95)*depth_scale
 return vertices,thick,t,z
def dustline(c,f,style=0):
 if f<1654 or f>=1775:return
 src,dst,widths,inks,start,finish,ff,at,z,load,reach=trusses(style)
 pos,ds,t,depth=projection(f,style)
 width_stops=[1.0,1.38,1.83,2.52,3.54,5.1,7.23,11.]
 idx=np.digitize(ds,np.asarray([1.18,1.56,2.12,3.,4.47,6.1,8.35]))
 hot=(load>17)&(t>.16)&(t<.85)
 cold=(depth<-50)&(t>.13)&(t<.9)
 # Thin braces start as ink and separate into three graphite values.
 col=np.where(t<.12,0,np.where(cold,1,np.where(hot,2,3)))
 group=col*8+idx
 tips.suppressed(group,f,style)
 alive=step(f,1654,1668)-step(f,1742,1775)
 for cat in (1,0,3,2):
  for j,w in enumerate(width_stops):
   use=np.nonzero(group==cat*8+j)[0]
   if not len(use):continue
   p=pos[use].reshape(-1,2)
   colr=(INK,0x82948d,BURNT,NIGHT)[cat]
   pen=ink(colr,alive*(.81 if cat==1 else 1.),w)
   pen.setStrokeCap(sk.Paint.kButt_Cap)
   c.drawPoints(sk.Canvas.kLines_PointMode,list(zip(p[:,0].tolist(),p[:,1].tolist())),pen)
 # The fully seated view recovers the small railings, bolts and deck fills.
 if f>=1739:tower(c,TOWER_X,TOWER_BASE,TOWER_S,growth=1,opacity=step(f,1739,1769))
def extents(f):
 a=step(f,1605,1655)
 _,_,bb=drawing_origin(SECOND)
 x0,oy,_=drawing_origin(PIVOT)
 gx,gy,b1=drawing_origin(SECOND)
 x=lerp(gx+net_width('Add the ')+TRACK,x0,a)
 y=lerp(gy,oy,a)
 return x,y
def spotpos(f):
 src,hot,rad=contours()
 x0,y0,_=drawing_origin(PIVOT)
 x,y=extents(f)
 dx=hot[0]+x-x0;dy=hot[1]+y-y0
 if f<1554:
  t=step(f,1445,1554,soft)
  return arc(t,(tick(31),956),(1315,91),(dx,dy))
 if f<=1649:return dx,dy
 t=step(f,1649,1735,soft)
 return arc(t,(dx,dy),(961,52),(TOWER_X,MAST))
def copper(c,f):
 if f<1445 or f>1793:return
 src,hot,rad=contours()
 p=1.-step(f,1775,1793)
 px,py=spotpos(f);qx,qy=spotpos(f-.68)
 radius=key(f,(1445,9.15),(1554,float(rad)),(1651,float(rad)),(1725,7.13),(1752,4.14))
 line(c,qx,qy,px,py,LAVA,radius*2,p)

def manuscript(c,f):
 # In the exposed mallet phrase the two sides reserve a width for the middle
 # noun. The two words that name the structure arrive on different attacks.
 if f<1464 or f>=1673:return
 x,y=extents(f)
 gx,gy,(ll,tt,rr,bb)=drawing_origin(SECOND)
 card=step(f,1469,1505)
 radius=53.
 height=154.
 w=rr-ll+2*PAD
 s=step(f,1603,1641)
 width=lerp(355,w,step(f,1471,1506,out))
 box(c,960-width*.5,YLINE-height*.5+28*(1-card),width,height,CAPSULE,radius,card*(1-s))
 hide=step(f,1605,1631,soft)
 for j,part,left in [(0,'Add the',gx),(1,'for scale.',gx+net_width('Add the Eiffel Tower ')+TRACK)]:
  reveal=step(f,1475+j*7,1506+j*8,out)
  if reveal and hide<1:
   blob,bounds,advance=lettering(part,SIZE,WEIGHT,TRACK)
   c.save();clip(c,ll-26,YLINE-42,rr-ll+52,88)
   c.drawTextBlob(blob,left+(1.-2*j)*((1-reveal)*117-hide*38),gy+49*(1-reveal),ink(INK,reveal*(1-hide)))
   c.restore()
 show=1-step(f,1658,1668,soft)
 for j,(part,before) in enumerate([('Eiffel',''),('Tower','Eiffel ')]):
  a=step(f,1505+j*14,1541+j*13,out)
  if not a:continue
  blob,bounds,advance=lettering(part,SIZE,WEIGHT,TRACK)
  u=x+(net_width(before)+TRACK if before else 0)
  c.save()
  clip(c,x-4,YLINE-48,net_width(PIVOT)+12,96)
  if j==0:
   src,hot,rad=contours()
   x0,y0,_=drawing_origin(PIVOT)
   # Remove the island before drawing the moving letters so the one
   # travelling point supplies the dot, from the first visible frame.
   r=rad+1.6
   c.clipRect(rect(x+hot[0]-x0-r,y+hot[1]-y0+82*(1-a)-r,2*r,2*r),sk.ClipOp.kDifference,True)
  c.drawTextBlob(blob,u,y+82*(1-a),ink(INK,a*show))
  c.restore()

def second(c,f,style=0):
 # The live profile yields to the next user message, in the same paper field.
 if f<1526:
  u=step(f,1445,1510)
  if u<1:
   c.save()
   ceil=lerp(1080,-1,u)
   clip(c,0,0,1920,max(ceil,1))
   c.translate(0,-u*976)
   graph.chart(c,f)
   c.restore()
 manuscript(c,f)
 dustline(c,f,style)
 tips.early(c,f,style)
 copper(c,f)
def paint(c,f,w=1920,variant=0,full=None,seed=0):
 if f<1445:
  graph.paint(c,f,w,variant,full,seed);return
 paper(c)
 second(c,f,seed)


