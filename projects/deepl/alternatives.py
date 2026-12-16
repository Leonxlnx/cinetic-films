"""A change in preference given room inside the German article."""
from controls import *
import agreement
import gift,fount
import overture
from permutation import whole_shape

def prefer():return T('Prefer “a moment”?',145,X,341)
def choose():return T('Pick an alternative.',119,X,190)
def prior():return U(CASUAL,128,X,630)
def current():return U(CASUAL,92,X,414)

def unpack(c,t):
 # A cut on the restored noun reverses figure and ground.
 q=gentle(t,1427,1471)
 dark=t<1467
 if dark:c.drawPaint(paint(NAVY))
 if t<1455:agreement.header(c,t)
 A=agreement.gentle_pair();B=prior()
 ground=WHITE if dark else NAVY
 col=agreement.POWDER if dark else BLUE
 bridge(c,A.part('Hast'),B.part('Hast'),q,mix(agreement.POWDER,WHITE,e(t,1427,1450)) if dark else NAVY)
 bridge(c,A.part('du'),B.part('du'),q,ground)
 # Open the two words behind du as its right edge moves left. No letter
 # of the German article ever passes through the departing pronoun.
 room=lerp(A.part('du').box[2]-B.part('du').box[2],0,q)
 gap=1+(1-q)*.032
 c.save()
 c.translate(B.part('du').box[2]+room,0)
 c.scale(gap,1)
 c.translate(-B.part('du').box[2],0)
 for m,start,inkcol in [(B.part('eine'),1439,ground),(B.part('Minute?'),1449,col)]:
  reveal(c,m,t,start,start+21,inkcol,dy=73,rise=.27)
 c.restore()
 if t>=1467:
  T1=prefer()
  flit(c,T1,t,[1466,1474,1483],20,[NAVY,BLUE,BLUE],74,BLUE)
def choice_setup(c,t):
 A=prefer();M=prior()
 A.accent(c,'“a moment”?')
 r=lerp(M.part('Minute').box[1]-120,M.part('Minute').box[3]+120,e(t,1503,1558))
 word=M.part('Minute?')
 M.before('Minute?').draw(c,NAVY)
 g=grad((0,r-100),(0,r+100),[BLUE,0xff38a9ff,BLUE],[0,.53,1])
 word.draw(c,g)
def alternative_text(c,t):
 # The P stays on the page, carrying the two English instructions.
 A=prefer();B=choose()
 q=gentle(t,1557,1599)
 P=A.part(0);P2=B.part(0)
 bridge(c,P,P2,q,NAVY)
 if t<1581:
  u0=e(t,1557,1581)
  tail=A.after('P')
  c.save()
  c.translate((P2.x-P.x)*q,(P2.y-P.y)*q)
  front=A.range(1,len('Prefer'))
  for m,col in [(front,NAVY),(A.after('Prefer'),BLUE)]:
   m.draw(c,col,dy=-24*u0,sy=1-u0,opacity=1-u0**3)
  c.restore()
 if t>1577:
  c.save()
  c.translate((P.x-P2.x)*(1-q),(P.y-P2.y)*(1-q))
  for m,delay,k in [(B.range(1,4),0,NAVY),(B.part('an'),4,NAVY),(B.part('alternative.'),7,BLUE)]:
   u0=roll(t,1577+delay,1596+delay)
   m.draw(c,k,dy=(1-u0)*13,sy=u0,opacity=limit(u0*2.7))
  c.restore()
def body(c,t):
 A=prior();B=current()
 q=gentle(t,1559,1604)
 c.save()
 c.translate(0,lerp(A.y,B.y,q))
 c.translate(X,0);k=lerp(A.size/B.size,1,q)
 c.scale(k,k);c.translate(-X,-B.y)
 m=B.part('Minute')
 sel=e(t,1595,1617)
 overture.poly_select(c,m,sel,0,1,PRESS_SELECTED,pad=15)
 B.accent(c,'Minute?',mix(BLUE,PRESS_INK,e(t,1590,1607)),mix(NAVY,PRESS_INK,q))
 c.restore()
def choice(c,t):
 n=choose()
 q=gentle(t,1679,1696)
 n.accent(c,'alternative.',dy=-85*q,opacity=1-q,sy=1-.19*q)
 if t<=1680:body(c,t)
 else:transfer(c,t)
 # The dropdown closes away from the rising line.
 U0=current()
 m=U0.part('Minute')
 close=max(0,t-1681)
 alt_t=t+close*.65
 # Leave the lower edge of the moving text clear of the closing flyout.
 alternative_window(c,alt_t,x=m.x-93,y=721+148*e(t,1680,1700),scale=1.22)
def face_change(c,A,B,q,col=NAVY):
 if q<=.00001:A.draw(c,col);return
 if q>=.99999:B.draw(c,col);return
 for (i,a,_),(j,b,_) in zip(A.chars,B.chars):
  assert i==j
  coords=tween((a.x,a.y,a.w,a.h),(b.x,b.y,b.w,b.h),q)
  whole_shape(c,a,b,q,coords,col)
def transfer(c,t):
 # Resolve typography in the same gesture, including real counterforms.
 old=current();new=gift.question()
 q=gentle(t,1682,1701)
 a=old.part('Minute');b=new.part('Minute')
 l,y,r,d=tween(a.box,b.box,q)
 cover=1-e(t,1683,1699)
 if cover>0:rect(c,l-9.15,y-15,r+9.15,d+15,alpha(PRESS_SELECTED,cover),4.35)
 fount.transfer(c,t,4,old,new,q,mix(PRESS_INK,NAVY,q))
def frame(c,t):
 if t<1503:unpack(c,t)
 elif t<1557:choice_setup(c,t)
 elif t<1604:
  alternative_text(c,t);body(c,t)
 elif t<1701:choice(c,t)
 else:gift.frame(c,t)

