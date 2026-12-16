"""The measured ledges of the cycle graph do real work. They turn and lift the next sentence."""
from chart import *
import merge
HEAD=title('Plan the fix',196.,X,432.,base=True)
TAIL=title('for this cycle.',168.,X,708.,base=True)
THEME=tuple([HEAD.select(w) for w in ('Plan','the','fix')]+[TAIL.select(w) for w in ('for','this','cycle.')])
HIGHLIGHT=(WHITE,WHITE,0xFFF9E395,WHITE,WHITE,IRIS)
LEDS=(472.,766.)
LEAD_IN=(966.,976.,985.,996.,1003.,1010.)
FAR_CAP=(509.,302.,.782)
MESSAGE_COL=0xFFFAFAFF

def issue_turn(d,f):
 p=smooth(f,945.,959.)
 if p<.999:
  safe=478.-471.*ease(f,949.,972.)
  with d.cut((0.,0.,W,safe)):
   with d.pose(0.,-76.*p):
    merge.request_header(d,f,125.,1.-p)
    d.ui('Customer requests',48.,248.,432.,UI_DUST,1.-p,weight=435)
 # The three customer rows shed their titles, then settle arbitrarily close to chart ink.
 for i in range(3):
  st=949.+i*3.2;p=ease(f,st,st+23.)
  if p>=.9999:continue
  start=551.+150.*i;goal=(80.,472.,766.)[i]
  y=mix(start,goal,p)
  active=1.-smooth(f,st,st+11.)
  if active:
   warm=crest(f,919.+i*6.,935.+i*5.,965.+i*5.)
   with d.pose(0.,y-start,1.,1.-p,pivot=(X,start)):
    merge.company(d,i,start,f,True,active,warm)
  x=mix(218.,-27.,p)
  height=mix(119.,9.,p)
  tint=color(0xFF222630,RATES[i],smooth(p,.27,.91))
  d.box(x,y-.5*height,W-2*x,height,tint,min(23.,height*.5),1.-active)

def lines(d,f):
 # In the stage-sized crop, the two edges are precisely y=472 and y=766.
 view=Plot(0.)
 faint=smooth(f,977.,1011.)
 view.bands(d,.21*faint)
 view.ideal(d,.24*faint)
 for i in range(3):
  st=949.+i*3.2
  if ease(f,st,st+23.)>=.9999:
   bend=ease(f,st+23.,st+61.)
   view.draw_line(d,i,bend,1.,bend,0.)

