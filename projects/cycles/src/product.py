"""Measured editorial crops of a fictive workspace. All labels, variation and states are drawable."""
from plates import *
from opening import CLIENTS,MASTER,KEYS,SUBJECT,REPORTS

UI_BG=0xFF101012
UI_DRAWER=0xFF1E1F22
UI_BLOCK=0xFF19191B
UI_BAR=0xFF202124
UI_HOVER=0xFF2A2D35
UI_HOT=0xFF373B46
UI_EDGE=0xFF313338
UI_RULE=0xFF292A2E
UI_PRIMARY=0xFFF0F1F4
UI_DUST=0xFFB2B4BE
UI_SECOND=0xFFA0A3AE
UI_META=0xFF878B96
UI_DISABLED=0xFF727582
UI_TINT=0xFFD4D7F2
UI_LINK=0xFF8490F4
UI_BLUE=0xFF6875DB
UI_YELLOW=0xFFF2C94C
UI_REVIEW=0xFFD59039
UI_MERGE=0xFF9A7CEB
UI_GREEN=0xFF66BC8D
UI_BUG=0xFFD4747A
UI_ACTIVE=0xFF5660C4
UI_ACTIVE_HOVER=0xFF616CD1
DUP_TITLES=('PDF pages are blank','PDF export is empty')
PR_TITLE='Render text in exported PDFs'
PR_ID='#682'

def dots(d,x,y,size,c=UI_META,a=1.):
 for j in range(3):d.circle(x+(j-1)*size*.304,y,size*.082,c,a)
def plus(d,x,y,size,c=UI_META,a=1.):
 r=.36*size
 d.line(x-r,y,x+r,y,c,.092*size,a)
 d.line(x,y-r,x,y+r,c,.092*size,a)
def chevron(d,x,y,size,c=UI_DUST,a=1.,angle=0.):
 with d.pose(x,y,size,angle=angle):
  d.path(linepath((-.24,-.114),(0.,.126),(.24,-.114)),c,a,w=.097)
def check(d,x,y,size,c=UI_PRIMARY,a=1.,u=1.):
 if u<.01:return
 with d.pose(x,y,size):
  p=sk.Path();p.moveTo(-.30,-.01)
  if u<.365:
   p.lineTo(*lerps((-.30,-.01),(-.097,.193),u/.365))
  else:
   p.lineTo(-.097,.193);p.lineTo(*lerps((-.097,.193),(.3,-.24),(u-.365)/.635))
  d.path(p,c,a,w=.108)
def star(d,x,y,size,c=UI_META,a=1.):
 pts=[]
 for j in range(10):
  r=(.397 if j%2==0 else .208)*size
  pts.append((x+r*sin(pi*j/5.),y-r*cos(pi*j/5.)))
 d.path(poly(pts),c,a,w=.079*size)
def filter_icon(d,x,y,size,c=UI_META,a=1.):
 for i in range(3):
  r=size*(.35-.108*i)
  d.line(x-r,y+(i-1)*.201*size,x+r,y+(i-1)*.201*size,c,size*.087,a)
def adjust(d,x,y,size,c=UI_META,a=1.):
 for i,k in enumerate([-.15,.19,-.08]):
  z=y+(i-1)*.234*size
  d.line(x-.36*size,z,x+.36*size,z,c,.069*size,a)
  d.line(x+k*size,z-size*.075,x+k*size,z+size*.075,c,.092*size,a)
def triage_icon(d,x,y,s,c=UI_BLUE,a=1.):
 with d.pose(x,y,s/16.):
  d.circle(0,0,6.25,c,a,w=1.5)
  d.box(-2.,-.625,4.,1.25,c,.2,a)
  for angle in [0.,180.]:
   with d.pose(angle=angle):
    p=sk.Path();p.moveTo(-1.14,-1.97);p.cubicTo(-1.14,-2.46,-1.72,-2.67,-2.03,-2.32)
    p.lineTo(-3.87,-.41);p.cubicTo(-4.05,-.21,-4.05,.11,-3.84,.32)
    p.lineTo(-1.86,2.38);p.cubicTo(-1.56,2.68,-1.14,2.43,-1.14,2.06);p.close()
    d.path(p,c,a)
def intelligence(d,x,y,s,c=UI_DUST,a=1.,power=0.):
 with d.pose(x,y,s/16.):
  # Eight unequal spokes, the two long diagonals meet at the center.
  for j in range(8):
   angle=pi*j/4.
   r=0. if j in [3,5] else (3.4 if j in [1,7] else 3.75)
   R=(7.48 if j%2 else 6.25)
   k=power*min(1.,.51+.50*cos(5.1*power-angle))
   col=color(c,IRIS,k)
   d.line(r*cos(angle),r*sin(angle),R*cos(angle),R*sin(angle),col,1.5,a)
