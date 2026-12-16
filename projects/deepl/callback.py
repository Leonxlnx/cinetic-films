"""The shared letters.

A target-language article sets three letters of the next sentence.
Those same three letters survive a turn of two outer leaves.
Then I E goes to the formal address. N turns upside down to complete du.
"""
from binding import panel
def leaf(*p):return panel(*p,style=4)
from crease import *
import gift
import glaze

def old_head():return T('Even the little words agree.',113,X,380)
def old_answer():return T('Hast du einen Moment?',142,X,652)
def client():return T('But what if your new client',134)
def friend():return T('is your oldest friend?',155)
def polite():return T('Sie',239,559,Y)
def familiar():return T('du',239,1361,Y)
def answer():return T('You decide which “you”.',144)
def relay(c,t):
 # Lift the same i e n from einen. The second n came from Minute.
 A=old_head();B=old_answer();C=client()
 if t<=1964:
  A.accent(c,'little words');B.accent(c,'einen');return
 old=1-e(t,1964,1978)
 if old>0:
  for m,col in ((B.range(0,7),NAVY),(B.part(8),BLUE),(B.part(10),BLUE),(B.range(14),NAVY)):
   m.draw(c,col,dy=101*(1-old),sy=.48+.52*old,opacity=old)
 # The leading words change purpose in a horizontal fold.
 for j,(a,b) in enumerate(zip(A.words[:4],C.words[:4])):
  # The two inner words trade their combined width at one shared
  # tangent. This prevents “what” from reaching into the old “little”.
  delay=(0.,2.1,2.1,6.6)[j]
  q=e(t,1964+delay,1995+delay)
  hinge(c,a,b,q,BLUE if j in (2,3) else NAVY,NAVY,light=0xff70bcf8)
 # Keep "new" up until its neighbour is seated.
 old=e(t,1974,1986)
 A.words[-1].draw(c,NAVY,dy=36*old,sy=1-old)
 q=gentle(t,1972,2011)
 k=bell(q)
 g=gentle(t,1972,1986)
 m=C.part('ien')
 x=lerp(955,m.x,q)
 y=112*(1-q)+98*k
 jump=bump(t,1969,1989,2009)
 scal=1+jump*.315
 def target(b):return tuple((a0-axis)*scal+center for a0,axis,center in
  zip(b.box,(m.x,Y,m.x,Y),(x,Y+y,x,Y+y)))
 for j,r in enumerate((9,11,12)):
  a=B.part(r);b=C.part(23+j)
  a.fit(c,tween(a.box,target(b),g),BLUE)
 if t>1986:
  # Narrow faces open outwards, around the i and final n.
  for mark_,side,a0 in [(C.part('cl'),-1,1986),(C.part(26),1,1988)]:
   k0=roll(t,a0,2012)
   if k0<=0:continue
   c.save()
   c.translate(x,Y+y)
   c.scale(scal,scal);c.translate(-m.x,-Y)
   edge0=mark_.box[2 if side==-1 else 0]
   mark_.draw(c,mix(SKY,BLUE,k0),sx=sin(k0*pi/2),sy=1+.1*sin(pi*k0),anchor=(edge0,Y))
   c.restore()
 last=C.words[-2]
 k0=roll(t,1991,2011)
 if k0>0:
  cap=target(C.part('cl'))[0]-(C.part('cl').box[0]-last.box[2])
  allow=u(cap,last.box[0],last.box[2])
  last.draw(c,NAVY,dy=-42*(1-k0),sx=allow,sy=k0,opacity=limit(allow*2),anchor=(last.box[0],last.y))
def start(c,t):
 A=client()
 A.before('client').draw(c,NAVY)
 m=A.part('client')
 shade=rake(lerp(m.box[0]-155,m.box[2]+155,e(t,2017,2076)),m.y,155,BLUE,BLUE,0xff51a8e7,.23)
 m.draw(c,shade)
def end(c,t):
 line=friend()
 line.accent(c,'friend?')
