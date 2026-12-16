"""Two leaves opening from the two edges of the actual Sie selection.

All positions stay on the original timeline. Folded page and type are projected
together, using the side of the selection as their common vertical axis.
"""
from leaf import *
import presswork

def greeting(size=144):
 return T('To your oldest friend?',size)

def bounds_of(a,b):
 p=imprint(a.part('Sie'))
 x0=b.part('To').box[2];x1=b.part('your').box[0];x2=b.part('your').box[2]
 x3=b.part('oldest').box[0]
 return (p[0],p[2]),((x0+x1)/2,(x2+x3)/2)
def eased(x):
 u=np.clip(x,0,1)
 return u*u*(3-2*u)

def pivot(t,a,b):
 start,end=bounds_of(a,b)
 pl,pr=start
 ql,qr=end
 # The new word gets its full sidebearings while still edge on.
 cent=gentle(t,863,890)
 wid=gentle(t,864,877.3)
 ax=lerp((pl+pr)/2,(ql+qr)/2,cent)
 half=lerp(pr-pl,qr-ql,wid)*.5
 return start,end,(ax-half,ax+half)

def printed(c,t,positions,a,b,n):
 l,r=positions
 ax=(l+r)/2
 face=gentle(t,866.6,888.)
 roll0=bell(face)
 # Cool ink in a crisp selection. Retain the flat color at eye level.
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

class Wing(Surface):
 def __init__(self,t,n,side,pivot,src,dst):
  super().__init__(t,2,side,pivot,src,dst)
  self.n=n
  if side<0:q=gentle(t,863.5,888.4)
  else:q=gentle(t,865.8,890.8)
  self.q=q
  k=bell(q)
  self.k=k
  self.gap=k*.121
  self.grow=(1-self.gap)*q
  self.recede=1-(1-self.gap)*(1-q)
  self.bow=k*.155
 def bend(self,v):
  # Upper and lower corners are pulled by the reader's middle grip.
  return self.bow*(.17+.125*v-.68*v*v)
 def fold(self,y,which):
  v=(y-Y)/Y
  delta=self.bend(v)
  return self.edge(which,delta)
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
  # A narrow cold return at the outer edge is visible only while curved.
  draw(c,self.range(q0,a+.0019),fill)
  shadow=grad((y,0),(y+wi*.28,0),[alpha(DEEP,.18*k),alpha(DEEP,.025*k),alpha(DEEP,0)],[0,.36,1])
  draw(c,self.range(b-.001,1.3),shadow)
  g=grad((x,0),(y,0),[mix(BLUE,SKY,.65),SKY,ICE,WHITE],[0,.53,.965,1])
  draw(c,self.range(a,b),g)
  c.restore()
 def project(self,x,y,incoming):
  s=self.sign
  q=self.q if incoming else 1-self.q
  # The leading side of each glyph curls around the moving paper edge.
  # At the outer lip the projection reaches zero horizontal speed.
  origin=self.dst if incoming else self.src
  u=s*(x-origin)
  R=83 if self.n!=4 else 124
  k=self.k
  if incoming:
   rho=self.width*self.grow
   rp=1
  else:
   rho=self.width*self.recede
   rp=-1
  if self.n==1:
   cs=1;vshift=0
  elif self.n==2:
   spin=e(q,.37,.79)*pi*.5
   cs=sin(spin)
   vshift=(1-cs)*112*(1 if incoming else -1)
  elif self.n==3:
   spin=e(q,.26,.81)*pi*.5
   cs=sin(spin)
   vshift=sin(pi*e(q,.27,.87))*(37 if incoming else -47)
  else:
   cs=1
   vshift=sin(pi*e(q,.26,.94))*(-23 if incoming else 40)
  y0=(y-Y)*cs+vshift
  edge=rho+self.width*self.bend(y0/Y)
  # d=0 is the visible fold. Positive distance points into the active page.
  d=rp*(edge-u)
  r=np.clip((R-d)/R,0,pi*.5)
  zr=1-np.cos(r)
  pulse=zr*k
  rel=(y0*(1+.26*pulse)+(-1 if incoming else 1)*pulse*(102 if self.n in (1,4) else 70))
  # Recompute after the small vertical parallax to stay on the moving ridge.
  edge=rho+self.width*self.bend(rel/Y)
  d=rp*(edge-u)
  r=np.clip((R-d)/R,0,pi*.5)
  xx=rp*(np.minimum(d-R,0)+R*np.sin(r))
  vis=d>=R
  distance=np.where(vis,d,R*(1-np.sin(r)))
  pos=edge-rp*distance
  return self.root+s*pos, Y+rel
 def print(self,c,pair):
  q=self.q
  if q<=.00001:pair[0].draw(c,NAVY);return
  if q>=.99999:pair[1].draw(c,WHITE);return
  for i,m in enumerate(pair):
   visible=[1-q,q][i]
   color=[NAVY,WHITE][i]
   if self.n in (2,3):
    op=e(visible,.39,.5) if self.n==2 else e(visible,.285,.46)
   else:op=e(visible,.013,.21)
   if op<.005:continue
   p=mapto(m,lambda x,y:self.project(x,y,i),step=3.)
   draw(c,p,ink(color,op))

def turn(c,t,n):
 a=translated();b=greeting()
 u,v=parts(a,b)
 imm,land,positions=pivot(t,a,b)
 wings=[]
 for j,s in enumerate((-1,1)):
  r=Wing(t,n,s,positions[j],imm[j],land[j])
  wings.append(r)
  r.paper(c)
 for j,r in enumerate(wings):
  r.print(c,(u[j*2],v[j*2]))
 printed(c,t,positions,a,b,n)
def frame(c,t,n=2):
 if n==0 or t<793 or t>=945:assembly.frame(c,t);return
 if t<833:hold(c,t);return
 if t<863.5:run(c,t);return
 turn(c,t,n)

