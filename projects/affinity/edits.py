"""The single drag, open contour and live paragraph.

The large sentence is a close-up of the first fifteen composed words.
Its three new positions are taken, phrase by phrase, from the actual output
column. No new words replace the old ones. Row migrations get an explicit
empty measure between baselines while their neighboring words make room.
"""
from stock import *
from banks import Bank, MAIN,active
from controls import handles,ACTIVE
from headlines import cloud,groups,phrase,held,typographic_ink
from functools import lru_cache as memo
import request
import exchange
import tangent
import journal
import plate
from journal import ARTICLE,COL,BASE,LEAD

EMPHASIS=0xff0f54d6
DIRECT=0xff143abd
RICH=0xff133d90
# View registration in points of the cropped page, independent of the drag.
ANCHOR=610,604
FINAL_Z=4.34
FINAL_X=145
FINAL_Y=494
FINAL_CENTRE=FINAL_X+(ANCHOR[0]-COL)*FINAL_Z,FINAL_Y+(ANCHOR[1]-BASE)*FINAL_Z
def drag(t):
 return lead(t,1648,1704,.61)
def camera(t):
 x=slip(t,(1498,1693),(1519,1342,-26),(1542,926,-13),(1560,825),(1705,825),
        (1743,955),(1781,937,-1.4),(1811,906,-1.7),(1839,858),
        (1876,FINAL_CENTRE[0]),(1914,FINAL_CENTRE[0]),(1967,610))
 y=slip(t,(1498,591),(1556,568),(1703,568),(1745,772,4.1),(1785,973,5.6),
        (1838,1244,4.72),(1876,FINAL_CENTRE[1]),(1914,FINAL_CENTRE[1]),(1967,604))
 z=slip(t,(1498,1.67),(1702,1.67),(1737,1.74,.005),(1779,2.16,.012),
        (1820,2.81,.024),(1876,FINAL_Z),(1914,FINAL_Z),(1967,1))
 return x-610*z,y-604*z,z
def screen(t,x,y):
 tx,ty,z=camera(t)
 return tx+x*z,ty+y*z
def silhouette(t):
 return active(drag(t)).shift(*camera(t))
def channel(c,t,alt=False):
 if t<1498:return
 k=active(drag(t))
 x,y,z=camera(t)
 with at(c,x,y,z):
  with inside(c,k.clipping(True,-281,1493,2461)):
   if 1560<=t<=1702:plate.register(c,2,sharp=True)
   else:plate.place(c,2,sharp=True)
  if t<1758:
   mark=fade(t,1514,1539)*(1-fade(t,1715,1753))
   expose=lead(t,1543,1574,.63)*(1-lead(t,1701,1736,.56))
   chosen=2 if t>=1621 else None
   # Only one smooth point becomes solid. Its two controls always stay collinear.
   size=1.18+.13*fade(t,1621,1625)
   handles(c,k,chosen,expose,size,mark)
def pull_title(c,t,alt=False):
 if t<1551 or t>=1701:return
 k=silhouette(t)
 p=k.clipping(False,-70,H+70,-250)
 words=cloud('drag',tangent.WORDS,t,(1552,1563,1570),(11,11,12),early=6)
 f=fade(t,1599,1624)
 with inside(c,p):
  with at(c,CX-tangent.margin(),558,1,0,CX,CY):
   for j,w in enumerate(words):
    tx,ty,op,shift=tangent.movement(j,t)
    if w.phase<=0 or shift>=1:continue
    value=tint(INK,DIRECT,f) if j==1 else INK
    d=1-w.phase
    x=w.dx+16*d+tx
    y=72*d+ty
    more(c,w.ink,alpha(value,w.phase**.7*op),x,y,blur=d*3+5*shift)
