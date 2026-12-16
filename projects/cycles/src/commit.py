"""Typography in the foreground. A live PR merges, then one mapped issue status is set."""
from product import *
import link,rules,shards
import illumination as rig
LEAD=rules.WHEN
TAIL=rules.CODE.select('the code.')
INK=rules.TRIGGER
CENTER=shards.ATOM
FINISH=title('when you merge the code.',123.,X,268.)
EXIT_WORDS=[FINISH.select(w) for w in ('when you','merge','the code.')]
OPEN_X=1219.
STATUS_X=link.INDEX.ink[2]+89.
STATUS_Y=552.
OLD_BADGE=label('In Progress',46.,STATUS_X+42.,STATUS_Y,weight=442)
NEW_BADGE=label('Done',46.,STATUS_X+42.,STATUS_Y,weight=442)
ANNOUNCE=title('Done',219.,X+102.,606.,weight=467)
REPORT_KEY=title(MASTER,77.,X,382.,weight=467,track=-.012)
CHECK_X=ANNOUNCE.ink[0]-146.
PALETTE=0xFF717FF2
EXIT_START=1719.
EXIT_END=1752.

def layout(f):
 # Each unit has a true optical middle but shares the same final baseline.
 u=ease(f,1643.,1680.)
 v=ease(f,1646.,1681.)
 upper=ease(f,1664.,1689.)
 close=ease(f,EXIT_START,EXIT_END)
 source=(LEAD,INK,TAIL)
 initial=(159.,128.,128.)
 large=(108.,234.,108.)
 shore=(392.,960.,1528.)
 x=[]
 for i,p in enumerate(source):
  anchor=p.anchor()
  x0=mix(anchor[0],shore[i],u)
  y0=mix(p.baseline,584.,upper if i==0 else v)
  s0=mix(initial[i],large[i],u)
  target=EXIT_WORDS[i]
  x.append((mix(x0,target.anchor()[0],close),mix(y0,target.baseline,close),mix(s0,123.,close)))
 return x
def caption(d,f,a=1.,mode=0):
 if a<.002:return
 left,center,right=layout(f)
 for glyph,size,base in [(LEAD,159.,left),(TAIL,128.,right)]:
  x,y,h=base
  liftbase(d,glyph,x,y,h/size,WHITE,a,.5)
 x,y,h=center
 ratio=h/234.
 if f>=1729.:
  liftbase(d,CENTER,x,y,ratio,shards.END,a,.5)
 else:
  with d.pose(x-X*ratio,y-CENTER.baseline*ratio,ratio):shards.combine(d,f,mode)
def material(d,f):
 phase=between(f,1644.,1678.,1722.,1752.)
 if phase<.001:return
 d.field(shards.STAGE,phase)
 # Both sides of the lit type resolve to the issue's violet.
 pulse=between(f,1671.,1691.,1706.,1732.)
 if pulse>.001:
  p=smooth(f,1681.,1711.)
  left=mix(578.,910.,p)
  rig.lamp(d,left,518.,alpha(0xFF174238,.21),pulse)
  if rig.ACTIVE:
   size=1364.*756./677.
   d.bitmap(rig.lampmap(alpha(0xFF33255E,.32)),W-left-size*.5,522.-size*.5,size,size,pulse)
  else:d.field(radial(W-left,522.,756.,(0.,alpha(0xFF33255E,.32)),(1.,alpha(0xFF141028,0.))),pulse)

def pr_icon(d,x,y,size,step):
 if step<.002:pull(d,x,y,size,False,c=link.OPEN);return
 if step>.998:pull(d,x,y,size,True,c=link.MERGED);return
 tint=color(link.OPEN,link.MERGED,step)
 with d.pose(x,y,size):
  for xx,yy in ((-.255,-.264),(-.255,.264),(.255,.264)):
   d.circle(xx,yy,.099,tint,w=.08)
  d.line(-.255,-.16,-.255,.157,tint,.089)
  # The returning path attaches to the upper node on the left.
  p=sk.Path()
  end=lerps((-.007,-.264),(-.25,-.16),step)
  p.moveTo(.255,.165)
  p.cubicTo(*lerps((.255,-.219),(.197,-.18),step),
            *lerps((.255,-.264),(-.21,.124),step),*end)
  d.path(p,tint,w=.087)
  a=.12*(1.-smooth(step,.0,.68))
  if a>.005:
   d.path(linepath((end[0]+a,end[1]-a),end,(end[0]+a,end[1]+a)),tint,w=.087)

