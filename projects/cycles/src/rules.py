"""Two registered copy changes share Lin, m and the. The selected rule is a team preference."""
from product import *
import link
SET=title('Set Linear to',159.,X,241.,base=True)
MARK=title('mark the issue done',125.,X,392.,base=True)
WHEN=title('when you',159.,X,241.,base=True)
CODE=title('merge the code.',128.,X,392.,base=True)
STEM0=link.SMALL_HEAD.select('Lin')
STEM1=SET.select('Lin')
SET0=SET.select('Set')
EAR=SET.select('ear')
TO=SET.select('to')
MATERIAL=tuple(MARK.select(w) for w in ('mark','the','issue','done'))
THE0=MATERIAL[1]
THE1=CODE.select('the')
M0=MARK.select('m')
M1=CODE.select('m')
TRIGGER=CODE.select('merge')
CODE_END=CODE.select('code.')
CINERARIA=0xFFB9BDFF
MIXED=0xFFCFB6FE
LAMP=0xFFDAE0FF

def admit(d,p,c,f,start,stop,forward=True,height=116.,alpha=1.):
 m=out(f,start,stop,2.77)
 if m<.002:return
 if m>.999:d.text(p,c,alpha);return
 l,t,r,b=p.ink
 with d.cut((l-6.,t-3.,r+6.,b+2.)):
  delta=height*(1.-m)*(1. if forward else -1.)
  with d.pose(0.,delta):d.text(p,c,alpha*smooth(m,.03,.87))
def release(d,p,c,f,start,stop,down=False,height=143.,alpha=1.):
 m=smooth(f,start,stop)
 if m>.999:return
 if m<.001:d.text(p,c,alpha);return
 l,t,r,b=p.ink
 with d.cut((l-6.,t-3.,r+6.,b+2.)):
  with d.pose(0.,height*m*(1. if down else -1.)):d.text(p,c,alpha*(1.-m*.68))

def set_line(d,f):
 p=ease(f,1462.,1486.)
 dx=(STEM1.ink[0]-STEM0.ink[0])*p
 edge=STEM0.ink[0]+dx-35.
 if f<1486.:
  with d.pose(dx,0.):d.text(STEM0,IRIS)
  release(d,link.SMALL_HEAD.select('k'),IRIS,f,1458.,1472.)
  release(d,link.SMALL_HEAD.select('your'),WHITE,f,1461.,1476.,True)
 else:d.text(STEM1,IRIS)
 q=out(f,1465.,1488.,2.11)
 if q>.001:
  with d.cut((451.,106.,edge,262.)):
   with d.pose(202.*(1.-q),0.):d.text(SET0,WHITE,q)
 # The l, i and n are continuous through the full transition.
 u=out(f,1471.,1488.)
 if u>.001:
  l0=STEM0.ink[2]+dx+7.
  with d.cut((l0,105.,1240.,257.)):
   with d.pose(-247.*(1.-u),0.):d.text(EAR,IRIS,u)
 admit(d,TO,WHITE,f,1481.,1497.,False,123.)
def mark_line(d,f):
 release(d,link.SMALL_TAIL,WHITE,f,1460.,1478.,False,161.)
 for i,p in enumerate(MATERIAL):
  t=1478.+i*6.6
  c=IRIS if i==3 else WHITE
  if i==3:
   # The final word takes the completed color exactly when the check seats below.
   c=color(IRIS,WHITE,.7*crest(f,1549.,1564.,1588.))
  admit(d,p,c,f,t,t+16.,True,133.)
def rule_sentence(d,f):
 if f<1601.:
  set_line(d,f);mark_line(d,f);return
 # Space for the next pair of words is pre-opened. The small m and the entire 'the' survive.
 release(d,SET.select('Set'),WHITE,f,1602.,1616.,False)
 release(d,SET.select('Linear'),IRIS,f,1604.,1619.,False)
 release(d,TO,WHITE,f,1606.,1620.,False)
 admit(d,WHEN.select('when'),WHITE,f,1614.,1631.,True,137.)
 admit(d,WHEN.select('you'),WHITE,f,1620.,1636.,True,148.)
 p=ease(f,1613.,1635.)
 q=ease(f,1609.,1630.)
 if f<1645.:
  for a,b,u,tint in ((THE0,THE1,q,WHITE),(M0,M1,p,color(WHITE,MIXED,p))):
   x,y=lerps(a.anchor(),b.anchor(),u)
   liftword(d,a,x,y,mix(1.,128./125.,u),tint,1.)
  # The old tail leaves below the baseline while the wider word opens above.
  release(d,MARK.select('ark'),WHITE,f,1610.,1619.,True,121.)
  release(d,MARK.select('issue'),WHITE,f,1606.,1615.,True,121.)
  release(d,MARK.select('done'),IRIS,f,1608.,1617.,True,121.)
  edge=THE0.ink[0]+(THE1.ink[0]-THE0.ink[0])*q-15.
  left=M0.ink[2]+(M1.ink[2]-M0.ink[2])*p+7.
  part=CODE.select('erge')
  with d.cut((left,297.,edge,429.)):
   u=out(f,1617.,1633.,2.55)
   shift=M0.ink[2]+(M1.ink[2]-M0.ink[2])*p-M1.ink[2]
   with d.pose(shift,0.):
    with d.cut((part.ink[0]-5.,282.,part.ink[0]+u*302.,430.)):
     d.text(part,MIXED,u**.25)
 else:
  d.text(TRIGGER,MIXED)
  d.text(THE1,WHITE)
 admit(d,CODE_END,WHITE,f,1621.,1638.,False,134.)

