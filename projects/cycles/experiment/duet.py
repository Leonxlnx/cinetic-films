"""A private insert study for the incoming and original issues. No write outside experiment/.

Same start, ending and track. The shared ending is the actual type in both reports and the body of
the word 'duplicates' becomes the label in the existing suggestion. All geometry is in 1080p units.
"""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
sys.path.insert(0,str(EX.parent/'src'))
from product import *
import triage as t

START=341.
END=496.
HEADING=title("Triage flags likely",132.,X,141.)
LARGE=title("duplicates.",239.,X,350.)
ROOT=LARGE.select('uplicate')
LABEL=label('Duplicate of',45.,253.,773.,weight=416)
ROOT2_IN_LABEL=LABEL.select('uplicate')
PRIMARY=title(DUP_TITLES[0],76.,210.,422.,align=0.,weight=530,op=27.)
PARALLEL=[title(s,104.,1630.,y,align=1.,base=True) for y,s in zip((651.,819.),(DUP_TITLES[0],SUBJECT))]
ENDING=[v.select("are blank") for v in PARALLEL]
PARTS=[PARALLEL[i].select(s) for i,s in enumerate(("PDF pages","Exported PDFs"))]
HUES=(B,A)
DEST=label(MASTER+'  '+SUBJECT,45.,649.,773.,weight=455)
TAGS=(KEYS[1],KEYS[0])
REF='are blank'
# Inter Display and the native labels have the same default variable family.
def aligned(s,m,x,y,**kw):
 first=title(s,m,0.,y,**kw)
 return title(s,m,x-first.ink[0],y,**kw)
def font_between(s,m,x,y,align=0.,native=0.,w=455,t=-.011):
 return aligned(s,m,x,y,align=align,weight=round(mix(460.,w,native)),op=round(mix(32.,14.,native)),
              track=mix(-.018,t,native),base=True)

def likely_pose(f):
 u=ease(f,423.,447.)
 x0,y0=HEADING.select('likely').anchor()
 return mix(x0,X,u),mix(y0,184.,u),mix(132./126.,1.19,u)
def heading(d,f):
 p=ease(f,346.,366.)
 drop=ease(f,417.,447.)
 # 'likely' stays continuously registered, including during the exit into the approved decision.
 for i,(piece,s) in enumerate(zip((t.TRI,t.ACT,t.LIKELY),('Triage','flags','likely'))):
  a=HEADING.select(s)
  x0,y0=piece.anchor()
  gain=1.;opacity=1.
  if i==1:
   u=out(f,331.,350.)
   x0+=27.*(1.-u);opacity=u
  if i==2:
   hold=out(f,339.,360.)
   gain=.84+.16*hold;opacity=hold
  x,y=lerps((x0,y0),a.anchor(),p)
  sz=mix(gain,132./126.,p)
  if i<2:
   leave=ease(f,423.+i*2.,445.+i*2.)
   x+=likely_pose(f)[0]-HEADING.select('likely').anchor()[0]-153.*leave
   opacity*=1.-leave
  elif f>=444.:continue
  elif f>=366.:x,y,sz=likely_pose(f)
  liftword(d,piece,x,y,sz,UI_PRIMARY,opacity,blur=drop*1.6*opacity*(1.-opacity))

def word_in(d,f):
 # Complementary pieces of one exact contour enter from opposite directions. The ink
 # turns to the customers' matching tones only after the two titles are readable.
 if f<=347.:return
 x0=LARGE.ink[0]
 span=LARGE.ink[2]-x0
 act=between(f,361.,384.,395.,412.)
 for j,part in enumerate(LARGE.clusters):
  l,t,r,b=part.ink
  phase=(part.anchor()[0]-x0)/span
  lag=phase*8.
  p=out(f,347.+lag,365.+lag,2.77)
  if p<.003:continue
  # The match travels back across 'duplicates' as the shared characters meet below.
  meet=between(f,369.+(1.-phase)*11.,383.+(1.-phase)*11.,398.+(1.-phase)*8.,416.)
  edge=350.+11.*sin(phase*pi*2.)-48.*meet
  if p>.999 and act<.003:
   d.text(part,IRIS);continue
  for i,sign in enumerate((-1.,1.)):
   # clip in contour space before motion, so there is no doubling or colored halo
   x=sign*35.*(1.-p)
   y=sign*78.*(1.-p)
   c=color(IRIS,HUES[i],act*(.25+.75*meet))
   with d.pose(x,y):
    mask=poly([(l-3.,edge+sign*221.),(r+3.,edge+sign*221.),
               (r+3.,edge+.34*(r-l)+.43*(-sign)),(l-3.,edge-.34*(r-l)+.43*(-sign))])
    with d.cut(mask):d.text(part,c,smooth(p,.005,.68))
 # A little polished light on the opposing faces while they meet.
 if 370.<f<410.:
  front=mix(575.,-552.,smooth(f,370.,410.))
  with d.cut(LARGE.path):hardlight(d,front,76.,.62*act,0.,X,350.,IRIS)