def fold(c,t,swell=.425):
 # Make space before oldest and keep the shared ien visible.
 A=client();B=friend()
 if t<=2064:start(c,t);return
 if t>=2156:end(c,t);return
 pos=gentle(t,2075,2136)
 left=A.part('your');right=B.part('your')
 mleft=lerp(left.box[0],right.box[0],pos)
 mright=lerp(left.box[2],right.box[2],pos)
 # At the heart of the question the outer noun leans into the thought.
 # The shared letters stay upright. The whole line remains balanced.
 lift=bump(t,2064,2105,2156)
 inflate=1+swell*lift
 J0=lerp(A.box[0],B.box[0],pos);J1=lerp(A.box[2],B.box[2],pos)
 mid=lerp(A.part('client').box[0],B.part('friend?').box[0],pos)
 deflate=1-(inflate-1)*(J1-mid)/(mid-J0)
 x0=J0+lift*8
 x1=x0+(mid-J0)*deflate+lift*18
 c.save();c.translate(x0,Y);c.scale(deflate,deflate);c.translate(-J0,-Y)
 bridge(c,left,right,pos,NAVY)
 # The lead contracts into the first two letters of the next phrase.
 k=e(t,2080,2119)
 v=abs(cos(k*pi));low=sin(k*pi)
 lead=A.before('your') if k<.5 else B.part('is')
 G=lerp(left.box[0]-A.before('your').box[2],right.box[0]-B.part('is').box[2],pos)
 if v>.001:
  lead.draw(c,mix(NAVY,BLUE,.81*low),dx=mleft-G-lead.box[2],dy=-28*low,
            sx=1-.46*low,sy=v,anchor=(lead.box[2],lead.y))
 n=A.part('new');O=B.part('oldest')
 q=e(t,2081,2123)
 v=abs(cos(q*pi));low=sin(q*pi)
 part=n if q<.5 else O
 x=lerp(n.box[0]-left.box[2],O.box[0]-right.box[2],pos)+mright
 if v>.001:
  part.draw(c,mix(NAVY,BLUE,.65*low),dx=x-part.box[0],dy=31*low,
            sx=1-.23*low,sy=v,anchor=(part.box[0],part.y))
 c.restore()
 c.save();c.translate(x1,Y);c.scale(inflate,inflate);c.translate(-mid,-Y)
 # A and B have different side bearings. The outer leaves turn clear
 # of the three letters which stay flat on the paper.
 l=A.part('cl');m=A.part('ien');r=A.part(26)
 L=B.part('fr');M=B.part('ien');R=B.part('d?')
 ql=e(t,2084,2131);qr=e(t,2089,2136)
 x0=lerp(m.box[0],M.box[0],pos)
 x1=lerp(m.box[2],M.box[2],pos)
 for a,b,q,side,edge0 in [(l,L,ql,-1,x0),(r,R,qr,1,x1)]:
  m0=m
  edge1=lerp(m0.box[0 if side<0 else 2],M.box[0 if side<0 else 2],q)
  c.save();c.translate(edge0-edge1,0)
  leaf(c,a,b,q,side,BLUE,BLUE);c.restore()
 bridge(c,m,M,pos,BLUE)
 c.restore()
def isolate(c,t):
 A=client();B=friend();U=T('client',236);V=T('friend',236)
 if t<2092:
  q=gentle(t,2065,2092);r=1-e(t,2064,2081)
  A.before('client').draw(c,NAVY,dx=-145*(1-r),opacity=r,sy=.25+.75*r)
  bridge(c,A.part('client'),U.all,q,BLUE)
 elif t<2124:
  q=u(t,2092,2124)
  l,m,r=U.split('ien');L,M,R=V.split('ien')
  leaf(c,l,L,roll(q,0,.92),-1,BLUE,BLUE)
  leaf(c,r,R,roll(q,.1,1),1,BLUE,BLUE)
  bridge(c,m,M,h(q),BLUE)
 else:
  q=gentle(t,2124,2158);r=roll(t,2136,2158)
  bridge(c,V.all,B.part('friend'),q,BLUE)
  if r>0:
   for j,m in enumerate(B.words[:3]):
    reveal(c,m,t,2134+j*4,2154+j*4,NAVY,dy=45)
   B.part('?').draw(c,BLUE,opacity=r,dx=(V.box[2]-B.part('friend').box[2])*(1-q))