SECTION='Pull request and commit automations'
RULE_A='On PR ready for merge, move to…'
RULE_B='On PR or commit merge, move to…'
BOX_X=1165.
BOX_W=451.
BOX_HEIGHT=98.
TOP_ROW=713.
BELOW_ROW=881.
DROPDOWN=0xFF26282E
PREF=0xFF191A1D
RULE_TEXT=0xFFEEEDF0
def selector(d,f,y,a=1.,active=False):
 if a<.002:return
 hot=between(f,1513.,1533.,1565.,1591.) if active else 0.
 press=crest(f,1538.,1547.,1553.) if active else 0.
 commit=smooth(f,1547.,1561.) if active else 0.
 settled=out(f,1554.,1568.,2.75) if active else 0.
 x=BOX_X
 with d.pose(s=1.-.016*press,pivot=(x+.5*BOX_W,y)):
  rect0=pathrect(x,y-BOX_HEIGHT*.5,BOX_W,BOX_HEIGHT,16.)
  d.path(rect0,color(color(DROPDOWN,0xFF343744,hot),0xFF4B5064,press),a)
  d.path(rect0,color(UI_EDGE,0xFF747DA8,hot*.7),a,w=1.85)
  chevron(d,x+397.,y,51.,UI_DUST,a,angle=180.*crest(f,1539.,1548.,1566.) if active else 0.)
  with d.cut((x+10.,y-36.,x+354.,y+36.)):
   if commit<.999:d.ui('No action',43.,x+33.,y-77.*commit,UI_DUST,a*(1.-commit),weight=442)
   if commit>.001:
    z=y+77.-77.*commit
    status(d,x+56.,z,52.,'done',a*commit,DROPDOWN,completion=settled)
    d.ui('Done',43.,x+96.,z,UI_PRIMARY,a*commit,weight=442)
def settings(d,f,a=1.):
 if f<1481. or a<.001:return
 begin=out(f,1481.,1505.,2.83)
 shell=ease(f,1482.,1510.)
 top=a*begin
 with d.pose(0.,(1.-begin)*28.):
  d.ui(SECTION,54.,247.,538.,UI_PRIMARY,top,weight=509)
 if shell<.002:return
 left=234.;w=1452.
 anchor=881.-.5*BOX_HEIGHT
 # An aperture replaces the link row in place, keeping the right-hand control on the same axis.
 t=619.
 with d.cut((left-2.,mix(800.,t-4.,shell),left+w+3.,978.)):
  d.box(left,t,w,349.,PREF,24.,top)
  d.box(left,t,w,349.,0xFF323439,24.,top,w=1.8)
  shadowrule(d,795.,281.,1357.,top)
  for i,(y,labelname) in enumerate(((TOP_ROW,RULE_A),(BELOW_ROW,RULE_B))):
   show=out(f,1487.+(1-i)*8.,1509.+(1-i)*8.)
   u=show*a
   if u<.001:continue
   with d.pose((1.-show)*-31.,0.):
    d.ui(labelname,43.5,284.,y,RULE_TEXT,u,weight=438)
   selector(d,f,y,u,i==1)
def lower(d,f):
 if f<1490.:
  u=ease(f,1461.,1483.)
  v=smooth(f,1466.,1487.)
  with d.pose(0.,-23.*u):
   link.status_issue(d,f,1.-u)
   link.link_label(d,a=1.-u)
  link.link_bed(d,a=1.-v)
  link.link_description(d,a=1.-v)
  link.tools(d,a=1.-v)
  link.open_label(d,a=1.-v)
 settings(d,f)
def scene(d,f):
 if f<1458.:link.scene(d,f);return
 d.field(UI_BG)
 rule_sentence(d,f)
 lower(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 for name in (RULE_A,RULE_B):print(name.encode('ascii','replace'),label(name,43.5,284.,713.,weight=438).ink)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 1565.)
 d.save('rule.png')