def status(d,x,y,s,state='backlog',a=1.,disk=UI_BLOCK,tone=None,completion=1.,phase=0.):
 if state=='triage':
  triage_icon(d,x,y,s,tone or UI_BLUE,a);return
 if s<.1 or a<.002:return
 c=tone or {'backlog':0xFF54A3C9,'todo':0xFFB6BAC5,'started':UI_YELLOW,'review':UI_REVIEW,
           'done':UI_BLUE,'duplicate':UI_META,'canceled':UI_META}.get(state,UI_DUST)
 if state=='backlog':
  for j in range(11):
   q=2*pi*j/11.+phase
   d.circle(x+.392*s*cos(q),y+.392*s*sin(q),.046*s,c,a)
 elif state=='done':
  d.circle(x,y,.435*s,c,a)
  check(d,x,y+.015*s,s*.89,disk,a,completion)
 elif state in ('duplicate','canceled'):
  d.circle(x,y,.427*s,c,a)
  r=s*.163
  d.line(x-r,y-r,x+r,y+r,disk,s*.086,a)
  d.line(x+r,y-r,x-r,y+r,disk,s*.086,a)
 else:
  d.circle(x,y,.39*s,c,a,w=.091*s)
  if state in ['started','review']:
   r=s*.265
   d.cv.drawArc(rect(x-r,y-r,2*r,2*r),-90,180 if state=='review' else 90,True,paint(c,a))
def duplicate(d,x,y,s,c=UI_DUST,a=1.,p=1.):
 # Two offset rounded rectangles share a color. Strokes terminate behind the near one.
 m=s/16.
 with d.pose(x,y,m):
  dx,dy=2*p,-2*p
  with d.cut(pathrect(-5-dx,-5-dy,10.,10.,2.),outside=True):
   d.box(-5.+dx,-5.+dy,10.,10.,c,2.,a,w=1.5)
  d.box(-5.-dx,-5.-dy,10.,10.,c,2.,a,w=1.5)
def priority(d,x,y,s,level=0,c=UI_META,a=1.):
 if level:
  for i in range(3):
   h=s*(.25+.185*i)
   d.box(x+(i-1)*s*.23-s*.073,y+.312*s-h,s*.146,h,c,s*.037,a if i<level else a*.4)
 else:
  for i in range(3):d.box(x+(i-1)*s*.282-s*.091,y-s*.05,s*.182,s*.1,c,s*.04,a)
def cycle_icon(d,x,y,s,c=UI_DUST,a=1.):
 d.circle(x,y,.391*s,c,a,w=.093*s)
 d.path(poly([(x-.11*s,y-.19*s),(x+.19*s,y),(x-.11*s,y+.19*s)]),c,a)
def person(d,x,y,s,initials='ML',a=1.):
 d.circle(x,y,s*.49,0xFF3B4269,a)
 d.circle(x,y,s*.461,0xFF6570A8,a,w=.032*s)
 d.ui(initials,s*.411,x,y,0xFFE4E9FD,a,align=.5,weight=525,track=-.02)
def code_icon(d,x,y,s,c=UI_META,a=1.):
 with d.pose(x,y,s):
  for sign in (-1.,1.):
   d.path(linepath((sign*.21,-.199),(sign*.433,0.),(sign*.21,.199)),c,a,w=.083)
  d.line(.061,-.297,-.072,.297,c,.082,a)
def pull(d,x,y,s,merged=False,c=None,a=1.,phase=1.):
 c=c or (UI_MERGE if merged else UI_GREEN)
 with d.pose(x,y,s):
  for xx,yy in ((-.255,-.264),(-.255,.264),(.255,.264)):
   d.circle(xx,yy,.099,c,a,w=.08)
  d.line(-.255,-.16,-.255,.157,c,.089,a)
  if merged:
   p=sk.Path();p.moveTo(-.25,-.16);p.cubicTo(-.21,.124,.197,-.18,.255,.16)
   d.path(p,c,a,w=.087)
  else:
   p=sk.Path();p.moveTo(.255,.165);p.lineTo(.255,-.11);p.quadTo(.255,-.264,.104,-.264);p.lineTo(.003,-.264)
   d.path(p,c,a,w=.087)
   d.path(linepath((.118,-.383),(-.007,-.264),(.118,-.145)),c,a,w=.087)
def raised(d,w,h,r,bg,edge,elevation):
 drawer(d,109.,115.,w,h,r,bg,edge,elevation,1.,False)
