"""A push through one piece of print, a late insertion and a variable space for 'river'."""
from stock import *
from banks import Bank, MAIN, active
from headlines import cloud,typographic_ink,phrase,groups,held,middle
import wind
import journal
import water
import plate

PRINT=journal.ARTICLE
LIT=0xffbbf883
RIVER=0xff063180
SOLAR=0xffffa76a
@lru_cache(1)
def title():
 t='Meander'
 return letters(t,fit(t,693,181,'fold'),journal.LEFT-3,201,'fold',0)

def zoom(t):
 # A point inside the lower lobe of the printed a. At 133× even the far corner of
 # the editorial frame is reading unbroken dark ink from the same stroke.
 a,b=364.5,207.5
 q=lead(t,1269,1286,.5)
 x,y=mix(a,CX,q),mix(b,CY,q)
 e=slip(t,(1269,0),(1276,.42,.133),(1286,2.44,.26),(1294,4.52,.157),(1300,4.987))
 return a,b,x,y,exp(e)
def in_press(c,t):
 if t>=1298:c.clear(PRINT);return
 c.clear(MILK)
 a,b,x,y,z=zoom(t)
 with at(c,x,y,z,0,a,b):
  if z<8:
   journal.spread(c,MAIN,'tight',2,print_only=False)
  else:ink(c,title(),PRINT)
def title_mask(t):
 a,b,x,y,z=zoom(t)
 m=sk.Matrix.MakeAll(z,0,x-z*a,0,z,y-z*b,0,0,1)
 p=sk.Path(title().path);p.transform(m)
 return p
@lru_cache(1)
def before_note():
 return letters('Then comes the note.',110,CX,CY,'display',.5,True,-.035)
def insertion(t):
 u=lead(t,1294,1313,.39)
 after=phrase('note')
 before=before_note()
 one=after.select('Then comes the')
 three=after.select('note.')
 x=mix(before.select('Then comes the').ink[0],one.ink[0],u)
 xx=mix(before.select('note.').ink[2],three.ink[2],u)
 return x-one.ink[0],xx-three.ink[2]
def adjective_size(t):
 return slip(t,(1305,.716,.045),(1308,.825,.027),(1312,.917,.017),(1321,1))
def append(c,t,alt=False):
 if t<1286:return
 a=phrase('note')
 h=insertion(t)
 l,r=h
 off=lead(t,1394,1418,.64)
 z=slip(t,(1285,1.15),(1299,1.088,-.003),(1322,1),(1360,1),(1406,1.033),(1422,1.195))
 with at(c,CX-246*off,CY-47*off,z,0,CX,CY):
  for i,s in enumerate(['Then comes','the','note.']):
   lead_in=1286+i*2.7
   q=lead(t,lead_in,lead_in+8,.29)
   if q<=0:continue
   bit=a.select(s)
   part=lead(t,1399+i*2,1415+i*2,.48)
   d=l if i<2 else r
   more(c,bit,alpha(MILK,q*(1-part)),d+16*(1-q),4*(1-q)+part*(-86+95*i),blur=(1-q)*4.6+part*5)
  # The adjective is printed into the opening left by shifting both runs.
  k=lead(t,1305,1321,.26)
  if k>0:
   part=lead(t,1402,1417,.6)
   gl=a.select('last-minute')
   z=adjective_size(t)
   dye=LIT if not alt else SOLAR
   more(c,gl,alpha(dye,k**.62*(1-part)),dy=45*(1-k)+part*105,z=z,blur=4*(1-k))

def inlet(t):
 # A single bank. The front carries the green type color over the entire sheet.
 d=lead(t,1385,1426,.59)
 a=.72+.31*ripple(t,1398,1428)
 b=MAIN.scale_x(a,MID)
 return b.offset(mix(2251,-448,d)-MID)
MID=915
def more_space(t):
 return slip(t,(1430,1),(1442,1.014,.006),(1473,2.116),(1496,2.041),
             (1518,1.87,-.026),(1542,.96),(1555,.7))
def quote_lift(t):
 return clip((more_space(t)-1)/1.116)
def more_ink(c,t,alt=False):
 full=phrase('request')
 parts=groups('request',('“More','river,','please.”'))
 cloud=parts.at(t,(1410,1416,1422),duration=(11,12,11),lead=6,move=14)
 if t<=1410:return
 word=full.select('river,')
 m=more_space(t)
 x,y=word.anchor()
 delta=(word.ink[2]-word.ink[0])*(m-1)*.5
 release=lead(t,1527,1555,.52)
 q=quote_lift(t)
 delta+=18*q
 with at(c,CX-115*release,CY+2*q,1+.019*ripple(t,1432,1473),0,CX,CY):
  for i,w in enumerate(cloud):
   exit=lead(t,1531+(2-i)*4,1548+(2-i)*4,.65)
   if w.phase<=0 or exit>=1:continue
   g=w.ink
   r=1-w.phase
   dx=w.dx+delta*(i-1)
   dy=54*r-94*exit
   col=alpha(PRINT,w.phase**.77*(1-exit))
   if i!=1:
    more(c,g,col,dx,dy+37*q,blur=4*r+4*exit)
   else:
    cx,cy=g.anchor()
    # The comma and the type on either side keep a common baseline, even
    # as the river contracts at the end of the quotation.
    inner=37*q-(full.baseline-cy)*(m-1)
    with at(c,cx+dx,cy+dy+inner,m,0,cx,cy):
     hue=tint(PRINT,RIVER,fade(t,1418,1440))
     ink(c,g,alpha(hue,w.phase**.83*(1-exit)))
     # Registered river detail passes through the word without changing its outline.
     if not alt and 1442<t<1543:
      with inside(c,g.path):
       hot=q*(1-fade(t,1516,1542))
       pic_z=.41
       rect0=(cx-1800*pic_z+mix(39,-38,fade(t,1440,1540)),cy-1055*pic_z,
              water.SIDE*pic_z,water.SIDE*pic_z)
       water.lift(c,rect0,solid=0xff1666de,opacity=.98*hot)
def spell(c,t,alt=False):
 in_press(c,t)
 if t<1298:
  with inside(c,title_mask(t)):append(c,t,alt)
 elif t<1421:append(c,t,alt)
 if t>1385:
  if alt:
   if t>=1414:
    c.clear(LIT)
    more_ink(c,t,alt)
  elif t<1426:
   p=inlet(t).clipping()
   with inside(c,p):
    rect(c,0,0,W,H,LIT)
    more_ink(c,t)
  else:
   c.clear(LIT)
   more_ink(c,t)

def show(c,t,alt=False):
 if t<1269:wind.show(c,t,alt)
 else:spell(c,t,alt)
