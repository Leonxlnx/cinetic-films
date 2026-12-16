"""ENG-433 and ENG-441 settle into ENG-421. The cuts in the type are the three returning requests."""
from product import *
from foil import ONE,backing,printface
import triage
import illumination as rig
# The new clause is shaped as complete lines. One issue lands at exactly the location of that run.
CLAUSE=title('One issue keeps',152.,X,438.)
SUPPORT=title('all three requests.',152.,X,622.)
FIRST=CLAUSE.select('One issue')
KEEPS=CLAUSE.select('keeps')
SECOND=[SUPPORT.select(word) for word in ('all','three','requests.')]
BASE_BLUE=0xFF515DC8
BLUE_BED=0xFF333D8E
WELL=0xFF151B41
DIE=0xFF182049
DIE_LIGHT=0xFFB2BDFF
FIRST_X,FIRST_Y=FIRST.anchor()
ONE_COL=0xFFF9FAFF
HAND_Y=773.

def face(d,travel=.0,foil=1.,stamp=1.,flat=0.):
 """A narrow directional reflection passes through a microgroove just as the three faces meet."""
 if flat<.999:
  with d.pose(1.4,2.4):d.text(ONE,DIE,.39*stamp,blur=2.2)
  printface(d,ONE,0,3.8,1.8,'raise',1.)
 if flat>.001:d.text(ONE,ONE_COL,flat)
 if foil<.002:return
 # Phase is locked to the actual print. The groove material arrives with, then leaves with, its light.
 u=travel*620.
 pitch=12.8
 grooved=grad(loc(0,0),loc(pitch,0),(0.,0xFF5968D4),(.17,0xFF8F9FEC),(.58,0xFFDCE4FE),
  (.89,0xFFF3FAFF),(1.,0xFF5968D4),tile=sk.TileMode.kRepeat)
 # The source moves. The fine texture itself never crawls.
 with d.cut(section(u-202.,u+209.)):
  d.text(ONE,grooved,.71*foil)
  d.text(ONE,grad(loc(u-202.,0.),loc(u+209.,0.),
   (0.,0xFFE0E6FF),(.14,alpha(IRIS,.32)),(.36,alpha(A,.39)),(.52,alpha(B,.41)),
   (.68,alpha(C,.48)),(.85,alpha(WHITE,.46)),(1.,0xFFE0E6FF)),foil)
 register=1.-smooth(travel,-.79,.16)
 if register>.001:
  # The first exposure briefly remembers three distinct inks, then the light unifies them.
  d.text(ONE,grad(loc(-440.,0.),loc(440.,0.),(0.,alpha(A,.86)),(.323,alpha(A,.78)),
   (.338,alpha(B,.73)),(.63,alpha(B,.78)),(.639,alpha(C,.8)),(1.,alpha(C,.84))),register)
 # A wider two-lamp reflection lasts a fraction longer.
 d.text(ONE,grad(loc(u-410.,0.),loc(u+302.,0.),
  (0.,alpha(WHITE,0.)),(.22,alpha(WHITE,.03)),(.43,alpha(WHITE,.6)),
  (.47,alpha(WHITE,.19)),(.76,alpha(WHITE,.11)),(1.,alpha(WHITE,0.))),foil)

def canonical(d,x=X,y=Y,s=1.68,a=1.,glyph=1.,marks=0.):
 with d.pose(x,y,s):
  status(d,-385.,0.,53.,'backlog',a,tone=color(0xFF54A3C9,IRIS,glyph))
  d.ui(MASTER+'  '+SUBJECT,45.,-341.,0.,color(UI_PRIMARY,ONE_COL,glyph),a,weight=455)
 if marks>.001:
  for i in range(3):
   avatar(d,i,X+(i-1)*195.,Y+115.+30.*(1.-marks),64.*marks,a=marks)
def union(d,f):
 p=ease(f,653.,675.)
 lip=crest(f,652.,663.,675.)
 triage.scene(d,min(f,661.))
 d.field(UI_BG,smooth(f,653.,664.))
 # Bounds of the visible duplicate chip, including the optical radius.
 x=mix(990.,X,p);y=mix(HAND_Y,Y,p)
 width=mix(866.,2310.,p);height=mix(84.,1404.,p)
 rad=mix(14.,65.,lip)
 a=x-.5*width;b=y-.5*height
 shape=pathrect(a,b,width,height,rad)
 if lip>.002:
  d.box(a,b+12.,width,height,BLACK,rad,.4*lip,blur=19.)
 d.path(shape,color(0xFF2F343F,BLUE_BED,p))
 with d.cut(shape):
  d.field(grad((430.,1420.),(1620.,-430.),color(BLUE_BED,BLACK,.16),BLUE_BED,color(BLUE_BED,IRIS,.25)),p)
  canonical(d,x,y,1.+.68*p,1.,p,out(f,665.,675.))
 if lip>.002:
  d.path(shape,grad((a,b),(x,y),alpha(WHITE,.64),alpha(IRIS,.074)),lip,w=2.2)

