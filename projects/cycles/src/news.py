"""The returning reports leave in reverse order. Three tiny marks ink the word everyone."""
from product import *
import hinge
SO=title('So support',151.,X,206.)
CAN=title('So support can give',145.,X,316.)
EVERY=title('everyone',238.,X,573.)
ONE=EVERY.select('one')
PREFIX=EVERY.select('every')
FINAL=title('So support can give everyone',118.,X,364.)
NEW=title('the good news.',216.,X,607.)
OLD=CAN.select('So support')
PRINT=FINAL.select('So support can give')
LIFT=FINAL.select('everyone')
GOOD=tuple(NEW.select(q) for q in ('the','good','news.'))
INDIGO_PALE=0xFFCED2FF
HERO=0xFFF9F9FF
PARCHMENT=0xFFF6F6FD
VIOLET=0xFF5163CA
TEAL=0xFF3B8A7B
PEACH=0xFFC86541
STRONG=(VIOLET,TEAL,PEACH)
LAST_Y=817.
REPLY_XS=(772.,960.,1148.)
REPLY_Y=708.

def voice_close(d,f,i):
 t=2197.+(2.-i)*2.8
 p=ease(f,t,t+20.)
 if p>.999:return
 ink,b=hinge.voice(i)
 dx=hinge.voice_anchor(i)
 right=ink.ink[2]+dx
 x=mix(right+180.,hinge.COLUMN-135.,p)
 y=hinge.ROWS[i]
 plane=poly([(425.,y-76.),(x-69.,y-76.),(x+69.,y+76.),(425.,y+76.)])
 with d.cut(plane):
  with d.pose(-57.*p,0.):hinge.text_line(d,i,f,1.-.6*p)
def mark(f,i):
 t=(2214.,2210.,2205.)[i]
 p=ease(f,t,t+37.)
 q=ease(f,2340.+i*2.,2397.+i*2.)
 lock=ease(f,2392.+i*8.,2416.+i*8.)
 x0=hinge.COLUMN
 y0=hinge.ROWS[i]
 dx=mix(x0,(689.,960.,1231.)[i],p)
 dy=mix(y0,LAST_Y,p)
 dx+=(-71.,47.,88.)[i]*sin(pi*p)
 dy+=(112.,89.,35.)[i]*sin(pi*p)
 s=mix(80.,104.,p)
 x=mix(dx,REPLY_XS[i]+(i-1)*21.,q)-(i-1)*21.*lock
 y=mix(dy,REPLY_Y+44.,q)-44.*lock
 size=mix(s,94.,q)-7.*lock
 return x,y,size,sin(pi*p)*(-17.+i*15.)
def marks(d,f,a=1.,tint=0.):
 for i in range(3):
  x,y,h,angle=mark(f,i)
  col=color(hinge.MARKS[i],STRONG[i],tint)
  avatar(d,i,x,y,h,c=col,a=a,turn=angle)

def start(d,f):
 p=ease(f,2187.,2215.)
 v=ease(f,2210.,2237.)
 x=mix(X,OLD.anchor()[0],p)
 y=mix(SO.baseline,CAN.baseline,v)
 h=mix(151.,145.,p)/151.
 with d.pose(x-X*h,y-SO.baseline*h,h):
  for i,q in enumerate(('So','support')):
   ink=SO.select(q)
   t=2165.+i*7.
   u=out(f,t,t+18.,3.)
   if u<.01:continue
   with d.cut((ink.ink[0]-6.,ink.ink[1]-4.,ink.ink[2]+6.,ink.ink[3]+3.)):
    with d.pose(0.,126.*(1.-u)):d.text(ink,HERO,u)
 # Pressure from the third word gives the subject its new position.
 right=x+h*(SO.ink[2]-X)
 for i,q in enumerate(('can','give')):
  ink=CAN.select(q)
  t=2207.+i*7.5
  u=out(f,t,t+18.,2.69)
  if u<.002:continue
  l=max(ink.ink[0]-4.,right+27.)
  with d.pose(0.,y-CAN.baseline):
   with d.cut((l,ink.ink[1]-3.,ink.ink[2]+7.,ink.ink[3]+3.)):
    with d.pose(0.,(1.-u)*133.):d.text(ink,HERO,u)

