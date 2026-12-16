"""Completion exposes an already-enabled preference and releases the three conversations."""
from product import *
import commit
HEAD=title('With the Intercom® integration,',119.,X,249.)
TRIO_LINE=title('all three chats',171.,X,408.)
REOPEN=title('reopen.',266.,X,661.)
WORDS=tuple(TRIO_LINE.select(w) for w in ('all','three','chats'))
BED=0xFF414FBB
BRIGHT=0xFF6778DF
NIGHT=0xFF303A8F
TOGGLE=0xFF5E6AD2
ACTIVE_COL=0xFF99A2FF
TRACK_Y=720.
TRACK_X=1515.
TRACK_W=142.
TRACK_H=84.
SUPPORT='Choose when to automatically reopen Intercom® conversations that are linked to a Linear issue.'
FROM_X=commit.CHECK_X
FROM_Y=603.
GLASS=0xFF1F202B
RIM=0xFF30323E
ACCENT=0xFF606DDB
def activated(d,x=TRACK_X,y=TRACK_Y,s=1.,a=1.,power=0.,knob=True):
 if a<.002:return
 # The knob starts in the on position. No delayed activation is implied.
 p=color(TOGGLE,0xFF7F8CFF,.53*power)
 with d.pose(x,y,s):
  d.box(-71.,-42.,142.,84.,p,42.,a)
  d.box(-71.,-42.,142.,84.,color(p,IRIS,.6),42.,a*.63,w=2.)
  if knob:
   d.circle(29.,2.2,32.,BLACK,a*.24,blur=2.2)
   d.circle(29.,0.,32.,color(MIST,WHITE,power),a)
def finish(d,f):
 p=ease(f,1859.,1882.)
 close=smooth(f,1854.,1876.)
 if p>.999 and close>.999:return
 # Clear the text first. The completed state travels at its own rate to the matching preference.
 if f<1854.:
  commit.opened(d,1850.);return
 x,y=commit.ANNOUNCE.anchor()
 with d.pose(0.,-46.*close):
  src=commit.link.INDEX
  q=commit.REPORT_KEY
  liftword(d,src,*q.anchor(),(q.ink[2]-q.ink[0])/(src.ink[2]-src.ink[0]),IRIS,1.-close)
 # Keep the word together as it closes into the same depth plane as the check.
 with d.pose(39.*p,0.,1.-.33*p,cos(.5*pi*p),pivot=(x,y)):
  d.text(commit.ANNOUNCE,WHITE,1.-p)
def settings(d,f,a=1.,begin=1.):
 if a<.002:return
 s=(1.-begin)*59.
 shell=begin
 flare=crest(f,1923.,1935.,1963.)
 with d.pose(0.,s):
  l=183.;t=404.;w=1554.;h=425.
  base=color(GLASS,0xFF303247,.28*flare)
  d.box(l,t,w,h,base,27.,a*shell)
  d.box(l,t,w,h,RIM,27.,a*shell,w=2.35)
  d.ui('Automate ticket reopening',53.,253.,482.,UI_PRIMARY,a*shell,weight=475)
  d.ui(SUPPORT,31.7,254.,554.,UI_DUST,a*shell,weight=421)
  d.box(l+1.,609.,w-2.,1.95,0xFF343744,a=a*shell)
  d.ui('An issue is completed',57.,254.,TRACK_Y,UI_PRIMARY,a*shell,weight=451)
def transition(d,f):
 # Use one uninterrupted check-to-switch motion, preserving the orientation and the active state.
 a=ease(f,1869.,1899.)
 dx=mix(FROM_X,TRACK_X+29.,a)
 dy=mix(FROM_Y,TRACK_Y,a)+86.*sin(pi*a)
 turn=smooth(f,1882.,1901.)
 if f>=1898.:activated(d,a=out(f,1898.,1906.),power=crest(f,1924.,1938.,1965.),knob=False)
 radius=mix(205.*.435,32.,a)
 tint=color(commit.PALETTE,MIST,turn)
 amount=1.-smooth(f,1884.,1897.)
 if f>1906.:tint=color(MIST,WHITE,crest(f,1924.,1938.,1965.))
 if f>=1901.:d.circle(dx,dy+2.2,32.,BLACK,.24*smooth(f,1901.,1906.),blur=2.2)
 d.circle(dx,dy,radius,tint)
 if amount>.002:
  check(d,dx,dy+radius*.034,2.046*radius,UI_BG,amount)
