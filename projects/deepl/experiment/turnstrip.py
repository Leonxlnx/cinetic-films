"""A change in register starts with the word the user selected.

The front side carries the actual translation. The back is the familiar question.
The surface twists at the word your, then opens to the height of the page.
"""
from leaf import *

def ribbon(c,t,k):
 a=translated()
 address=a.part('Sie')
 l,y,r,d=imprint(address)
 q=gentle(t,826,861)
 p=gentle(t,831,865)
 # The two edges unroll away from the editor selection.
 l=lerp(l,-26,q)
 r=lerp(r,W+80,p)
 height=lerp((d-y)*.5,105,roll(t,827,862))
 top=lerp(y,Y-height,roll(t,826,862))
 bt=lerp(d,Y+height,roll(t,831,862))
 col=PRESS_SELECTED
 rect(c,l,top,r,bt,col,5.4)
 for f,v,j in ((q,l,-1),(p,r,1)):
  if f in (0,1):continue
  length=64*bell(f)
  g=grad((v-j*length,0),(v,0),
    [col,mix(col,WHITE,.76),mix(SKY,BLUE,.14),DEEP],[0,.49,.93,1])
  rect(c,min(v,v-j*length),top,max(v,v-j*length),bt,g)
  z=30*bell(f)
  shade=grad((v,0),(v+j*z,0),[alpha(DEEP,.18),alpha(DEEP,.035),alpha(DEEP,0)])
  rect(c,min(v,v+j*z),top,max(v,v+j*z),bt,shade)
 a.accent(c,'Sie',BLUE)

def smooth(p):
 x=np.clip(p,0,1)
 return x*x*(3-2*x)
def step(p):
 x=np.clip(p,0,1)
 return x*x*x*(10+x*(6*x-15))

class Turn:
 def __init__(self,t,k):
  self.t=t
  self.k=k
  self.a=translated();self.b=target(1)
  self.A=self.a.part('Sie').x;self.B=self.b.part('your').x
  self.instant=879.75
  self.axis=lerp(self.A,self.B,e(t,862,891))
  self.ground=BLUE
 def pos(self,x):
  f,k=self.t,self.k
  w=(x-self.axis)/W
  base=sin(pi*e(f,856,901))
  delay=7*w
  if k==1:delay=12*w;lift=-144
  if k==2:delay=18*np.abs(w);lift=164
  if k==3:delay=15*w;lift=197
  if k==4:delay=11*w;lift=-269
  if k==5:delay=8*w;lift=50
  b=f-delay
  a=smooth((b-self.instant+11)/22)
  cs=np.cos(a*pi);sz=np.sin(a*pi)
  liftk=sz*lift
  z=smooth((b-self.instant-3.5)/22)
  center=Y+liftk
  return cs,center,sz,z
 def perimeter(self,x,face):
  cs,center,sz,z=self.pos(x)
  rev=face==1
  width=105+525*z
  stretch=width*cs*(1 if not rev else -1)
  if self.k==4:stretch+=(64*(1-2*rev))*cs*sz
  crop=stretch>=0
  sky=center-stretch
  ground=center+stretch
  return sky,ground,crop
 def sheet(self,c,face):
  xx=np.linspace(-70,W+70,157)
  top,bottom,visible=self.perimeter(xx,face)
  ef=1 if face==0 else -1
  local=self.pos(xx)[0]*ef
  cs,col,ss,st=self.pos(xx)
  # Insert a shared point at the boundary of the two faces.
  extra=[]
  for i in np.flatnonzero(visible[1:]!=visible[:-1]):
   xx0=xx[i]
   extra.append(xx0+(xx[i+1]-xx0)*local[i]/(local[i]-local[i+1]))
  if extra:
   xx=np.sort(np.r_[xx,np.array(extra)])
   top,bottom,visible=self.perimeter(xx,face)
   visible[np.abs(top-bottom)<1.9]=True
  indices=np.flatnonzero(visible)
  if not indices.size:return
  splits=np.split(indices,np.flatnonzero(np.diff(indices)>1)+1)
  field=PRESS_SELECTED if not face else self.ground
  for si in splits:
   if len(si)<2:continue
   xs=xx[si]
   yw=top[si]
   ys=bottom[si]
   pts=list(zip(xs.tolist(),yw.tolist()))+list(zip(xs[::-1].tolist(),ys[::-1].tolist()))
   ridge=path(pts)
   samples=np.linspace(float(xs[0]),float(xs[-1]),56)
   a,xxc,sine,show=self.pos(samples)
   colors=[]
   for b in sine:
    k0=float(b*b)
    if not face:
     col=mix(field,BLUE,.8*k0)
    else:
     col=mix(field,NAVY,.79*k0)
    colors.append(col)
   g=grad((float(xs[0]),0),(float(xs[-1]),0),colors)
   c.save()
   c.clipPath(ridge,doAntiAlias=True)
   draw(c,ridge,g)
   self.letters(c,face)
   c.restore()
 def letters(self,c,face):
  m=self.b if face else self.a
  pieces=m.split('your' if face else 'Sie')
  for i,piece in enumerate(pieces):
   def warp(x,y):
    cs,cy,ss,z=self.pos(x)
    theta=cs*(-1 if face else 1)
    sy=np.clip(theta,0,1)
    # Perspective about the height of the baseline.
    dy=y-Y
    stretch=1+ss*dy/1320
    return x,cy+dy*sy*stretch
   if not face:colors=[NAVY,BLUE,NAVY]
   else:colors=[WHITE,0xffb5e5ff,WHITE]
   col=colors[i]
   p=mapto(piece,warp,2.4)
   draw(c,p,col)
 def draw(self,c):
  self.sheet(c,0)
  self.sheet(c,1)

def frame(c,t,n=1):
 if n==0 or t<793 or t>=945:assembly.frame(c,t);return
 if t<832:hold(c,t);return
 if t<860:ribbon(c,t,n);return
 turn=Turn(t,n)
 turn.draw(c)

