"""Sidelight on a turned piece of type. Opening letter studies."""
from paper import *
from crease import *
import front

class Cut:
 def __init__(self,trial):
  self.trial=trial
  self.verb=(10,49,.644,32)
  self.tail=(34,69,.627,-34)
  self.lean=.16
  self.height=.26
  self.glass=0xff80cbff
  if trial==1:
   self.verb=(10,51,.562,35)
   self.tail=(35,71,.534,-36)
   self.height=.29
   self.lean=.08
  elif trial==3:
   self.verb=(9,47,.745,33)
   self.tail=(35,66,.691,-35)
   self.height=.32
   self.lean=.27
  elif trial in (4,5):
   self.verb=(10,49,.637,32)
   self.tail=(35,68,.59,-33)
   self.height=.26
   self.lean=.14 if trial==4 else .18

def partial(m,t,cut):
 a,b,sweep,rise=cut
 return front.front_map(a,b,m.w,t,sweep)[2]

def print_turn(c,m,t,color,timing,profile):
 a,b,sweep,rise=timing
 if t<=a:return
 if t>=b:m.draw(c,color);return
 x0,d,w,z0=front.front_map(a,b,m.w,t,sweep)
 if w<.17:return
 l,top,r,under=m.box
 k=profile.trial
 fromleft=1 if rise>0 else -1
 def map_brush(x,y):
  local=x-l
  phase=(local-x0)/d
  z=np.clip(phase,0.,1.)
  u=local-d*(z**3-.5*z**4+np.maximum(0,phase-1))-z0
  nx=z*z*(3-2*z)
  angled=np.sqrt(np.clip(nx*(2-nx),0,1))
  dy=y-m.y
  offset=rise*nx+.22*rise*np.sin(np.pi*nx)
  xw=l+u-dy*profile.lean*nx*fromleft
  height=1-profile.height*nx
  py=dy*height+offset
  if k>=4:
   # Shear the exposed surface, leaving the tangent exactly straight.
   # The derivative vanishes where the sheet turns away from the viewer.
   xw=l+np.where(phase>=1,x0+d*.5-z0,u)-py*profile.lean*fromleft*np.sin(nx*(pi/2))
  return xw,m.y+py,angled,nx
 shape=mapto(m,lambda x,y:map_brush(x,y)[:2],2.65)
 # Subject: the edge of the current glyph, not a separate effect layer.
 # The print's shallow thickness and cast both go to zero at the flat end.
 xx=l+x0-z0
 width=d*.5
 def normal(a,b):
  v=fromleft*profile.lean
  return (xx+a*width/(1+v*v),m.y+v*a*width/(1+v*v))
 def light(loc,palette):
  return grad(normal(0,0),normal(1,0),palette,loc)
 if t>a+.5:
  mix_strength=bump(t,a,a+8,b)
  mix_strength=min(1.,mix_strength*2.35)*e(w,.37,4.2)
  def displacement(side):
   def bias(x,y):
    px,py,edge,tilt=map_brush(x,y)
    strength=np.power(tilt,.72)
    return px+side*.52*strength,py+side*.85*strength
   return bias
  if k==1:
   shadow=mapto(m,displacement(14),3.)
   pen=light([0,.31,.72,1.],[alpha(NAVY,0),alpha(NAVY,0),alpha(NAVY,.098*mix_strength),alpha(NAVY,.14*mix_strength)])
   draw(c,shadow,blur(pen,4.7))
  elif k in (2,4):
   pen=light([0,.31,.77,1],[alpha(NAVY,0),alpha(NAVY,0),alpha(NAVY,.098*mix_strength),alpha(NAVY,.19*mix_strength)])
   draw(c,mapto(m,displacement(18),3.),blur(pen,6))
   edge=light([0,.48,.8,1],[alpha(DEEP,0),alpha(DEEP,0),alpha(DEEP,.84*mix_strength),alpha(NAVY,mix_strength)])
   draw(c,mapto(m,displacement(2.6),2.65),edge)
  elif k==5:
   pen=light([0,.28,.82,1],[alpha(NAVY,0),alpha(NAVY,0),alpha(NAVY,.13*mix_strength),alpha(NAVY,0)])
   draw(c,mapto(m,displacement(14),3.),blur(pen,5.1))
   edge=light([0,.51,.86,.993,1],[alpha(DEEP,0),alpha(DEEP,0),alpha(DEEP,.77*mix_strength),alpha(DEEP,.44*mix_strength),alpha(DEEP,0)])
   draw(c,mapto(m,displacement(1.65),2.65),edge)
  else:
   pen=light([0,.28,.7,1],[alpha(NAVY,0),alpha(NAVY,0),alpha(NAVY,.105*mix_strength),alpha(NAVY,.23*mix_strength)])
   draw(c,mapto(m,displacement(19.5),3.),blur(pen,5.4))
   edge=light([0,.12,.8,1],[alpha(DEEP,0),alpha(DEEP,0),alpha(DEEP,.98*mix_strength),alpha(NAVY,mix_strength)])
   draw(c,mapto(m,displacement(3.9),2.65),edge)
 g=light([0,.38,.675,.83,.957,1],[color,mix(color,BLUE,.14),BLUE,mix(BLUE,profile.glass,.89),DEEP,NAVY])
 if k==5:g=light([0,.41,.685,.875,.965,.995,1],[color,mix(color,BLUE,.14),BLUE,mix(BLUE,profile.glass,.83),DEEP,DEEP,alpha(DEEP,0)])
 draw(c,shape,ink(g,e(w,.37,4.2)))