def integration(d,f,depart=0.):
 u=out(f,1875.,1899.,2.6)
 if u<.002 or depart>.999:return
 # Keep the referential phrase together in unstyled text, including its registered sign.
 with d.pose(0.,67.*(1.-u)-89.*depart):
  d.text(HEAD,WHITE,u*(1.-depart))
def live(d,f):
 d.field(UI_BG)
 if f<1884.:finish(d,f)
 begin=out(f,1892.,1906.,2.8)
 settings(d,f,1.,begin)
 if f>=1854.:transition(d,f)
 integration(d,f)
def face(d,t):
 # The spacious face below the active preference carries both lines of the new claim.
 color0=color(BED,0xFF4F5FCC,t*.85)
 d.field(grad((188.,1190.),(1620.,-70.),(0.,color(NIGHT,BED,.18)),(.49,color0),(1.,color(BRIGHT,0xFF8592E7,.22))))
def depth(d,f):
 t=between(f,1952.,1996.,2102.,2152.)
 if t>.999 and f<2080.:lightplate(d,face,(1.,))
 else:face(d,t)
def opening_strip(d,f):
 # The active track grows from behind the knob. It folds out into a long reveal for three words.
 u=ease(f,1945.,1987.)
 h=TRACK_H+1390.*ease(f,1963.,2002.)
 right=mix(TRACK_X+71.,2010.,u)
 left=mix(TRACK_X-71.,-189.,u)
 center=TRACK_Y-180.*ease(f,1956.,2002.)
 edge0=center-.5*h;edge1=center+.5*h
 rad=mix(42.,0.,ease(f,1950.,1990.))
 gate=pathrect(left,edge0,right-left,h,rad)
 light=sin(pi*u)
 if light>.001:
  d.box(left,edge0+15.,right-left,h,BLACK,rad,.32*light,blur=16.)
 with d.cut(gate):
  depth(d,f)
  d.field(TOGGLE,1.-smooth(f,1950.,1982.))
  if light>.001:
   # An oblique reflection leaves the new reading surface as it opens.
   pos=left+min(1010.,(right-left)*.74)
   prism=grad((pos-130.,center+110.),(pos+138.,center-158.),
    (0.,alpha(IRIS,0.)),(.46,alpha(IRIS,.11)),(.53,alpha(WHITE,.29)),(.57,alpha(WHITE,.17)),(1.,alpha(WHITE,0.)))
   d.field(prism,light)
 if u<.999:
  d.path(gate,0xFFA8B2FF,.63*(1.-u),w=2.)
  k=smooth(f,1948.,1979.)
  rr=32.*(1.-k)
  if rr>.35:
   d.circle(right-42.,center+2.,rr,BLACK,.19*(1.-k),blur=2.)
   d.circle(right-42.,center,rr,color(WHITE,MIST,.46),1.-k)
def chats(d,f):
 # Keep each word on its own seat while the sentence takes the center.
 x0=X;y0=mix(641.,408.,ease(f,1993.,2021.))
 scale=mix(.92,1.,ease(f,1993.,2021.))
 with d.pose(x0-X*scale,y0-408.*scale,scale):
  for i,p in enumerate(WORDS[::-1]):
   # The opening runs right to left, so the first copy exposed is the end of the phrase.
   t=1978.+(2-i)*6.5
   n=out(f,t,t+17.,2.93)
   if n<.002:continue
   with d.cut((p.ink[0]-5.,329.,p.ink[2]+6.,480.)):
    with d.pose(0.,(1.-n)*141.):d.text(p,WHITE,n)
def example(d,f):
 # The whole word arrives together. Its counters will admit the returning customer marks.
 rise=out(f,2009.,2038.,2.31)
 if rise<.002:return
 x,y=REOPEN.anchor()
 with d.pose(0.,105.*(1.-rise),.78+.22*rise,pivot=(x,y)):
  d.text(REOPEN,color(IRIS,WHITE,rise),rise)
def stage(d,f):
 if f<2002.:
  d.field(UI_BG)
  output=ease(f,1952.,1969.)
  settings(d,f,1.-output,1.)
  opening_strip(d,f)
  integration(d,f,ease(f,1976.,1999.))
 else:depth(d,f)
 if f>=1978.:chats(d,f)
 if f>=2009.:example(d,f)
def scene(d,f):
 if f<1854.:commit.scene(d,f)
 elif f<1945.:live(d,f)
 else:stage(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 1928.)
 d.save('intercom.png')