def root_geometry(f):
 home=ROOT.anchor()
 goal=ROOT2_IN_LABEL.anchor()
 # The inherited stem passes through the left gutter *before* the large report enters it.
 x=mix(home[0],goal[0],ease(f,418.,437.))
 y=mix(home[1],goal[1],ease(f,426.,445.))
 w=mix(239.,45.,ease(f,417.,439.))
 regular=ease(f,422.,440.)
 line=font_between("duplicates.",w,0.,0.,native=regular,w=416)
 med=line.select('uplicate')
 anchor=med.anchor()
 return x-anchor[0],y-anchor[1],line,regular
def word_out(d,f):
 dx,dy,ink,p=root_geometry(f)
 co=color(IRIS,UI_DUST,p)
 change0=smooth(f,433.,440.)
 change1=smooth(f,431.,438.)
 if f<445.:
  with d.pose(dx,dy):
   d.text(ink.select('uplicate'),co)
   for word,u,sign in (('d',change0,1.),('s.',change1,-1.)):
    if u>.999:continue
    part=ink.select(word);l,t,r,b=part.ink
    with d.cut((l-6.,t-1.,r+6.,b+2.)):
     with d.pose(0.,sign*53.*u):d.text(part,co,1.-u)
 if f>=445.:
  d.text(LABEL,UI_DUST)
 else:
  med=ROOT2_IN_LABEL.anchor()
  position=ink.select('uplicate').anchor()
  ox=dx+position[0]-med[0];oy=dy+position[1]-med[1]
  with d.pose(ox,oy):
   for word,born,sign in [('D',436.,-1.),('of',435.,1.)]:
    show=out(f,born,444.,2.8)
    if show<.002:continue
    part=LABEL.select(word);l,t,r,b=part.ink
    with d.cut((l-6.,t-1.,r+6.,b+2.)):
     with d.pose(0.,sign*39.*(1.-show)):d.text(part,UI_DUST,show)

def line_pose(f,i):
 before=ease(f,345.+i*5.,368.+i*6.)
 depart=ease(f,419.,444.)
 native=1.-before if i==0 else depart
 base=PARALLEL[i]
 if i==0:
  rise=ease(f,420.,442.)
  sweep=ease(f,432.,445.)
  s=before*(1.-depart)
  x=mix(PRIMARY.ink[0],base.ink[0],before*(1.-sweep))
  y=mix(PRIMARY.baseline,base.baseline,ease(f,345.,358.)*(1.-rise))
  size=mix(76.,104.,s)
  return aligned(DUP_TITLES[0],size,x,y,align=0.,base=True,weight=round(mix(530.,460.,s)),op=round(mix(27.,32.,s)))
 else:
  dest=DEST.select(SUBJECT)
  x=mix(base.ink[0],dest.ink[0],native)+111.*(1.-before)
  y=mix(base.baseline,dest.baseline,native)+31.*(1.-before)
  size=mix(104.,45.,depart)
  return font_between(SUBJECT,size,x,y,native=depart)
def mark_pose(f,i):
 ink=PARALLEL[i]
 base=ink.baseline
 start=360.+i*2.
 arrive=out(f,start,start+16.)
 release=ease(f,418.,443.)
 x=ink.ink[0]-295.
 y=base-12.
 if i==0:
  q=ease(f,418.,428.)
  x=min(x,line_pose(f,0).ink[0]-287.)-37.*q
  scale=54.-11.*q
  opacity=arrive*(1.-q)
 else:
  target=DEST.select(MASTER)
  x=mix(x,target.ink[0],release)
  y=mix(y,target.baseline,release)
  scale=mix(54.,45.,release)
  opacity=arrive
 return x-26.*(1.-arrive),y,scale,color(HUES[i],UI_PRIMARY,release),opacity
def join_score(f,phase):
 a=375.+phase*3.6
 b=403.+phase*2.7
 return smooth(f,a,a+13.2)*(1.-smooth(f,b,b+12.9))
def ending(d,f,i,c=WHITE):
 # Both lines advance in exactly the same glyph space. Each letter meets its counterpart
 # along the moving seam once. There is only one imprint at the meeting place.
 suffix=ENDING[i]
 l,_,r,_=suffix.ink
 union=between(f,375.,392.,403.,419.)
 size=mix(1.,1.285,union)
 sign=2*i-1.
 for part in PARALLEL[i].clusters:
  if part.text.isspace() or part.ink[0]<l-.05:continue
  home=part.anchor()[0]
  phase=(home-l)/(r-l)
  p=join_score(f,phase)
  x=l+(home-l)*size
  y0=part.anchor()[1]
  middle=766.+(y0-part.baseline)*size
  amount=1.-smooth(f,401.,418.)
  hue=color(c,HUES[i],amount*.83)
  # Tip the two glyph faces towards their common position until they become edge-on.
  # At the join there is just one contour, reopening from the same tiny line.
  fold=norm(p,0.,.49)
  if fold<1.:
   height=cos(fold*pi*.5)
   y=mix(middle,y0,height)
   sy=height*size
   with d.pose(x-home*size,y-y0*sy,size,sy):
    d.text(part,color(hue,WHITE,sin(fold*pi)*.18),1.-.4*fold)
  if i==0 and p>.47:
   height=sin(norm(p,.47,1.)*pi*.5)
   sy=size*height
   a=color(color(c,HUES[0],.83),WHITE,.29)
   b=color(color(c,HUES[1],.83),WHITE,.29)
   chord=grad((home+14.,y0-28.),(home-14.,y0+28.),(0.,a),(.493,a),(.507,b),(1.,b))
   with d.pose(x-home*size,middle-y0*sy,size,sy):d.text(part,chord)

