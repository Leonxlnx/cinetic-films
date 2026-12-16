"""The chosen address turns the page. Local, reversible test only.
All lettering, UI and clock coordinates come from the approved composition.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
# Replay the comparison against the archived version of the project.
sys.path.insert(0,str(HERE.parent.parent))
sys.path.insert(0,str(HERE.parent.parent.parent/'cinetic-studio'/'scripts'))
sys.path.insert(0,str(HERE.parent/'earlier'))
# Both archived helpers add their parent to the import path for guard.
# Finish that setup before choosing the archived assembly and motion sources.
import paper
sys.path.insert(0,str(HERE.parent/'earlier'))
import folio
sys.path.insert(0,str(HERE.parent/'earlier'))
import preferences as original
from registers import *
import assembly

def parts(a,b):
 return (a.before('Sie'),a.part('Sie'),a.after('Sie')),(b.before('your'),b.part('your'),b.after('your'))

def imprint(a):
 return a.box[0]-6.1*140/75, a.box[1]-10*140/75, a.box[2]+6.1*140/75,a.box[3]+10*140/75
def stops(a,b):
 left,_,right,_=imprint(a.part('Sie'))
 m=b.part('your')
 return (left,right),(m.box[0]-17,m.box[2]+17)
def target(n):
 return T('To your oldest friend?',148) if n in (1,2,3) else friend()
def hold(c,t):
 """Keep the editor highlight when the text moves into the editorial frame."""
 original.frame(c,t)
 start=U(FORM,75,1044,657,align=0)
 end=translated()
 f=gentle(t,793,833)
 c.save()
 c.translate(lerp(start.x,end.x,f),lerp(start.y,end.y,f))
 z=lerp(1,140/75,f)
 c.scale(z,z);c.translate(-start.x,-start.y)
 src=start.part('Sie')
 # Redraw the opaque backing with its old partial edge removed.
 rect(c,src.box[0]-8,src.box[1]-12,src.box[2]+8,src.box[3]+12,WHITE)
 intro.poly_select(c,src,1,0,1,PRESS_SELECTED,pad=10)
 src.draw(c,BLUE)
 c.restore()

def run(c,t):
 """The two outer edges of the blue selection roll to the edges of the page."""
 a=translated()
 address=a.part('Sie')
 l,y,r,d=imprint(address)
 q=gentle(t,831,863);s=gentle(t,835,866)
 top=lerp(y,-65,q);bt=lerp(d,H+65,s)
 lamp=BLUE
 # Keep the original blue selected ink over a very light field.
 col=PRESS_SELECTED
 rect(c,l,top,r,bt,col,5.4)
 for f,v,j in ((q,top,-1),(s,bt,1)):
  if f in (0,1):continue
  length=48*bell(f)
  # The lit side sits beside the flat part of the sheet.
  g=grad((0,v-j*length),(0,v),
    [col,mix(col,WHITE,.76),mix(SKY,BLUE,.14),DEEP],[0,.49,.93,1])
  rect(c,l,min(v,v-j*length),r,max(v,v-j*length),g)
  z=30*bell(f)
  shade=grad((0,v),(0,v+j*z),[alpha(DEEP,.18),alpha(DEEP,.035),alpha(DEEP,0)])
  rect(c,l,min(v,v+j*z),r,max(v,v+j*z),shade)
 a.accent(c,'Sie',lamp)

class Surface:
 """A shallow cone projected along a standing fold.

 The edge is curved in the bright middle and flatter as it passes out of frame.
 All shapes share the projection of the paper they are printed on.
 """
 def __init__(self,t,n,side,pivot,src,dst):
  self.sign=side
  self.t=t
  span=W if side>0 else 0
  self.width=abs(span-pivot)
  self.root=pivot
  self.old=abs(span-src)
  self.new=abs(span-dst)
  self.src=src;self.dst=dst
  if side<0:q=gentle(t,860,886)
  else:q=gentle(t,864,892)
  self.q=q
  k=bell(q)
  self.k=k
  self.n=n
  self.gap=k*(.126 if n==1 else .185 if n==2 else .056)
  # Moving two-dimensional ridge. The outside corner rolls ahead of the print.
  self.tick=q*1.1-.05
  self.grow=(1-self.gap)*q
  self.recede=1-(1-self.gap)*(1-q)
  self.bow=k*(.064 if n==1 else .136 if n==2 else -.094)
 def bend(self,v):
  return self.bow*(.17+.28*v-.58*v*v)
 def edge(self,progress,cs=0):
  return self.root+self.sign*self.width*(progress+cs)
 def fold(self,y,which):
  v=(y-Y)/Y
  return self.edge(which,self.bend(v))
 def range(self,q0,q1):
  # top and bottom curves use the same material coordinates as the word.
  top=-.05*H;end=1.05*H
  y0=self.fold(top,q0);y2=self.fold(end,q0)
  knot=2*self.fold(Y,q0)-.5*(y0+y2)
  r0=self.fold(top,q1);r2=self.fold(end,q1)
  knot2=2*self.fold(Y,q1)-.5*(r0+r2)
  return path([(y0,top),(knot,Y,y2,end),(r2,end),(knot2,Y,r0,top)])
 def paper(self,c):
  p=self.q
  if p==0:return
  # The returning sheet is lighter than the inked face.
  k=self.k
  a=self.grow;b=self.recede
  x=self.edge(a);y=self.edge(b)
  wi=self.width*self.sign
  eye=self.bow*.17
  x+=wi*eye;y+=wi*eye
  if p==1:
   rect(c,min(x,self.root),-3,max(x,self.root),H+3,BLUE)
   return
  fill=grad((self.root,0),(x,0),[mix(BLUE,DEEP,k*.53),BLUE,mix(BLUE,SKY,k*.45)],[0,.6,1])
  q0=min(-.08,-1.3*abs(self.bow))
  c.save()
  clip(c,min(self.root,self.edge(1.05)),-1,max(self.root,self.edge(1.05)),H+1)
  draw(c,self.range(q0,a+.001),fill)
  # Cast shadow on free face.
  shadow=grad((y,0),(y+wi*.32,0),[alpha(DEEP,.27*k),alpha(DEEP,.045*k),alpha(DEEP,0)],[0,.36,1])
  draw(c,self.range(b-.001,1.3),shadow)
  g=grad((x,0),(y,0),[mix(BLUE,ICE,.34),SKY,ICE,WHITE],[0,.53,.96,1])
  draw(c,self.range(a,b),g)
  c.restore()
 def project(self,x,y,reverse):
  # x=0 on the inside of the page, x=1 at the free edge.
  if reverse:
   u0=(x-self.dst)*self.sign/self.new
   d=u0
   rise=-.116*H if self.n!=1 else -77
   vref=self.grow
  else:
   u0=(x-self.src)*self.sign/self.old
   d=1-u0
   rise=.109*H if self.n!=1 else 67
   vref=1-self.recede
  fold=d**2.05
  bend=self.k*fold
  dy=(y-Y)*(1+.255*bend)+rise*bend
  v=dy/Y
  p=(vref+self.bend(v)*(1 if reverse else -1))
  p=p*(d+.27*self.k*d*(d-1))
  at=p if reverse else 1-p
  return self.root+self.sign*self.width*at,Y+dy
 def print(self,c,pair):
  q=self.q
  if q==0:pair[0].draw(c,NAVY);return
  if q==1:pair[1].draw(c,WHITE);return
  for i,m in enumerate(pair):
   visible=[1-q,q][i]
   if visible<.009:continue
   face=[NAVY,WHITE][i]
   if i==0:face=mix(face,BLUE,self.k*.36)
   else:face=mix(face,ICE,self.k*.17)
   p=mapto(m,lambda x,y:self.project(x,y,i),step=3.)
   draw(c,p,ink(face,e(visible,.008,.065)))

def spine(c,t,q,clip_pair,letters,n):
 l,r=clip_pair
 k=bell(q)
 a,b=letters
 X=(l+r)/2
 if q<=0:
  rect(c,l,-4,r,H+4,PRESS_SELECTED)
  a.draw(c,BLUE)
  return
 if q>=1:
  rect(c,l,-4,r,H+4,PRESS_SELECTED)
  b.draw(c,BLUE)
  return
 # A crease moves from one side of the pronoun to the other.
 rect(c,l-.5,-3,r+.5,H+3,grad((l,0),(r,0),
   [mix(PRESS_SELECTED,SKY,k*.78),WHITE,mix(PRESS_SELECTED,BLUE,k*.39)],[0,.37+.17*q,1]))
 x,y=lerp(a.x,b.x,q),lerp(a.y,b.y,q)
 z=cos(pi*q)
 if abs(z)<.001:return
 m=a if z>0 else b
 c.save();c.translate(x,y)
 c.scale(1+.02*k,abs(z))
 c.translate(-m.x,-m.y)
 m.draw(c,mix(BLUE,DEEP,k))
 c.restore()

def spread(c,t,n):
 a=translated();b=target(n)
 u,v=parts(a,b)
 imm,land=stops(a,b)
 q=gentle(t,863,889)
 positions=tween(imm,land,q)
 wings=[]
 for j,s in enumerate((-1,1)):
  r=Surface(t,n,s,positions[j],imm[j],land[j])
  wings.append(r)
  r.paper(c)
 for j,r in enumerate(wings):
  r.print(c,(u[2*j],v[2*j]))
 spine(c,t,q,positions,(u[1],v[1]),n)

def stage(c,t,n=1):
 if t<793 or t>=945:assembly.frame(c,t);return
 if t<833:hold(c,t)
 elif t<860:run(c,t)
 else:spread(c,t,n)

def frame(c,t,n=1):
 if n==0:assembly.frame(c,t);return
 if len(c.__class__.__name__):stage(c,t,n)

