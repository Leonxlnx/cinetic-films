"""Independent insertion, using only the two readings of the address.

The selected word keeps its highlighting as it leaves the translator. That
strip becomes the spine of a loosely folded page. A different question in
English is printed on the inside. Everything shares the real 45 s clock.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
# Replay the comparison against the archived version of the project.
sys.path.insert(0,str(HERE.parent.parent))
sys.path.insert(0,str(HERE.parent.parent.parent/'cinetic-studio'/'scripts'))
sys.path.insert(0,str(HERE.parent/'earlier'))
import preferences as original
import assembly
from registers import *

def greeting():return T('To your oldest friend?',144)
def parts(a,b):
 return (a.before('Sie'),a.part('Sie'),a.after('Sie')),(b.before('your'),b.part('your'),b.after('your'))

def imprint(a):
 # The editor's literal pad of 10 is 6.1 at the sides. The crop grows
 # from 75 to 140 font units on its way from the UI to the frame centre.
 return a.box[0]-6.1*140/75, a.box[1]-10*140/75, a.box[2]+6.1*140/75,a.box[3]+10*140/75

def hold(c,t):
 original.frame(c,t)
 start=U(FORM,75,1044,657,align=0)
 end=translated()
 f=gentle(t,793,833)
 c.save()
 c.translate(lerp(start.x,end.x,f),lerp(start.y,end.y,f))
 z=lerp(1,140/75,f)
 c.scale(z,z);c.translate(-start.x,-start.y)
 src=start.part('Sie')
 # Preserve the opaque backing at its exact translator position.
 rect(c,src.box[0]-8,src.box[1]-12,src.box[2]+8,src.box[3]+12,WHITE)
 intro.poly_select(c,src,1,0,1,PRESS_SELECTED,pad=10)
 src.draw(c,BLUE)
 c.restore()

def run(c,t):
 a=translated()
 l,y,r,d=imprint(a.part('Sie'))
 q=gentle(t,831,863);s=gentle(t,835,866)
 top=lerp(y,-65,q);bt=lerp(d,H+65,s)
 col=PRESS_SELECTED
 rect(c,l,top,r,bt,col,5.4)
 for f,v,j in ((q,top,-1),(s,bt,1)):
  if f in (0,1):continue
  length=48*bell(f)
  g=grad((0,v-j*length),(0,v),
    [col,mix(col,WHITE,.76),mix(SKY,BLUE,.14),DEEP],[0,.49,.93,1])
  rect(c,l,min(v,v-j*length),r,max(v,v-j*length),g)
  z=30*bell(f)
  shade=grad((0,v),(0,v+j*z),[alpha(DEEP,.18),alpha(DEEP,.035),alpha(DEEP,0)])
  rect(c,l,min(v,v+j*z),r,max(v,v+j*z),shade)
 a.accent(c,'Sie',BLUE)

def bounds_of(a,b):
 p=imprint(a.part('Sie'))
 x0=b.part('To').box[2];x1=b.part('your').box[0];x2=b.part('your').box[2]
 x3=b.part('oldest').box[0]
 return (p[0],p[2]),((x0+x1)/2,(x2+x3)/2)
def pivot(t,a,b):
 start,end=bounds_of(a,b)
 pl,pr=start
 ql,qr=end
 # Give the new pronoun all of its space by the instant of the change.
 cent=gentle(t,863,890)
 wid=gentle(t,864,877.3)
 ax=lerp((pl+pr)/2,(ql+qr)/2,cent)
 half=lerp(pr-pl,qr-ql,wid)*.5
 return start,end,(ax-half,ax+half)

def printed(c,t,positions,a,b,n=None):
 l,r=positions
 ax=(l+r)/2
 face=gentle(t,866.6,888.)
 roll0=bell(face)
 turn=grad((0,Y-197),(0,Y+197),
    [PRESS_SELECTED,mix(PRESS_SELECTED,SKY,.24*roll0),mix(PRESS_SELECTED,WHITE,roll0),
     PRESS_SELECTED],[0,.21,.53,1])
 rect(c,l,-4,r,H+4,turn)
 src=a.part('Sie');dst=b.part('your')
 angle=e(t,868.0,886.6)*pi
 z=cos(angle)
 if abs(z)<.001:return
 m=src if z>0 else dst
 twist=sin(angle)**2
 c.save();c.translate(ax,lerp(src.y,dst.y,face)-twist*24)
 c.scale(1,abs(z))
 c.translate(-m.x,-m.y)
 m.draw(c,mix(BLUE,DEEP,.8*twist))
 c.restore()

class Side:
 """Each side has a white face, a curved return and the blue reverse.

 They share one projected edge, including the shape of the letters there.
 The two free corners are less advanced than the point of greatest bend.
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
  if side<0:q=gentle(t,863.5,888.4)
  else:q=gentle(t,865.8,890.8)
  self.q=q
  k=bell(q)
  self.k=k
  self.gap=k*.121
  self.grow=(1-self.gap)*q
  self.recede=1-(1-self.gap)*(1-q)
  self.bow=k*.155
  self.spin=876.55 if side<0 else 878.18
  self.limit=(dst-greeting().box[0]) if side<0 else (greeting().box[2]-dst)
 def bend(self,v):
  return self.bow*(.17+.125*v-.68*v*v)
 def edge(self,progress,cs=0):
  return self.root+self.sign*self.width*(progress+cs)
 def fold(self,y,which):
  return self.edge(which,self.bend((y-Y)/Y))
 def range(self,q0,q1):
  top=-.05*H;end=1.05*H
  y0=self.fold(top,q0);y2=self.fold(end,q0)
  knot=2*self.fold(Y,q0)-.5*(y0+y2)
  r0=self.fold(top,q1);r2=self.fold(end,q1)
  knot2=2*self.fold(Y,q1)-.5*(r0+r2)
  return path([(y0,top),(knot,Y,y2,end),(r2,end),(knot2,Y,r0,top)])
 def paper(self,c):
  p=self.q
  if p==0:return
  k=self.k
  a=self.grow;b=self.recede
  x=self.edge(a);y=self.edge(b)
  wi=self.width*self.sign
  eye=self.bow*.17
  x+=wi*eye;y+=wi*eye
  if p==1:
   rect(c,min(x,self.root)-.55,-3,max(x,self.root)+.55,H+3,BLUE)
   return
  fill=grad((self.root,0),(x,0),
            [mix(BLUE,DEEP,k*.26),BLUE,mix(BLUE,SKY,k*.25)],[0,.77,1])
  q0=min(-.11,-1.3*abs(self.bow))
  c.save()
  clip(c,min(self.root,self.edge(1.05))-.45,-1,max(self.root,self.edge(1.05))+.45,H+1)
  draw(c,self.range(q0,a+.0019),fill)
  shadow=grad((y,0),(y+wi*.28,0),[alpha(DEEP,.18*k),alpha(DEEP,.025*k),alpha(DEEP,0)],[0,.36,1])
  draw(c,self.range(b-.001,1.3),shadow)
  g=grad((x,0),(y,0),[mix(BLUE,SKY,.65),SKY,ICE,WHITE],[0,.53,.965,1])
  draw(c,self.range(a,b),g)
  c.restore()
 def tilt(self,i):
  t0=self.spin
  if i:return sin(pi*.5*e(self.t,t0,t0+5.9))
  return cos(pi*.5*e(self.t,t0-7.8,t0))
 def project(self,x,y,incoming):
  s=self.sign
  w=self.width
  src=self.dst if incoming else self.src
  extent=self.new if incoming else self.old
  u=s*(x-src)
  unit=u/extent
  alpha=self.tilt(incoming)
  if incoming:lift=-self.k*(79*unit*unit+62*(1-alpha))
  else:lift=self.k*(65*(1-unit)**2+56*(1-alpha))
  yy=(y-Y)*alpha*(1+.085*self.k*unit)+Y+lift
  val=(yy-Y)/Y
  boundary=(self.grow if incoming else self.recede)+self.bend(val)
  # Spend the margin first, then wrap the print. Preserve the sidebearing
  # at the inner edge. The screen-space gap cannot shrink as the page opens.
  if incoming:
   v=boundary*w
   ratio=np.clip((v-30)/self.limit,0,1)
   p=u*ratio+np.minimum(14.,u*.4)*4*ratio*(1-ratio)
  else:
   v=(1-boundary)*w
   ratio=np.clip(v/extent,0,1)**.798
   p=w-v+u*ratio
  return self.root+s*p,yy
 def print(self,c,pair):
  q=self.q
  if q<=.00001:pair[0].draw(c,NAVY);return
  if q>=.99999:pair[1].draw(c,WHITE);return
  i=int(self.t>=self.spin)
  if self.tilt(i)<.008:return
  m=pair[i]
  color=(NAVY,WHITE)[i]
  p=mapto(m,lambda x,y:self.project(x,y,i),step=3.)
  draw(c,p,color)

