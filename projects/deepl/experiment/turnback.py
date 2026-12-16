"""Second proof. The first and the last edge of the selection are page edges."""
from booklet import *

class Side(Wing):
 def project(self,x,y,incoming):
  vi=self.q if incoming else 1-self.q
  s=self.sign
  w=self.width
  n=self.n
  src=self.dst if incoming else self.src
  extent=self.new if incoming else self.old
  u=s*(x-src)
  unit=u/extent
  q=e(vi,.385,.775)
  strength=bell(vi)
  # Lift the page more at the outer edge of the print. Keep full side
  # bearings next to the pronoun, even in the middle of the turn.
  if incoming:
   base=Y
   if n==1:
    theta=e(vi,.4,.83)*pi*.5
    alpha=sin(theta)
   elif n==2:
    alpha=sin(e(vi,.406,.74)*pi*.5)
   else:alpha=sin(e(vi,.389,.812)*pi*.5)
   origin=-1 if n!=3 else 1
   t0=u/extent
   lift=origin*strength*(79*t0*t0+62*(1-alpha))
  else:
   if n==1:alpha=sin(e(vi,.35,.76)*pi*.5)
   elif n==2:alpha=sin(e(vi,.4,.81)*pi*.5)
   else:alpha=sin(e(vi,.4,.73)*pi*.5)
   base=Y
   origin=1 if n!=3 else -1
   lift=origin*strength*(65*(1-u/extent)**2+56*(1-alpha))
  yy=(y-base)*alpha*(1+.085*strength*unit)+base+lift
  val=(yy-Y)/Y
  boundary=(self.grow if incoming else self.recede)+self.bend(val)
  # A and B have different available lengths. The paper around the type
  # takes the shortening first, then the printed arc bends on its own spine.
  if incoming:
   v=boundary*w
   near=(v-8)/(u.max()+.01) if n==1 else (v-8)/(222 if s<0 else 870)
   ratio=np.clip(near,0,1)
   if n==2:
    ratio=1-(1-ratio)**1.17
   elif n==3:
    ratio=np.minimum(vi*1.22,1.)
   p=u*ratio
   p+=np.minimum(14.,u*.4)*4*ratio*(1-ratio)
  else:
   v=(1-boundary)*w
   ratio=np.clip(v/extent,0,1)
   if n==2:ratio=np.power(ratio,.798)
   if n==3:ratio=1-(1-ratio)**1.21
   p=w-v+u*ratio
  return self.root+s*p,yy
 def print(self,c,pair):
  q=self.q
  if q<=.00001:pair[0].draw(c,NAVY);return
  if q>=.99999:pair[1].draw(c,WHITE);return
  for i,m in enumerate(pair):
   vi=[1-q,q][i]
   color=[NAVY,WHITE][i]
   op=e(vi,.412,.527)
   if op<.005:continue
   p=mapto(m,lambda x,y:self.project(x,y,i),step=3.)
   draw(c,p,ink(color,op))

def roll_open(c,t,n):
 a=translated();b=greeting()
 u,v=parts(a,b)
 imm,land,positions=pivot(t,a,b)
 wings=[]
 for j,s in enumerate((-1,1)):
  r=Side(t,n,s,positions[j],imm[j],land[j])
  wings.append(r)
  r.paper(c)
 for j,r in enumerate(wings):
  r.print(c,(u[j*2],v[j*2]))
 printed(c,t,positions,a,b,n)

def live(c,t,text,accent):
 # The printed pair of letters leaves the word in the exact positions of
 # the editorial type. Keep the 974 impact and timing of the lifted F.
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
 # Carry the selection from the pronoun to the new recipient.
 line=greeting()
 l,r=bounds_of(translated(),line)[1]
 left=gentle(t,916,939)
 right=gentle(t,906,935)
 start=lerp(l,r,left)
 finish=lerp(r,line.box[2]+26,right)
 return start,finish,left,right

def windowed(l,r,pl=0.,pr=0.,bend=1.,top=-18,bt=H+18):
 # Optical continuity of the selection while the upper corners roll.
 y=Y
 return path([(l-21*bend*pl,top),(l+145*bend*pl,y-162,l-50*bend*pl,y+106,l-45*bend*pl,bt),
     (r-58*bend*pr,bt),(r+112*bend*pr,y+110,r+59*bend*pr,y-343,r-106*bend*pr,top)])
def clipped(c,t,p,paper,txt,mark):
 c.save()
 c.clipPath(p,doAntiAlias=True)
 rect(c,-6,-6,W+6,H+6,paper)
 live(c,t,txt,mark)
 c.restore()
def sheet(c,t,n):
 l,r,p,q=axis(t)
 field=BLUE
 rect(c,-3,-3,W+3,H+3,field)
 end=live(c,t,WHITE,WHITE)
 if n==1:
  # Carry the selected field outward at the position of the actual control,
  # expanding first to the right in “friend?”, then towards “To”.
  v0=gentle(t,944,969);v1=gentle(t,949,968)
  shape=windowed(lerp(l,-67,v0),lerp(r,W+75,v1),bell(p)-1.77*bell(v0),bell(q)+bell(v1))
  tint=mix(PRESS_SELECTED,WHITE,e(t,936,967))
  clipped(c,t,shape,tint,mix(BLUE,NAVY,e(t,933,948)),BLUE)
 elif n==2:
  # The entire white sheet rises behind the little control. The top of
  # the control contains the peak of the lift at the point of contact.
  shape=windowed(l,r,bell(p),bell(q))
  clipped(c,t,shape,PRESS_SELECTED,BLUE,BLUE)
  bx,by,bx1,by1=control(t)
  op=gentle(t,929,969)
  y=lerp(H+23,-38,op)
  m=.5*(bx+bx1)
  d=346*bell(op)
  side=path([(-16,y+d),(m*.5,y+d,m*.77,y-d*.54,m,y-d*.54),
    (m+(W-m)*.25,y-d*.54,W*.8,y+d,W+16,y+d),(W+16,H+8),(-16,H+8)])
  clipped(c,t,side,WHITE,NAVY,BLUE)
 elif n==3:
  # A turning corner of the white paper grows from the control.
  shape=windowed(l,r,bell(p),bell(q))
  clipped(c,t,shape,PRESS_SELECTED,BLUE,BLUE)
  bx,by,bx1,by1=control(t)
  op=gentle(t,933,968)
  ax=lerp(bx,-335,op)
  x1=lerp(bx1,W+299,op)
  y=lerp(by,-344,op)
  y1=lerp(by1,H+191,op)
  k=bell(op)
  rr=8+185*k
  window=sk.Path()
  window.addRoundRect(sk.Rect.MakeLTRB(ax,y,x1,y1),rr,rr)
  clipped(c,t,window,WHITE,NAVY,BLUE)
 if end is not None:original.formal_lift(c,t,end)
 if t>=933:original.formal_then_familiar(c,t)

def frame(c,t,n=2):
 if n==0 or t<793 or t>=982:assembly.frame(c,t);return
 if t<833:hold(c,t);return
 if t<863.5:run(c,t);return
 if t<891:roll_open(c,t,n);return
 sheet(c,t,n)

