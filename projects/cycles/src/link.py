"""A closing keyword becomes a linked issue, with a matching PR title retained in both views."""
from branch import *
import branch
SMALL_HEAD=title('Link your',159.,X,241.,base=True)
SMALL_TAIL=title('GitHub pull request.',125.,X,392.,base=True)
MONO=assets/'PlexMono-Regular.ttf'
COMMAND=lt.shape(MONO,'Fixes ENG-421',tracking=-.027).place(105.,X,654.,align=.5,center_ink=True)
FIXES=COMMAND.select('Fixes')
TOKEN=COMMAND.select('ENG-421')
RUBRIC=label(PR_TITLE+'   '+PR_ID,49.,X-45.,820.,align=.5,weight=467)
SHORT=RUBRIC.select(PR_TITLE)
NUMBER=RUBRIC.select(PR_ID)
GRAPHITE=0xFF3B3D4B
TEAL=0xFF28845A
LAVENDER=0xFFDCE0FA
SLOTS=(1354.,1357.,1360.,1362.,1364.,1368.,1371.)
INDEX=label(MASTER,47.,314.,552.,weight=455)
RESULT=title(SUBJECT,71.,248.,654.,align=0.,weight=515,track=-.018,op=27.)
TARGET_LINK=label(PR_TITLE,48.,292.,881.,weight=463)
TARGET_NUMBER=label(PR_ID,43.,TARGET_LINK.ink[2]+39.,881.,weight=451)
PR_Y=881.
OPEN=0xFF65C28E
MERGED=0xFFAE8FEE

def background(d,f):
 # A direct inversion on the bar leaves every letter registered to its pre-cut location.
 d.field(SHEET if f<1419. else UI_BG)
def pitch(d,f):
 pal=PALE_LINK if f<1419. else DARK_LINK
 t=ease(f,1326.,1354.)
 if t<.99999:
  x1=mix(1.,159./232.,t)
  x2=mix(1.,125./152.,t)
  with d.pose(0.,-178.*t,x1,pivot=(X,419.)):first_line(d,f,pal)
  with d.pose(0.,-256.*t,x2,pivot=(X,648.)):second_line(d,f,pal[1])
 else:
  d.text(SMALL_HEAD.select('Link'),pal[0])
  d.text(SMALL_HEAD.select('your'),pal[1])
  d.text(SMALL_TAIL,pal[1])

def pick(d,ink,f,slot,color0):
 u=out(f,slot,slot+6.,2.86)
 if u<.01:return
 x,y=ink.anchor()
 with d.pose(0.,11.*(1.-u),1.-.031*(1.-u),pivot=(x,y)):
  d.text(ink,color0,u)
def command(d,f):
 u=out(f,1335.,1351.,2.7)
 if u<.001:return
 leave=1.-ease(f,1392.,1408.)
 press=crest(f,1370.,1382.,1418.)
 # Letter onsets follow the short dry accents. The final sequence is a valid closing phrase.
 if leave>.001:
  with d.pose(-46.*(1.-leave),(1.-u)*75.-27.*(1.-leave)):d.text(FIXES,GRAPHITE,u*leave)
 if f<1379.:
  for i,t in enumerate(SLOTS):
   part=COMMAND.select(MASTER[i])
   pick(d,part,f,t,color(DEEP,CALL,press))
 else:
  travel=ease(f,1401.,1432.)
  x,y=lerps(TOKEN.anchor(),INDEX.anchor(),travel)
  size=mix(1.,(INDEX.ink[2]-INDEX.ink[0])/(TOKEN.ink[2]-TOKEN.ink[0]),travel)
  if f<1419.:
   liftword(d,TOKEN,x,y,size,CALL,1.)
  else:
   tint=color(IRIS,UI_DUST,smooth(f,1423.,1443.))
   h=mix(2.15,1.,travel)
   liftword(d,INDEX,x,y,h,tint,1.)
  if f<1409.:
   l,t,r,b=TOKEN.ink
   reveal=between(f,1376.,1390.,1398.,1408.)
   if reveal>.005:
    end=mix(l,r,out(f,1376.,1391.))
    start=mix(l,r,ease(f,1394.,1406.))
    d.line(start,b+23.,max(end,start),b+23.,CALL,4.4,reveal)

def external(d,x,y,size,c=UI_META,a=1.):
 with d.pose(x,y,size):
  p=sk.Path()
  p.moveTo(-.07,-.35);p.lineTo(-.23,-.35);p.quadTo(-.35,-.35,-.35,-.23)
  p.lineTo(-.35,.23);p.quadTo(-.35,.35,-.23,.35);p.lineTo(.23,.35)
  p.quadTo(.35,.35,.35,.23);p.lineTo(.35,.07)
  d.path(p,c,a,w=.078)
  d.path(linepath((.13,-.37),(.37,-.37),(.37,-.13)),c,a,w=.078)
  d.line(-.028,.028,.37,-.37,c,.078,a)