def drawer(d,x,y,w,h,r=28.,bg=UI_BG,edge=UI_EDGE,elevation=0.,a=1.,cache=True):
 if a<.002:return
 if cache and d.scale>=.355 and elevation==.74 and w==998. and h==532. and a>.999:
  layer=native_plate(raised,(w,h,r,bg,edge,elevation),1216,786,0)
  d.bitmap(layer,x-109.,y-115.,1216.,786.)
  return
 if elevation>.001:
  d.box(x,y+21*elevation,w,h,BLACK,r,a*.40,blur=29*elevation)
  d.box(x,y+4*elevation,w,h,BLACK,r,a*.37,blur=8*elevation)
 d.box(x,y,w,h,bg,r,a)
 if edge:d.box(x,y,w,h,edge,r,a,w=1.8)
def choice(d,x,y,w,h,text,a=1.,hover=0.,pressed=0.,ic=None,offset=0.,size=42.):
 cx=x+.5*w
 with d.pose(s=1.-.017*pressed,pivot=(cx,y)):
  bg=color(color(UI_HOVER,UI_HOT,hover),0xFF4F566F,pressed)
  d.box(x,y-h*.5,w,h,bg,15.,a)
  d.box(x,y-h*.5,w,h,color(0xFF3A3D45,0xFF727991,hover*.64),15.,a,w=1.85)
  ink=label(text,size,cx+(size*.79 if ic else 0.),y+offset,align=.5,weight=470)
  d.text(ink,UI_PRIMARY,a)
  if ic:ic(d,ink.ink[0]-size*.98,y,size*1.03,UI_DUST,a)
def thumb(d,x,y,size,c=UI_META,a=1.):
 with d.pose(x,y,size):
  p=sk.Path();p.moveTo(-.155,.054);p.lineTo(-.262,.055)
  p.quadTo(-.372,.055,-.364,-.053);p.lineTo(-.313,-.287);p.quadTo(-.29,-.36,-.209,-.36)
  p.lineTo(.251,-.36);p.quadTo(.355,-.36,.355,-.25);p.lineTo(.355,-.042)
  p.quadTo(.353,.024,.285,.062);p.lineTo(.143,.126);p.lineTo(.019,.348)
  p.cubicTo(-.021,.404,-.147,.389,-.13,.263);p.lineTo(-.101,.106);p.quadTo(-.09,.054,-.155,.054);p.close()
  d.path(p,c,a,w=.084)
def dash_chip(d,x,y,w,h,a=1.,hot=0.):
 d.box(x,y-h*.5,w,h,color(UI_BLOCK,UI_HOVER,hot),h*.26,a)
 d.box(x,y-h*.5,w,h,color(0xFF4D525E,0xFF7F8399,hot),h*.26,a,w=2.2,dash=([7.,7.],0.))
def canon(d,y,x=565.,s=45.,a=1.,col=UI_PRIMARY,hover=0.,ring=True):
 if ring:status(d,x+24.,y,53.,'backlog',a,phase=.05)
 d.ui(MASTER+'  '+SUBJECT,s,x+68.,y,col,a,weight=455)
def tag(d,txt,x,y,tint,c=UI_PRIMARY,a=1.):
 d.circle(x,y,15.5,tint,a)
 d.ui(txt,42.,x+32.,y,c,a,weight=440)
def issueid(d,x,y,key=MASTER,state='backlog',s=39.,a=1.,col=UI_DUST,team=True):
 p=label(key,s,x+(s*1.55 if team else 0.),y,weight=455)
 if team:code_icon(d,x+s*.54,y,s*1.22,col,a)
 d.text(p,col,a)
 if state:
  names={'backlog':'Backlog','started':'In Progress','todo':'Todo','done':'Done','triage':'Triage','review':'In Review'}
  xx=p.ink[2]+s*1.9
  status(d,xx,y,s*1.16,state,a,disk=UI_BG)
  tag0=d.ui(names[state],s,xx+s*.91,y,col,a,weight=455)
  return tag0.ink[2]
 return p.ink[2]
def shadowrule(d,y,x=0.,w=W,a=1.):
 d.box(x,y,w,1.55,0xFF303135,a=a)
def twirl(d,x,y,size):
 for name in ['backlog','todo','started','review','done','triage','duplicate']:
  status(d,x,y,size,name);x+=size*1.48
if __name__=='__main__':
 d=Desk(960,bg=UI_BLOCK)
 twirl(d,340.,350.,106.)
 intelligence(d,340.,520.,84.,UI_DUST)
 duplicate(d,506.,520.,70.)
 thumb(d,680.,520.,76.,UI_DUST)
 pull(d,840.,520.,65.)
 pull(d,1000.,520.,65.,True)
 priority(d,1160.,520.,65.,3)
 cycle_icon(d,1350.,520.,65.)
 d.save('icons.png')