@memo(1)
def readings():
 prior=[w for r in journal.column(MAIN)for w in r.words][:15]
 current=[w for r in journal.column(active(1.))for w in r.words][:15]
 assert [w.text for w in prior]==[w.text for w in current]
 assert [w.text for w in prior[6:9]]==['loop,','the','two']
 assert [w.text for w in prior[9:11]]==['arms','of']
 assert [w.text for w in prior[11:]]==['the','river','nearly','meet.']
 return tuple(zip(prior,current))
def measure(t):
 if t>=1914:
  x,y=screen(t,COL,BASE)
  z=camera(t)[2]
  return x,y,z,z*LEAD
 x=slip(t,(1732,114),(1782,134,0),(1825,132),(1878,145))
 y=slip(t,(1732,532),(1776,487),(1824,464),(1878,494))
 z=slip(t,(1732,2.36),(1782,2.79,.003),(1810,2.943,.007),(1847,3.55,.032),(1878,FINAL_Z))
 lead_size=slip(t,(1732,124),(1778,134),(1808,180),(1834,180),(1853,144),(1882,LEAD*FINAL_Z))
 return x,y,z,lead_size

@dataclass(frozen=True)
class Registration:
 word:object
 x:float
 y:float
 z:float
 light:float
 dye:int
 @property
 def bounds(self):
  l,a,r,b=self.word.ink
  xx=self.x-self.word.left*self.z
  yy=self.y-self.word.baseline*self.z
  return xx+l*self.z,yy+a*self.z,xx+r*self.z,yy+b*self.z
 def print(self,c):
  if self.light<=.001:return
  with at(c,self.x,self.y,self.z,0,self.word.left,self.word.baseline):
   ink(c,self.word,alpha(self.dye,self.light))

def transport(n,t):
 if n<6:return 0.,0.
 if n<9:
  r=t-1.42*(n-6)
  x=lead(r,1811,1837,.47)
  y=slip(r,(1802,0),(1815,.494,.009),(1832,.537,.007),(1847,1))
  return x,y
 if n<11:
  r=t-1.7*(10-n)
  return lead(r,1809,1836,.39),0.
 r=t-(n-11)*1.23
 return lead(r,1796,1820,.4),lead(r,1788,1814,.48)
def words(t,alternate=False):
 x,y,z,spacing=measure(t)
 for n,(a,b)in enumerate(readings()):
  if alternate:
   # A genuine cut for the alternate. Place it between the two exposures.
   hx=vy=1 if t>=1825.5 else 0
  else:hx,vy=transport(n,t)
  k=mix(a.left,b.left,hx)-COL
  h=(mix(a.baseline,b.baseline,vy)-BASE)/LEAD
  b0=1733+1.23*n+4.4*(n>8)
  op=lead(t,b0,b0+15,.42)
  top=y+spacing*h+13*(1-op)
  left=x+z*k+14*(1-op)
  dye=ARTICLE
  if 6<=n<9:dye=tint(dye,EMPHASIS,lead(t,1786,1802)*(1-fade(t,1857,1888)))
  if n>=11:dye=tint(dye,RICH,lead(t,1773,1789)*(1-fade(t,1811,1827)))
  yield Registration(b if t>=1856 else a,left,top,z,op,dye)
def proof_line(c,t,alt=False):
 if t<1732:return
 for q in words(t,alt):q.print(c)
def crop_origin(t):
 x=slip(t,(1702,638),(1742,652),(1798,688),(1857,714),(1914,714),
        (1937,549,-7),(1955,463))
 y=slip(t,(1702,186),(1742,194),(1841,211),(1914,218),(1933,175,-3),(1956,81))
 z=slip(t,(1702,.856),(1742,.907),(1798,.962),(1867,1.069),(1914,1.069),
        (1939,.775,-.017),(1951,.65))
 if t<1852:
  l=x-579*z
  k=silhouette(t)
  edge=k.limit(y-87,y+85)
  limit=edge-55
  # Feather the contact between the moving edge and the target measure.
  # Only the trailing edge gives way. The sentence keeps its left origin.
  r=x+579*z
  soft=max(0.,26.-abs(r-limit))
  width=min(r,limit)-soft*soft/104-l
  z=width/1158
  x=l+width*.5
 return x,y,z