def gathering(d,f):
 # Before the answer is known, each end of the word carries the ink of one open conversation.
 if f<2229.:return
 if f<2257.:
  # One issue becomes everyone. First give 'one' its own beat, then let its prefix in.
  show=out(f,2229.,2243.,2.84)
  extend=ease(f,2239.,2257.)
  xx=mix(X,ONE.anchor()[0],extend)
  with d.cut((367.,387.,1548.,688.)):
   liftword(d,ONE,xx,ONE.anchor()[1]+(1.-show)*196.,1.,color(IRIS,hinge.MARKS[2],extend),show)
  rise=out(f,2242.,2257.,2.1)
  if rise>.001:
   dx=xx-ONE.anchor()[0]
   tint=grad((691.,584.),(862.,516.),(0.,hinge.MARKS[0]),(.46,hinge.MARKS[0]),(.47,hinge.MARKS[1]),(1.,hinge.MARKS[1]))
   with d.cut((293.,438.,ONE.ink[0]+dx-4.,694.)):
    with d.pose(dx,189.*(1.-rise)):d.text(PREFIX,tint,rise)
  return
 change=ease(f,2258.,2288.)
 rise=ease(f,2272.,2299.)
 x=mix(X,LIFT.anchor()[0],change)
 y=mix(EVERY.anchor()[1],LIFT.anchor()[1],rise)
 scale=mix(1.,118./238.,change)
 alloy=1.-smooth(f,2259.,2286.)
 with d.pose(x-X*scale,y-573.*scale,scale):
  if alloy<.002:
   d.text(EVERY,INDIGO_PALE)
   return
  colors=[color(INDIGO_PALE,c,alloy) for c in hinge.MARKS]
  tint=grad((691.,584.),(862.,516.),(0.,colors[0]),(.46,colors[0]),(.47,colors[1]),(1.,colors[1]))
  d.text(PREFIX,tint);d.text(ONE,colors[2])
  hit=crest(f,2246.,2254.,2275.)
  if hit>.005:
   # The three press joints close without leaving gaps or visible seams.
   for i,u in enumerate((-93.,127.)):
    col=grad(loc(u-55.,0.,X,573.),loc(u+51.,0.,X,573.),
     (0.,alpha(WHITE,0.)),(.46,alpha(WHITE,.36)),(.53,alpha(WHITE,.7)),(1.,alpha(WHITE,0.)))
    d.text(EVERY,col,hit*.66)

def sentence(d,f):
 if f<2237.:
  start(d,f)
 else:
  u=ease(f,2258.,2288.)
  if u<.999:
   x=mix(X,PRINT.anchor()[0],u)
   y=mix(CAN.baseline,PRINT.baseline,u)
   liftbase(d,CAN,x,y,mix(1.,118./145.,u),color(HERO,0xFFE2E5F5,u),1.,.5)
  else:d.text(PRINT,0xFFE2E5F5)
 gathering(d,f)
def good_news(d,f):
 for i,p in enumerate(GOOD):
  entry=(2278.,2286.,2297.)[i]
  u=out(f,entry,entry+20.,2.65)
  if u<.001:continue
  dye=between(f,entry,entry+9.,2319.+i*5.,2346.+i*5.)
  c=color(HERO,hinge.MARKS[i],dye*.9)
  x,y=p.anchor()
  # A single word-shaped exposure from each former report. Let the following word give this one space.
  if u<.999:
   with d.cut((p.ink[0]-7.,475.,p.ink[2]+6.,722.)):
    with d.pose(0.,174.*(1.-u),1.-.106*(1.-u),pivot=(x,y)):d.text(p,c,u)
  else:d.text(p,c)
def assembly(d,f):
 hinge.depth(d,f)
 for i in range(3):voice_close(d,f,i)
 sentence(d,f)
 if f>=2278.:good_news(d,f)
 marks(d,f)
def scene(d,f):
 if f<2165.:hinge.scene(d,f)
 else:assembly(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 2322.)
 d.save('news.png')