def name(c,t,trial=2):
 A=front.promise()
 p=Cut(trial)
 L=A.before('translates'); M=A.part('translates'); R=A.after('translates')
 a,b=p.verb[:2]
 d,e0=p.tail[:2]
 q=gentle(t,a,b)
 s=gentle(t,d,e0+3)
 factor=(1+.419*(1-q)+.107*(1-s))*(1-.038*(1-press(t,-5,18)))
 weight=bump(t,-1,5,14)
 y=c.save()
 if weight>0:
  scale_at(c,X,Y,1+.006*weight,1-.041*weight);c.translate(0,3.8*weight)
 wm=partial(M,t,p.verb);wr=partial(R,t,p.tail)
 # Open the interword bearing just before the turned edge enters.
 gl=(M.box[0]-L.box[2])*e(t,a-5,a+8)
 gr=(R.box[0]-M.box[2])*e(t,d-6,d+9)
 x=X-(L.w+gl+wm+gr+wr)*.5
 scale_at(c,X,Y,factor)
 first=rake(lerp(L.box[0]-187,L.box[2]+198,roll(t,-3,27)),Y,148,NAVY,NAVY,BLUE,.28)
 L.draw(c,first,dx=x-L.box[0])
 x+=L.w+gl
 for m,setup,col,w in [(M,p.verb,BLUE,wm+gr),(R,p.tail,NAVY,wr)]:
  c.save();c.translate(x-m.box[0],0)
  print_turn(c,m,t,col,setup,p)
  c.restore();x+=w
 c.restore()

def trial(c,pose):
 f,k=pose
 if k==0:front.name(c,f);return
 name(c,f,k)
if __name__=='__main__':
 from studies import board
 from layout_checks import window
 points=[(f,k) for k in range(4) for f in (23,32,48,57)]
 board('ribbons',points,trial,4,383)
 window('verb-bend',[(f,k) for k in range(4) for f in (24,30,36)],trial,(1004,400,1460,670),3,1)
 window('noun-bend',[(f,k) for k in range(4) for f in (48,54,60)],trial,(1152,390,1698,667),3,.859)
 window('face-test',[(f,k) for k in (2,4,5) for f in (19,24,29,39)],trial,(1100,430,1460,670),4,1.)
 window('turn-test',[(f,k) for k in (2,4,5) for f in (41,46,54,59)],trial,(1180,409,1638,629),4,.89)