@memo(1)
def benefit_words():
 a=phrase('crop')
 b=phrase('reflow')
 return tuple((a.select(x),b.select(y))for x,y in [('The','The'),('crop','text'),('changes.','reflows.')])

def benefit(c,t,alt=False):
 if not 1701<t<1950:return
 x,y,z=crop_origin(t)
 pairs=benefit_words()
 if t<1727:
  v=cloud('crop',('The','crop','changes.'),t,(1702,1708,1716),(11,11,11),early=6,shift=12)
  with at(c,x,y,z,0,CX,CY):typographic_ink(c,v,[INK,EMPHASIS,INK],style='focus')
  return
 with at(c,x,y,z,0,CX,CY):
  if exchange.MODE!='prior'and 1727<=t<1929:
   exchange.perform(c,t)
   return
  for i,(a,b)in enumerate(pairs):
   retire=lead(t,1929+2.6*i,1941+2.6*i,.64)
   if retire>=1:continue
   if i==0:
    # The definite article is held in place through a two-step copy change.
    u=lead(t,1819,1858,.43)
    ax,ay=a.anchor()
    bx,by=b.anchor()
    gain=(b.ink[2]-b.ink[0])/(a.ink[2]-a.ink[0])
    more(c,a,alpha(INK,1-retire),u*(bx-ax),u*(by-ay)-87*retire,mix(1,gain,u),blur=retire*4)
    continue
   entry=1819 if i==1 else 1841
   u=lead(t,entry,entry+20,.5)
   dye=INK if i==2 else EMPHASIS
   shift=0
   if i==2:shift=23*lead(t,1819,1839,.5)
   if i==1:shift=18*lead(t,1819,1839,.5)
   if u<=0:more(c,a,dye,dx=shift);continue
   if u>=1:
    more(c,b,alpha(dye,1-retire),dy=-89*retire,blur=4*retire)
    continue
   with inside(c,(min(a.ink[0],b.ink[0])-8,457,max(a.ink[2]-a.ink[0],b.ink[2]-b.ink[0])+39,165)):
    more(c,a,alpha(dye,1-fade(u,.23,.69)),dx=shift,dy=-118*u,blur=5*u)
    more(c,b,alpha(dye,fade(u,.29,.73)),dy=118*(1-u),blur=5*(1-u))

def assembly(c,t):
 if t<=1914:return
 x,y,z=camera(t)
 with at(c,x,y,z):
  for r in journal.layout(active(1.)):
   if r.column and r.i<15:continue
   start=1913+.029*max(0,r.y-467)
   if not r.column:start+=3
   amp=lead(t,start,start+20,.5)
   more(c,r.run,alpha(ARTICLE,amp),dy=5*(1-amp))
  # The final editorial word clears at 1946.2. Wait until it has left the
  # top of the printed column before revealing the header in the same space.
  a=lead(t,1947,1961,.46)
  if a>0:journal.furniture(c,alpha(ARTICLE,a))
def act(c,t,alt=False):
 if t<1557:
  request.spell(c,t)
 else:c.clear(tint(request.LIT,MILK,lead(t,1587,1649,.48)))
 # Keep the selected point and its two handles in front of the copy.
 # The curve absorbs the word, the blue control remains visible.
 pull_title(c,t,alt)
 channel(c,t,alt)
 if t>1701:
  k=silhouette(t)
  with inside(c,k.clipping(False,-128,H+128,-128)):
   proof_line(c,t,alt)
   assembly(c,t)
   benefit(c,t,alt)
 if t>1929:
  with at(c,*camera(t)):journal.gutter(c,weight=lead(t,1929,1967))
def show(c,t,alt=False):
 if t<1498:request.show(c,t,alt)
 else:act(c,t,alt)