def request_live(d,f):
 start=out(f,1734.,1753.,2.9)
 leave=ease(f,1808.,1833.)
 a=start*(1.-leave)
 if a<.001:return
 y=link.PR_Y+(1.-start)*37.+leave*73.
 step=smooth(f,1758.,1778.)
 hot=crest(f,1750.,1766.,1798.)
 link.link_label(d,765.+(y-link.PR_Y),a)
 link.link_bed(d,y,a=a,hot=hot)
 link.link_description(d,y,a)
 link.tools(d,y,a)
 with d.layer(a,(1160.,y-43.,1491.,y+44.)):
  pr_icon(d,OPEN_X,y,54.+10.*hot,step)
  with d.cut((1263.,y-38.,1491.,y+38.)):
   if step<.999:link.open_label(d,y-82.*step,1.-step,False,False)
   if step>.001:link.open_label(d,y+82.*(1.-step),step,True,False)

def opened(d,f):
 start=out(f,1729.,1748.,2.75)
 if start<.001:return
 relief=ease(f,1807.,1844.)
 remove=ease(f,1796.,1816.)
 alter=smooth(f,1784.,1801.)
 mark=out(f,1797.,1809.,2.5)
 y=STATUS_Y+30.*(1.-start)
 with d.pose(0.,y-STATUS_Y):
  if remove<.999:
   alpha0=start*(1.-remove)
   code_icon(d,266.,STATUS_Y,58.,UI_META,alpha0)
   dots(d,1655.,STATUS_Y,50.,UI_META,alpha0)
   slot=mix(OLD_BADGE.ink[2],NEW_BADGE.ink[2],alter)
   cycle_icon(d,slot+99.,STATUS_Y,50.,UI_META,alpha0)
   d.ui('Cycle 24',46.,slot+138.,STATUS_Y,UI_DUST,alpha0,weight=442)
   with d.pose(0.,42.*remove):d.text(link.RESULT,UI_PRIMARY,alpha0)
  trigger=crest(f,1784.,1796.,1809.)
  if alter<.999:
   status(d,STATUS_X,STATUS_Y,54.*(1.-.4*alter),'started',start*(1.-alter),UI_BG)
   with d.cut((STATUS_X+23.,STATUS_Y-34.,OLD_BADGE.ink[2]+4.,STATUS_Y+34.)):
    with d.pose(0.,-72.*alter):d.text(OLD_BADGE,UI_DUST,start*(1.-alter))
  if alter>.002:
   cx=mix(STATUS_X,CHECK_X,relief)
   cy=mix(STATUS_Y,603.,relief)
   size=mix(54.+11.*trigger,205.,relief)
   tint=color(UI_BLUE,PALETTE,relief)
   status(d,cx,cy,size,'done',alter,UI_BG,tint,mark)
   if alter<.999:
    with d.cut((STATUS_X+23.,STATUS_Y-33.,OLD_BADGE.ink[2]+4.,STATUS_Y+34.)):
     with d.pose(0.,72.*(1.-alter)):d.text(NEW_BADGE,UI_DUST,alter)
   else:
    x,y0=lerps(NEW_BADGE.anchor(),ANNOUNCE.anchor(),relief)
    s=mix((NEW_BADGE.ink[2]-NEW_BADGE.ink[0])/(ANNOUNCE.ink[2]-ANNOUNCE.ink[0]),1.,relief)
    liftword(d,ANNOUNCE,x,y0,s,color(UI_DUST,WHITE,out(f,1801.,1822.)),1.)
  # The issue identifier rises independently, making room for the larger completion state.
  ahead=ease(f,1801.,1834.)
  x,y0=lerps(link.INDEX.anchor(),REPORT_KEY.anchor(),ahead)
  y0=mix(STATUS_Y,REPORT_KEY.anchor()[1],ease(f,1799.,1821.))
  s=mix(1.,(REPORT_KEY.ink[2]-REPORT_KEY.ink[0])/(link.INDEX.ink[2]-link.INDEX.ink[0]),ahead)
  liftword(d,link.INDEX,x,y0,s,color(UI_DUST,IRIS,ahead),start)

def sequence(d,f,mode=0):
 d.field(UI_BG)
 if f<1669.:
  k=ease(f,1641.,1669.)
  with d.pose(0.,152.*k):rules.settings(d,f,1.-k)
 material(d,f)
 u=ease(f,1790.,1816.)
 if u<.999:
  with d.pose(0.,-155.*u):caption(d,f,1.-u,mode)
 if f>=1728.:
  request_live(d,f)
  opened(d,f)
def scene(d,f):
 if f<1642.:rules.scene(d,f);return
 sequence(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 1702.)
 d.save('commit.png')