def studio(d,p):
 tint=color(BASE_BLUE,BLUE_BED,(1.-p)*.11)
 # Real light enters from the opposite corner when the stack turns over.
 d.field(grad((88.,1220.),(1650.,-10.),(0.,color(tint,BLACK,.18)),(.63,tint),(1.,color(tint,WHITE,.14))))
def backdrop(d,f):
 p=between(f,683.,712.,753.,807.)
 if f<721. or d.scale<.355:studio(d,p)
 else:
  if p<.999:lightplate(d,studio,(0.,))
  lightplate(d,studio,(1.,),p)
def sourceface(d):
 d.field(grad((430.,1420.),(1620.,-430.),color(BLUE_BED,BLACK,.16),BLUE_BED,color(BLUE_BED,IRIS,.25)))
def valley(d):
 d.field(grad((480.,1190.),(1460.,-6.),WELL,0xFF2B3477,0xFF454EA3))
def front_light(d,f,light):
 if rig.ACTIVE:
  p=between(f,683.,712.,753.,807.)
  if p<.999:rig.surface(d,studio,rig.TURN,(0.,),scale=.375)
  rig.surface(d,studio,rig.TURN,(1.,),p,.375)
  face(d,light,foil=.88)
 else:
  backdrop(d,f)
  face(d,light,foil=.88)
def turn(d,f,idx,bounds,pivot,light):
 s=675.+idx*5.8
 u=ease(f,s,s+34.)
 departure=u<.5
 a=pi*(u if departure else u-1.)
 ca=cos(a);sa=sin(a)
 if ca<.006:return
 lo,hi=bounds
 with d.pose(X,Y,angle=-45.):
  with d.pose(pivot,0.):
   # Perspective along the material normal. At contact all three transforms are exactly the identity.
   d.cv.concat(sk.Matrix.MakeAll(ca,0,0,0,1,0,sa/4050.,0,1))
   with d.pose(-pivot,0.):
    with d.cut((lo-.47,-1950.,hi+.47,1950.)):
     with d.pose(angle=45.):
      with d.pose(-X,-Y):
       if departure:
        rig.surface(d,sourceface,rig.TURN,scale=.375)
        canonical(d,marks=1.-smooth(u,.072,.46))
       else:
        front_light(d,f,light)
     speed=abs(sa)
     if speed>.001:
      # Rolled light and one precise, luminous shoulder. No ghost inks.
      facing=color(0xFF0D143E,TRIO[idx],.09+.34*max(0.,-sa))
      d.box(lo,-1760.,hi-lo,3520.,facing,a=.62*speed)
      crest_x=pivot+sa*185.
      rig.strip(d,crest_x-350.,-1690.,700.,3380.,(
         (0.,alpha(WHITE,0.)),(.37,alpha(TRIO[idx],.09)),(.48,alpha(WHITE,.34)),
         (.64,alpha(TRIO[idx],.18)),(1.,alpha(TRIO[idx],0.))),speed)
      edge_width=min(69.,2.+speed*22.)
      rig.strip(d,lo,-1740.,edge_width,3480.,(
         (0.,WHITE),(.16,TRIO[idx]),(.24,alpha(PALE,.43)),(1.,alpha(PALE,0.))),speed*.9)
      rig.strip(d,hi-edge_width,-1740.,edge_width,3480.,(
         alpha(BLACK,0.),alpha(BLACK,.61)),speed*.85)

def exchange(d,f):
 light=mix(-1.24,1.38,ease(f,710.,758.))
 if f<=720.6:
  rig.surface(d,valley)
  pivots=(-279.,0.,282.)
  limits=(-1750.,-150.,120.,1750.)
  for i in [0,2,1]:
   turn(d,f,i,(limits[i],limits[i+1]),pivots[i],light)
 else:
  backdrop(d,f)
  trigger=ease(f,743.,769.)
  col=smooth(f,746.,771.)
  scale=mix(1.,152./278.,trigger)
  xx=mix(X,FIRST_X,trigger)
  yy=mix(Y,FIRST_Y,trigger)
  with d.pose(xx-X,yy-Y,scale,pivot=(X,Y)):
   face(d,light,1.-col,1.-col,col)
  if f>=750.:new_copy(d,f)
def new_copy(d,f):
 press=out(f,764.,781.)
 # 'keeps' is released from a shallow horizontal channel under the old edge.
 if press>.002:
  with d.cut((KEEPS.ink[0]-5.,KEEPS.ink[1]-1.,KEEPS.ink[2]+2.,KEEPS.ink[3]+2.)):
   with d.pose(0.,(1.-press)*176.):d.text(KEEPS,ONE_COL,press)
 for i,p in enumerate(SECOND):
  start=(776.,784.,792.)[i]
  u=out(f,start,start+19.,3.2)
  if u<.003:continue
  # The first letters arrive on the leading edge. The other end remains on the measure.
  delta=(1.-u)
  y=p.anchor()[1]+100.*delta
  with d.cut((p.ink[0]-10.,531.,p.ink[2]+12.,699.)):
   liftword(d,p,p.anchor()[0],y,1.-.083*delta,ONE_COL,u)