def roll_open(c,t):
 a=translated();b=greeting()
 u,v=parts(a,b)
 imm,land,positions=pivot(t,a,b)
 wings=[]
 for j,s in enumerate((-1,1)):
  r=Side(t,0,s,positions[j],imm[j],land[j])
  wings.append(r)
  r.paper(c)
 for j,r in enumerate(wings):
  r.print(c,(u[j*2],v[j*2]))
 printed(c,t,positions,a,b)

def live(c,t,text,accent):
 # The i and n leave the new line and hand over to the original action.
 A=greeting();B=informal()
 if t<945:
  A.before('oldest').draw(c,text)
  A.part('oldest friend?').draw(c,accent)
  return None
 g=e(t,946,959)
 if g<1:
  for m,col in [(A.part('your'),text),(A.part('oldest'),accent),(A.part('fr'),accent),
                (A.part(A.txt.index('friend')+3),accent),(A.after('frien'),accent)]:
   m.draw(c,col,dy=86*g,sy=1-.48*g,opacity=1-g)
 p=gentle(t,945,986)
 r=e(t,950,978)
 T0=A.part('T');G=B.part('G');o=A.part('o');o1=B.part('o')
 lift1=-77*bell(p)
 bridge(c,o,o1,p,text,dy=lift1)
 a,b,d,f=tween(T0.box,G.box,p)
 cs=abs(cos(r*pi));k=(a+d)*.5
 if cs>.0003:
  (T0 if r<.5 else G).fit(c,(k-.5*(d-a)*cs,b+lift1,k+.5*(d-a)*cs,f+lift1),mix(text,BLUE,.7*sin(pi*r)))
 p=gentle(t,949,982)
 heel=gentle(t,946,982)
 for i,ch in enumerate(('i','n')):
  bridge(c,A.part(ch),B.part(ch),p,accent,dy=-(116-21*i)*bell(heel))
 return lerp(A.part('n').box[2],B.part('n').box[2],p)

