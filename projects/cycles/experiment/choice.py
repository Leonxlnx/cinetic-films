"""The last y of 'likely' becomes the first Y of 'You'. Both are drawn from the actual Inter paths."""
from ink import *
from product import UI_PRIMARY
import triage as t

OLD=t.CLAIM.select('y')
HEAD=t.CLAIM.select('likel')
NEW=t.DECISION.select('Y')
OU=t.DECISION.select('ou')
CHOOSE=t.DECISION.select('choose')
FINAL_SCALE=1.54
def positioned(ink,owner,x,y,s):
 a,b=owner.anchor()
 return movepath(ink.path,x-a*s,y-b*s,s)
def contour(path):
 rows=[]
 for j,(op,points) in enumerate(sk.Path.Iter(path,False)):
  control=points if not j else points[1:]
  rows.append([tuple((float(p.x()),float(p.y()))) for p in control])
 return rows
def upper_path():
 # The bowls have identical quadratic control points per shoulder. Split the stem lines at
 # the capital's true corners to let the lowercase terminal unwrap without ever dissolving it.
 rows=contour(positioned(NEW,t.YOU,X,193.,FINAL_SCALE))
 assert len(rows)==16
 A=rows[0][0];B=rows[1][0]
 C=rows[12][0];D=rows[13][0]
 def q(a,b,u,v):return [lerps(a,b,(u+v)*.5),lerps(a,b,v)]
 output=[[A],[A],[A],q(A,B,0.,.21),q(A,B,.21,.42),q(A,B,.42,.67),[B]]
 output.extend(rows[2:13])
 output.extend([q(C,D,0.,.33),q(C,D,.33,.67),q(C,D,.67,1.),q(D,A,0.,.5),q(D,A,.5,1.),[]])
 return output
TARGET=upper_path()
def blend(old,new,u):
 assert len(old)==len(new)==24
 path=sk.Path()
 for i,(before,after) in enumerate(zip(old,new)):
  assert len(before)==len(after)
  pts=[lerps(a,b,u) for a,b in zip(before,after)]
  if i==0:path.moveTo(*pts[0])
  elif len(pts)==1:path.lineTo(*pts[0])
  elif len(pts)==2:path.quadTo(*pts[0],*pts[1])
  else:path.close()
 return path
def shoulder(f,pose):
 old=contour(positioned(OLD,t.LIKELY,*pose))
 current=ease(f,449.,469.)
 straight=ease(f,446.,465.)
 path=blend(old,TARGET,straight)
 oldxy=centerpath(positioned(OLD,t.LIKELY,*pose))
 newxy=centerpath(positioned(NEW,t.YOU,X,193.,FINAL_SCALE))
 x0,y0=lerps(oldxy,newxy,current)
 x1,y1=lerps(oldxy,newxy,straight)
 return movepath(path,x=x0-x1,y=y0-y1-11.*sin(pi*current)),x0-newxy[0]
def tail(d,part,f,born,span,lag,c):
 u=out(f,born,born+span,2.77)
 if u<.002:return
 draw=positioned(part,t.YOU,X,193.,FINAL_SCALE)
 # The two following words leave the same plane from which the previous letters retired.
 with d.cut((0.,97.,W,258.)):
  with d.pose(lag+34.*(1.-u),133.*(1.-u)):
   d.path(draw,c,smooth(u,.03,.69))
def make_choice(d,f,pose):
 if f>=477.:
  d.path(positioned(t.YOU,t.YOU,X,193.,FINAL_SCALE),WHITE)
  return
 pressure=ease(f,444.,456.)
 anchor,x=shoulder(f,pose)
 if pressure<.9999:
  head=positioned(HEAD,t.LIKELY,*pose)
  edge=pathbounds(anchor)[0]-5.
  with d.cut((0.,96.,edge,261.)):
   with d.pose(-57.*pressure,-167.*pressure):
    d.path(head,UI_PRIMARY,1.-pressure*.76)
 tint=color(UI_PRIMARY,WHITE,smooth(f,450.,470.))
 d.path(anchor,tint)
 tail(d,OU,f,453.,16.,x,tint)
 tail(d,CHOOSE,f,458.,19.,x,tint)