def sentence(d,f):
 p=ease(f,853.,878.)
 if p>.9999:return
 top=CLAUSE.anchor()[1]
 # The openings left by the two lines become the two rows of metadata and title.
 with d.pose(0.,-86.*p,1.-.083*p,pivot=(X,Y)):
  d.text(CLAUSE,ONE_COL,1.-p**2)
  d.text(SUPPORT,ONE_COL,1.-p**2)

def symbol_position(f,i):
 start=829.+i*5.4
 p=ease(f,start+18.,start+64.)
 u=out(f,start,start+15.,3.)
 x=(SECOND[0].anchor()[0]+155.,X,SECOND[-1].anchor()[0]+28.)[i]
 y=764.
 # A swept curve contacts each row at its own y while the first mark stays pinned.
 peak=(-74.,-31.,24.)[i]*sin(pi*p)
 h=mix(82.,63.,p)*u
 x=mix(x,284.,p)
 y=mix(y,551.+i*150.,p)+peak+35.*(1.-u)
 return x,y,h,p,u

def company(d,i,y,f,icon=True,upper=1.,accent=0.):
 x=218.;w=1484.;h=119.
 onset=(885.,894.,903.)[i]
 u=out(f,onset,onset+19.,3.1)
 a=upper*u
 if a<.002:return
 # Aperture tracks the glyph along the row but does not scale text.
 tint=color(0xFF18191B,0xFF222631,accent)
 extent=w*(.15+.85*ease(f,onset-1.,onset+21.))
 d.box(x,y-h*.5,extent,h,tint,23.,a)
 with d.cut((x+3.,y-.5*h,x+extent-2.,y+.5*h)):
  if icon:avatar(d,i,284.,y,63.,a=a)
  d.ui(CLIENTS[i],52.,346.,y,UI_PRIMARY,a,weight=482)
  phrase=label(REPORTS[i],52.,736.,y,weight=423)
  d.text(phrase,color(0xFFB7BAC5,UI_PRIMARY,accent),a)
  if accent>.002:d.text(phrase.select('blank.'),TRIO[i],accent)
def request_header(d,f,top=125.,a=1.,state='backlog',visible=True):
 if a<.001:return
 with d.pose(0.,top-125.):
  r=issueid(d,246.,139.,MASTER,state,45.,a)
  person(d,r+111.,139.,49.,'ML',a)
  n=d.ui('mina',45.,r+152.,139.,UI_DUST,a,weight=458)
  priority(d,n.ink[2]+117.,139.,46.,0,UI_META,a)
  d.ui('No priority',45.,n.ink[2]+166.,139.,UI_DUST,a,weight=438)
  shadowrule(d,220.,213.,1494.,a)
  if visible:
   d.text(title(SUBJECT,82.,245.,317.,align=0.,weight=515,track=-.018,op=27.),UI_PRIMARY,a)

def request_body(d,f,amount=1.,icons=True):
 if amount<.002:return
 d.ui('Customer requests',48.,248.,432.,UI_DUST,amount,weight=435)
 for i in range(3):
  warm=crest(f,919.+i*6.,935.+i*5.,965.+i*5.)
  company(d,i,551.+i*150.,f,icons,amount,warm)

def delivery(d,f):
 switch=ease(f,848.,883.)
 # The plate opens behind three pre-registered marks, exposing the actual requests underneath.
 if switch<.999:
  backdrop(d,f)
  sentence(d,f)
 else:d.field(UI_BG)
 if .001<switch<.999:
  edge=1260.-switch*1420.
  # A single long soft edge matches the final text baseline.
  shade=grad((0.,edge-63.),(0.,edge+75.),alpha(UI_BG,0.),UI_BG)
  d.field(shade)
  if 0.<switch<1.:
   glow=sin(pi*switch)**2
   d.box(0.,edge-8.,W,16.,grad((0.,edge-8.),(0.,edge+8.),alpha(PERI,0.),alpha(IRIS,.22),alpha(INDIGO,0.)),a=glow)
 a=out(f,876.,893.)
 if a>.002:
  request_header(d,f,top=125.+26.*(1.-a),a=a)
  request_body(d,f,out(f,878.,897.),False)
 for i in range(3):
  x,y,h,t,u=symbol_position(f,i)
  if u>.001:avatar(d,i,x,y,h,a=u,turn=sin(pi*t)*(-8.+i*5.))

def scene(d,f):
 if f<653.:triage.scene(d,f)
 elif f<675.:union(d,f)
 elif f<812.:exchange(d,f)
 else:delivery(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 f=int(sys.argv[1]) if len(sys.argv)>1 else 728
 d=Desk(1280);scene(d,f);d.save('merge.png')