def control(t):
 bx,by,z,alpha,slide=original.selected_trigger(t)
 m=U(FORMAL,28.1,0,0,500,align=0)
 return bx-z*(422-341+m.w+25.7),by-32*z,bx+z,by+32*z

def axis(t):
 line=greeting()
 l,r=bounds_of(translated(),line)[1]
 left=gentle(t,916,939)
 right=gentle(t,906,935)
 start=lerp(l,r,left)
 finish=lerp(r,line.box[2]+26,right)
 return start,finish,left,right

def windowed(l,r,pl=0.,pr=0.,bend=1.,top=-18,bt=H+18):
 y=Y
 return path([(l-21*bend*pl,top),(l+145*bend*pl,y-162,l-50*bend*pl,y+106,l-45*bend*pl,bt),
     (r-58*bend*pr,bt),(r+112*bend*pr,y+110,r+59*bend*pr,y-343,r-106*bend*pr,top)])
def inked(c,t,p,paper,txt,mark):
 draw(c,p,paper)
 c.save();c.clipPath(p,doAntiAlias=True)
 live(c,t,txt,mark)
 c.restore()


def return_to_control(c,t):
 # A second movement of the same selection hands the familiar question
 # to the real trigger. Vertical clearance precedes horizontal contraction
 # so that the last visible word keeps an uninterrupted field behind it.
 if t<951:
  rect(c,-2,-2,W+2,H+2,BLUE)
  end=live(c,t,WHITE,WHITE)
  if t>920:
   a=gentle(t,920,951)
   b=gentle(t,923,951)
   x=lerp(986,-85,a);x1=lerp(1014,W+69,b)
   area=windowed(x,x1,-bell(a)*1.6,bell(b)*1.56)
   inked(c,t,area,WHITE,NAVY,BLUE)
 else:end=live(c,t,NAVY,BLUE)
 if t<963:
  l,r,p,q=axis(t)
  bx,by,bx1,by1=control(t)
  f=gentle(t,939,958)
  g=gentle(t,949,963)
  if t<=939:
   shape=windowed(l,r,bell(p),bell(q))
  else:
   ax=lerp(l,bx+5,g);dx=lerp(r,bx1-5,g)
   ay=lerp(-18,by+5,f);dy=lerp(H+18,by1-5,f)
   rad=lerp(0,8,f)
   shape=sk.Path()
   shape.addRoundRect(sk.Rect.MakeLTRB(ax,ay,dx,dy),rad,rad)
  inked(c,t,shape,PRESS_SELECTED,BLUE,BLUE)
 if end is not None:original.formal_lift(c,t,end)
 if t>=933:original.formal_then_familiar(c,t)

def frame(c,t,n=1):
 if n==0 or t<793 or t>=986:assembly.frame(c,t);return
 if t<833:hold(c,t);return
 if t<863.5:run(c,t);return
 if t<891:roll_open(c,t);return
 return_to_control(c,t)