def footlight(d,f):
 # A narrow gold or blue reflection runs on each ledge as its words are lifted on their stems.
 # Project only a short section of the letter bases. There is no second legible copy.
 for i,p in enumerate(THEME):
  t=LEAD_IN[i]
  amt=between(f,t+1.,t+11.,t+23.,t+46.)*(1.-smooth(f,1047.,1060.))
  if amt<.001:continue
  u=out(f,t,t+20.,2.74)
  y=LEDS[i//3]
  l,top,r,b=p.ink
  shade=(0xFFFFDEA0,0xFF889DFF)[i//3]
  with d.cut((l-6.,y+5.,r+6.,y+23.)):
   with d.pose(s=1.,sy=-.16*u,pivot=(X,y)):
    d.text(p,shade,.13*amt)
  x=mix(l-66.,r+66.,norm(f,t,t+26.))
  field=grad((x-164.,y),(x+164.,y),(0.,alpha(shade,0.)),(.46,alpha(WHITE,.09)),(.51,alpha(WHITE,.74)),(.61,alpha(WHITE,.41)),(1.,alpha(shade,0.)))
  with d.cut((424.,y-6.,1411.,y+25.)):
   d.box(x-164.,y-4.3,328.,4.1,field,a=.94*amt)
   d.box(x-150.,y+5.,300.,18.,grad((x,y+5.),(x,y+23.),alpha(shade,.13),alpha(shade,0.)),a=amt*.81)
def hinged_word(d,f,index):
 p=THEME[index]
 start=LEAD_IN[index]
 u=out(f,start,start+20.,2.74)
 if u<.001:return
 # The actual graph line is the axis. Increasing depth hides the back of the type below the ledge.
 angle=.5*pi*(1.-u)
 z=sin(angle);front=cos(angle)
 x=p.anchor()[0]
 y=LEDS[index//3]
 shade=HIGHLIGHT[index]
 if f<1038. and index<3:
  shade=color(shade,0xFFF3E7B8,.53*crest(f,start+3.,start+15.,start+35.))
 if f<1056. and index>2:
  shade=color(shade,0xFFBDC5FF,.64*crest(f,start+3.,start+16.,start+36.))
 with d.pose(x,y):
  d.cv.concat(sk.Matrix.MakeAll(1.,.026*z,0,0.,front,0.,0.,-.0012*z,1.))
  with d.pose(-x,-y):
   d.text(p,color(shade,0xFF1F2348,.67*z*z),u**.42)
   # A single broad reflection crosses the foot and exits through the top while the word turns.
   if z>.01:
    n=y-265.*u
    d.text(p,grad((x,n-115.),(x,n+115.),(0.,alpha(WHITE,0.)),(.65,alpha(WHITE,.55)),(1.,alpha(WHITE,0.))),z)
def title_pose(f):
 slide=ease(f,1062.,1107.)
 return (mix(X,FAR_CAP[0],slide),mix(Y,FAR_CAP[1],slide),mix(1.,FAR_CAP[2],slide))
def headline(d,f,vis=1.,keep=''):
 if vis<.001 and not keep:return
 x,y,s=title_pose(f)
 with d.pose(x-X,y-Y,s,pivot=(X,Y)):
  for i,p in enumerate(THEME):
   if i==2 and keep=='skip':continue
   if f<1040.:hinged_word(d,f,i)
   else:
    tighten=(1. if i<3 else -1.)*39.*ease(f,1062.,1107.)
    with d.pose(0.,tighten):d.text(p,HIGHLIGHT[i],vis)
def small_setting(d,f,a,admit):
 # In the matching native view, the user starts ENG-421. An enabled cycle preference adds it.
 if a<.002:return
 begin=crest(f,1103.,1123.,1140.)
 click=crest(f,1120.,1128.,1136.)
 state=smooth(f,1127.,1143.)
 add=smooth(f,1142.,1163.)
 edge=mix(132.,124.,admit)
 y=620.+mix(54.,0.,admit)
 with d.pose(edge-124.,y-620.):
  d.box(112.,487.,795.,1.7,UI_RULE,a=.89*a)
  issueid(d,137.,551.,MASTER,None,45.,a)
  dots(d,873.,551.,45.,UI_META,a)
  d.text(title(SUBJECT,66.,136.,654.,align=0.,weight=515,track=-.018,op=27.),UI_PRIMARY,a)
  # A measured 42px label beside the native status glyph.
  with d.pose(s=1.-.028*click,pivot=(270.,789.)):
   span=mix(274.,350.,state)
   bg=color(UI_BLOCK,UI_HOT,begin)
   d.box(128.,748.,span,82.,bg,18.,a)
   d.box(128.,748.,span,82.,color(UI_EDGE,UI_TINT,.42*begin),18.,a,w=1.6)
   with d.cut((137.,756.,488.,822.)):
    for i,phase in enumerate(('backlog','started')):
     t=a*(state if i else 1.-state)
     if t<.002:continue
     yy=789.+(i-state)*73.
     status(d,173.,yy,48.,phase,t,UI_BLOCK,phase=click*.53)
     d.ui(('Backlog','In Progress')[i],42.,212.,yy,UI_PRIMARY,t,weight=454)
  if add>.001:
   x=506.+(1.-add)*64.
   d.box(x,748.,302.,82.,color(UI_BLOCK,0xFF2A304A,crest(f,1143.,1159.,1184.)),18.,a*add)
   d.box(x,748.,302.,82.,UI_EDGE,18.,a*add,w=1.6)
   cycle_icon(d,x+45.,789.,47.,UI_DUST,a*add)
   d.ui('Cycle 24',42.,x+88.,789.,UI_PRIMARY,a*add,weight=452)
def shade_separator(d,f):
 # Protect the new reading axis as the two spaces part. No plug is present after the lines clear.
 t=smooth(f,1062.,1100.)
 if t<.002 or t>.998:return
 x,y,s=title_pose(f)
 edge=x+475.*s+22.
 tail=126.-97.*t
 a=between(f,1061.,1070.,1095.,1101.)
 d.box(0.,0.,edge+tail,H,grad((edge,0.),(edge+tail,0.),UI_BG,alpha(UI_BG,0.)),a=a)

def settled(d):
 d.field(UI_BG);lines(d,1032.)
def cycle_detail(d,f,alpha=1.,cover=1.,text=1.,dot=1.,skip='',muted=0.):
 # Optical separation is independent of the chart's physical zoom.
 pos=ease(f,1056.,1100.)
 if 1017.<=f<=1056.:lightplate(d,settled)
 elif f<1044.:lines(d,f)
 else:
  plot=Plot(pos,smooth(f,1147.,1168.))
  chart_field(d,f,plot,alpha,dot,cover,legend=out(f,1092.,1108.,2.5),muted=muted)
  shade_separator(d,f)
 if 964.<f<1061.:footlight(d,f)
 t=out(f,1090.,1112.,2.75)
 small_setting(d,f,t*alpha,t)
 headline(d,f,text,skip)
def scene(d,f):
 if f<947.:merge.scene(d,f);return
 d.field(UI_BG)
 if f<983.:issue_turn(d,f)
 cycle_detail(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 1188.)
 d.save('cycle.png')