def status_issue(d,f,a=1.,state='started',index=True,completion=1.,rise=1.,cycle=True):
 if a<.002:return
 y=552.
 with d.pose(0.,20.*(1.-rise)):
  code_icon(d,266.,y,58.,UI_META,a)
  if index:d.text(INDEX,UI_DUST,a)
  xx=INDEX.ink[2]+89.
  status(d,xx,y,54.,state,a,UI_BG,completion=completion)
  tag0=d.ui({'started':'In Progress','done':'Done'}[state],46.,xx+42.,y,UI_DUST,a,weight=442)
  if cycle:
   cycle_icon(d,tag0.ink[2]+99.,y,50.,UI_META,a)
   d.ui('Cycle 24',46.,tag0.ink[2]+138.,y,UI_DUST,a,weight=442)
  dots(d,1655.,y,50.,UI_META,a)
  d.text(RESULT,UI_PRIMARY,a)
def link_label(d,y=765.,a=1.):
 if a<.001:return
 d.path(poly([(247.,y-7.),(271.,y-7.),(259.,y+11.)]),UI_META,a)
 d.ui('Links',45.,291.,y,UI_DUST,a,weight=467)
 plus(d,1653.,y,44.,UI_META,a)
def link_bed(d,y=PR_Y,w=1.,a=1.,hot=0.):
 if a<.001:return
 l=245.;r=1678.;h=119.
 d.box(l,y-h*.5,(r-l)*w,h,color(0xFF1B1C21,0xFF242737,hot),15.,a)
 d.box(l,y-h*.5,(r-l)*w,h,color(0xFF23252D,0xFF323846,hot),15.,a,w=1.44)
def link_description(d,y=PR_Y,a=1.,weight=1.):
 with d.pose(0.,y-PR_Y):
  d.text(TARGET_LINK,UI_PRIMARY,a)
  d.text(TARGET_NUMBER,UI_DUST,a)
def tools(d,y=PR_Y,a=1.):
 external(d,1510.,y,47.,UI_SECOND,a)
 dots(d,1617.,y,47.,UI_META,a)
def open_label(d,y=PR_Y,a=1.,merged=False,symbol=True):
 if a<.001:return
 if symbol:pull(d,1219.,y,54.,merged,c=MERGED if merged else OPEN,a=a)
 d.ui('Merged' if merged else 'Opened',44.,1273.,y,UI_DUST,a,weight=445)

def body(d,f):
 # First an editorial PR excerpt. At the bar the same title and number land in Linear's actual Links row.
 old=f<1419.
 attach=ease(f,1402.,1438.)
 state=out(f,1419.,1441.,2.72)
 expose=out(f,1427.,1443.,2.52)
 status_issue(d,f,expose,'started',False,rise=expose)
 gate=out(f,1419.,1435.,2.71)
 link_label(d,a=gate)
 link_bed(d,a=state,hot=crest(f,1419.,1440.,1468.))
 tools(d,a=gate)
 mark=out(f,1342.,1360.,2.66)
 if mark<.002:return
 if attach<.999:
  with d.pose(0.,33.*(1.-mark)):
   for p,target,col in ((SHORT,TARGET_LINK,GRAPHITE if old else UI_PRIMARY),(NUMBER,TARGET_NUMBER,0xFF646778 if old else UI_DUST)):
    size=(target.ink[2]-target.ink[0])/(p.ink[2]-p.ink[0])
    x,y=lerps(p.anchor(),target.anchor(),attach)
    liftword(d,p,x,y,mix(1.,size,attach),col,mark)
   xx,yy=lerps((NUMBER.ink[2]+83.,820.),(1219.,PR_Y),attach)
   pull(d,xx,yy,57.-3.*attach,False,c=TEAL if old else OPEN,a=mark)
 else:
  link_description(d)
  pull(d,1219.,PR_Y,54.,False,c=OPEN)
 open_label(d,a=out(f,1430.,1448.),symbol=False)

def proofview(d,f,merged=False):
 status_issue(d,f,state='done' if merged else 'started')
 link_label(d)
 link_bed(d)
 link_description(d)
 tools(d)
 open_label(d,merged=merged)

def scene(d,f):
 if f<1325.:branch.scene(d,f);return
 background(d,f)
 pitch(d,f)
 body(d,f)
 command(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 print('ID',TOKEN.ink,'native',INDEX.ink,'anchor',SHORT.ink,NUMBER.ink,TARGET_LINK.ink,TARGET_NUMBER.ink)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 1392.)
 d.save('link.png')