def seam(c,x,tilt,heat,edge_color=BLUE):
 # A full-height paper joint. Contrast is carried by the two fields.
 pts=[(-350,-2),(x+542*tilt,-2),(x-542*tilt,H+2),(-350,H+2)]
 poly(c,pts,NAVY)
 if heat>0:
  glaze.standard(c,x,Y,tilt,130,[alpha(NAVY,0),alpha(edge_color,.42*heat),
      alpha(BLUE,0),alpha(NAVY,.106*heat),alpha(NAVY,0)],[0,.477,.499,.512,1])
def two(c,t,variant=0):
 A=friend();B=polite();D=familiar()
 p=gentle(t,2221,2265)
 q=gentle(t,2225,2259)
 xcut=lerp(-330,X,p);tilt=.20+.068*bell(p)
 seam(c,xcut,tilt,bell(p))
 gone=1-e(t,2218,2232)
 if gone>0:
  m=A.before('friend')
  m.draw(c,NAVY,dx=-100*(1-gone),dy=-55*(1-gone),opacity=gone,sy=.3+.7*gone)
  A.part('?').draw(c,BLUE,opacity=gone)
 def expose(c,side):
  a=A.part('ie');b=B.part('ie')
  k=e(t,2227,2254)
  col=WHITE if side<0 else BLUE
  leaf_q=e(t,2222,2257)
  l=A.part('fr');L=B.part('S')
  maj=lerp(a.box[0],b.box[0],q)
  dx=maj-lerp(a.box[0],b.box[0],leaf_q)
  # S coming onto the space released by the fr.
  g=abs(cos(pi*leaf_q))
  lift=sin(pi*leaf_q)
  M=l if leaf_q<.5 else L
  gap=lerp(a.box[0]-l.box[2],b.box[0]-L.box[2],q)
  M.draw(c,mix(col,SKY,lift*.5),dx=maj-M.box[2]-gap,dy=79*bell(q),
         sx=g,sy=1,anchor=(M.box[2],M.y))
  bridge(c,a,b,q,col,dy=79*bell(q))
 if q<1:
  for side in (-1,1):
   c.save();edge(c,xcut,Y,tilt,side,(-800,-300,2410,1360),aa=False)
   expose(c,side);c.restore()
 else:B.draw(c,WHITE)
 r=e(t,2227,2259)
 n=A.part(19);U=D.part('u')
 d=A.part(20);d1=D.part('d')
 bridge(c,d,d1,r,BLUE,dx=(d1.x-d.x)*(e(t,2234,2250)-r),dy=-155*bell(r))
 k=gentle(t,2227,2259)
 if k<=0:n.draw(c,BLUE)
 elif k>=1:U.draw(c,BLUE)
 else:
  l,a,b,h=tween(n.box,U.box,k)
  c.save();c.translate((l+b)/2+33*bell(k)*e(t,2236,2249),(a+h)/2+167*bell(k))
  c.rotate(180*k)
  if k<.5:n.fit(c,((l-b)/2,(a-h)/2,(b-l)/2,(h-a)/2),BLUE)
  else:
   c.rotate(-180);U.fit(c,((l-b)/2,(a-h)/2,(b-l)/2,(h-a)/2),BLUE)
  c.restore()
def frame(c,t,variant=0):
 if t<1964:gift.frame(c,t)
 elif t<2015:relay(c,t)
 elif t<2064:start(c,t)
 elif t<2164:
  if variant==1:isolate(c,t)
  else:fold(c,t,[.39,0,0,.78][variant])
 elif t<2218:end(c,t)
 else:two(c,t)