def report(d,f,i):
 appear=1. if i==0 else out(f,353.,368.,2.9)
 if appear<.001:return
 ink=line_pose(f,i)
 start=352.+i*7.
 intro=smooth(f,start,start+14.)
 outro=smooth(f,408.,429.)
 col=color(UI_PRIMARY,0xFFC9CBD4,intro*(1.-outro))
 first=ink.select(('PDF pages','Exported PDFs')[i])
 last=ink.select(REF)
 if 374.<=f<419.:
  d.text(first,col)
  ending(d,f,i,col)
 else:
  u=smooth(f,350.+i*6.,368.+i*6.)*(1.-smooth(f,401.,418.))
  with d.cut((ink.ink[0]-6.,ink.ink[1]-8.,mix(ink.ink[0]-10.,ink.ink[2]+10.,appear),ink.ink[3]+7.)):
   d.text(first,col,appear)
   d.text(last,color(col,HUES[i],u*.83),appear)
 x,y,s,hue,alpha0=mark_pose(f,i)
 if alpha0>.002:
  key=aligned(TAGS[i],s,x,y,align=0.,base=True,weight=455,op=14.,track=-.011)
  d.text(key,hue,alpha0)

def native(d,f):
 # The label and linked title are editorial until they move to the genuine native positions.
 # No new control is inserted. The original interface takes over before the hover card opens.
 appear=ease(f,433.,444.)
 body=ease(f,435.,444.)
 if appear>.002:
  t.compact_header(d,210.,318.,KEYS[1],appear)
 if body>.002:
  with d.cut((0.,479.,W,720.)):
   drawer(d,210.,517.,1500.,328.,17.,UI_BLOCK,UI_EDGE,0.,body)
   with d.cut((0.,522.,W,613.)):
    t.suggested(d,f,0,517.,ease(f,437.,443.))
   with d.cut((0.,613.,W,720.)):
    t.suggested(d,f,0,517.,ease(f,440.,444.))
  with d.cut((0.,720.,W,896.)):
   drawer(d,210.,517.,1500.,328.,17.,UI_BLOCK,UI_EDGE,0.,body)
   q=smooth(f,429.,443.)
   d.box(557.,731.,866.,84.,0xFF2F343F,14.,body*q)
   status(d,605.,773.,53.,'backlog',ease(f,439.,444.),phase=.05)
   d.ui('Apply',46.,1524.,773.,UI_PRIMARY,body*q,align=.5,weight=480)
   dots(d,1657.,773.,50.,UI_META,body*q)

def controls(d,f):
 if f>=445.:
  t.report_detail(d,f);return
 native(d,f)
 for j in (0,1):report(d,f,j)
 if f<363.:
  with d.cut((0.,t.TRI.ink[3]-32.*ease(f,346.,366.)+7.,W,line_pose(f,0).ink[1]-21.)):
   word_in(d,f)
 elif f<417.:word_in(d,f)
 else:word_out(d,f)

def scene(d,f):
 if f<=START or f>=END:
  t.scene(d,f);return
 if f<=346.:
  if f<345.:t.invite(d,f)
  else:
   d.field(UI_BG);d.text(PRIMARY,UI_PRIMARY)
   if f<346.:d.text(t.TRI,UI_PRIMARY)
  t.workclaim(d,f);return
 d.field(UI_BG)
 heading(d,f)
 controls(d,f)
 if f>=444.:
  from choice import make_choice
  make_choice(d,f,likely_pose(f))
if __name__=='__main__':
 guard.budget(EX,10)
 for f in (346.,374.,413.,421.,425.,428.,430.,432.,433.,435.,438.,440.,444.):
  dx,dy,ink,_=root_geometry(f);l,t0,r,b=ink.ink
  print(f,'duplicate',tuple(round(v) for v in (l+dx,t0+dy,r+dx,b+dy)),
        'first',tuple(round(v) for v in line_pose(f,0).ink),'key',tuple(round(v,2) for v in mark_pose(f,0)[:3]))
 print('landing',DEST.ink,DEST.select(SUBJECT).ink,line_pose(444.,1).ink)
 f=int(sys.argv[1]) if len(sys.argv)>1 else 390
 d=Desk(1152);scene(d,f);d.save(EX/'single.png')

