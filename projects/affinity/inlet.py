"""The magazine opens around its verb. All copies are already shaped as lines."""
from stock import *
from banks import Bank, MAIN, active
import plate
from headlines import cloud,typographic_ink,phrase,groups,held,middle

def ribbon(c,left,right,dye):
 if left.x(CY)>=right.x(CY):return
 with inside(c,left.clipping()):
  with inside(c,right.clipping(False)):rect(c,0,0,W,H,dye)

def opener_words(t):
 return cloud('open',('Design','a two-page','spread'),t,(-18,10,29),(12,14,14),early=7,shift=19)

def opening_size(t):
 return slip(t,(-1,1.36,-.015),(21,1.066,-.007),(42,1),(105,1),(129,1.04))

@lru_cache(1)
def press_stops():
 # One line, one shaping pass. Emerge from opposite sides of its x-height.
 source=phrase('open')
 data=[]
 for i,word in enumerate(opener_words(52)):
  group=word.ink
  for gl in source.clusters:
   if gl.path.isEmpty() or not group.start<=gl.start<group.start+len(group.text):continue
   x,y,r,b=group.ink
   onset=(8.4 if i==1 else 28.6)+(gl.left-x)*(.016 if i==1 else .018)
   data.append((i,gl,-30 if i==0 else onset,y,b))
 return tuple(data)

def opening_letters(t):
 dx=opener_words(t)[0].dx
 for i,gl,start,top,bottom in press_stops():
  phase=lead(t,start,start+9.65,.24)
  if phase<=.001:continue
  sign=-1 if i==1 else 1
  dy=sign*(1-phase)*(bottom-top+2)
  yield i,gl,dx,dy,phase,top-3,bottom+3

def open_type(c,t):
 if t>=46:
  ink(c,phrase('open'),INK)
  return
 for i,gl,dx,dy,phase,top,bottom in opening_letters(t):
  if phase==1:
   more(c,gl,INK,dx)
  else:
   with inside(c,(-64,top,W+128,bottom-top)):
    more(c,gl,alpha(INK,fade(phase,.07,.45)),dx,dy,blur=(1-phase)*2.1)

def opening_banks(t):
 # A pair of banks reveal two facing sheets by extending one line of type.
 width=slip(t,(-3,444,8),(10,614,23),(21,764,8),(31,852,9),(48,916),(87,890),(108,907,1),(125,1014))
 amp=slip(t,(-2,1.34,.009),(10,1.21,-.029),(37,.17,-.01),(58,0),(90,0),(108,.52),(131,1.5))
 k=active(.63)
 # x at the reading line is fixed independently of what the margins do.
 left=k.scale_x(amp*.73,k.x(CY)).offset(CX-width-k.x(CY))
 z=active(.12).reverse()
 advance=slip(t,(2,0),(17,43),(26,16,-1.7),(38,13),(48,0))
 right=z.scale_x(amp*.88,z.x(CY)).offset(CX+width+advance-z.x(CY))
 return left,right

def facing(c,t,alt=False):
 c.clear(BLACK)
 left,right=opening_banks(t)
 height=slip(t,(-10,593),(15,540,-4),(44,468),(81,468),(100,410),(125,253))
 y=CY-height
 rise=fade(t,31,66)
 opening=lead(t,95,142,.61)
 # The photograph is fixed to the canvas. Only the two edges and their paper move.
 mark=MAIN.scale_x(-.72,880).reverse()
 with at(c,CX-24*(1-rise),CY+15*rise,1.04,0,CX,CY):
  plate.place(c,0)
 if alt:
  # For A/B, use an entirely unphotographed opening down to the fold.
  rect(c,0,0,W,H,DARK)
 # A narrow, straight gutter opens only when the two sides are flat.
 paper=tint(LIME,MILK,lead(t,32,63,.48)) if not alt else LIME
 gap=mix(0,5,fade(t,31,48))*(1-fade(t,83,106))
 seam=960+140*ripple(t,34,91)
 spine=MAIN.scale_x(.55*(1-rise),MAIN.x(CY)).offset(seam-MAIN.x(CY))
 # In the second beat the outside margins are flood printed, starting at opposite corners.
 with inside(c,(0,y,W,2*height)):
  with inside(c,left.clipping()):
   with inside(c,right.clipping(False)):
    rect(c,0,0,W,H,paper)
    if gap>.05:
     shade=0.11*rise*(1-fade(t,84,108))
     band(c,[(seam-24,0),(seam+23,0)],
       [0x00151512,alpha(INK,shade*.42),alpha(INK,shade),alpha(WHITE,shade*.67),0x00ffffff],
       (seam-24,0,47,H),[0,.43,.504,.59,1])
     path(c,spine.trace(),alpha(INK,.32*min(1,gap/4)),min(gap,1.5))
    # Fields use the same height polynomial as the large path drawn later.
    front=lead(t,64,100,.42)
    if front>0:
     with at(c,W,0,1,90,0,0,16/9):
      k=MAIN.scale_x(.21,MAIN.x(CY)).offset(mix(-80,226,front)-MAIN.x(CY))
      path(c,k.clipping(False,0,H,0),tint(paper,LIME,front))
     with at(c,0,H,1,-90,0,0,16/9):
      k=MAIN.scale_x(.24,MAIN.x(CY)).offset(mix(-80,199,front)-MAIN.x(CY))
      path(c,k.clipping(False,0,H,0),tint(paper,LIME,front))
 z=opening_size(t)
 with at(c,CX,CY,z,0,CX,CY):
  open_type(c,t)
 # The image margin and two page surfaces become a single dark ink pass.
 if t>=104:
  foldcut(c,t)

def fold(t):
 # Top and bottom carry the two halves in opposite directions and meet off-center.
 a=lead(t,104,127.93,.65)
 b=lead(t,110,133,.61)
 return a,b
def foldcut(c,t):
 a,b=fold(t)
 if a>0:
  with at(c,W,0,1,90,0,0,16/9):
   t1=mix(-106,710,a)
   high=MAIN.scale_x(-.36,MAIN.x(CY)).offset(t1-MAIN.x(CY))
   path(c,high.clipping(False,0,H,-20),BLACK)
 if b>0:
  with at(c,0,H,1,-90,0,0,16/9):
   t2=mix(-116,780,b)
   low=MAIN.scale_x(.44,MAIN.x(CY)).offset(t2-MAIN.x(CY))
   path(c,low.clipping(False,0,H,-20),BLACK)

CURRENT='bridge'

def lower_bank(t,option=None):
 option=option or CURRENT
 # The first contact with the lower edge is synchronized to the pencil.
 # Keep the tip on the sheet as the amplitude of the bank opens out.
 if option=='steady':
  off=slip(t,(160,1234),(196,966,-6),(221,827),(236,779,-4),(246,700,-20),(259,-105,-60),(270,-463))
  amp=.62
  trace=lead(t,168,209,.56)
 else:
  off=slip(t,(160,1234),(181,1049,-14),(191,908,-10),(205,831,-5),(229,780,-1.7),
           (236,763,-3.6),(246,700,-20),(259,-105,-60),(270,-463))
  gain=slip(t,(168,.017),(181,.062,.007),(186,.141,.013),(196,.257,.008),
            (210,.395,.013),(222,.545,.009),(240,.62))
  amp=gain if option=='bridge'else -gain
  trace=lead(t,179,218,.44)
 width=slip(t,(165,68),(203,237,2),(242,368,8),(255,456),(267,0))
 k=active(.82).reverse().scale_x(amp,840)
 return k.offset(off-k.min_x),width,trace

def white_passage(t):
 k,width,_=lower_bank(t)
 path=k.offset(width).clipping(True,0,H,H+4)
 path.transform(sk.Matrix.MakeAll(0,-16/9,W,1,0,0,0,0,1))
 return path

def second(c,t):
 g=groups('first',('in','one','Affinity file.'))
 starts=(123,129,137)
 parts=g.at(t,starts,duration=(9,10,12),lead=6,move=16)
 # An uninterrupted line. The final noun arrives from the former paper edge.
 typographic_ink(c,parts,[MILK,LIME,MILK],style='focus')
 # The first copper at the bottom right has the same curve as the active pen.
 if t>162:
  k,width,edge=lower_bank(t)
  with at(c,W,0,1,90,0,0,16/9):
   lower=k.offset(width)
   p=k.clipping(True,0,H,H+4)
   if k.min_x<H and lower.max_x>0:
    with inside(c,p):
     with at(c,0,H,1/(16/9),-90,0,0,1):
      # A quarter turn under the clip cancels the reading-space rotation.
      plate.place(c,0)
   path(c,lower.clipping(True,0,H,H+4),MILK)
   if t<260:
    if edge>0:path(c,k.trace(H*edge),LIME,3.8)
    if 0<edge<1:
     with at(c,k.x(H*edge),H*edge,1,0,0,0,9/16):
      circle(c,0,0,8.35*(1-fade(edge,.98,1)),LIME)

def river_gap(t):
 return slip(t,(319,0),(329,12,1.35),(359,145),(373,128),(382,242,24),(401,1980))
def ink_gap(t):
 return river_gap(t)+28*lead(t,314,334)*(1-lead(t,377,388))
def narrow(t):
 # Each bank has two longer approaches and a tight controlled throat through the word.
 x=middle('river','bank.')[2]
 half=river_gap(t)/2
 contour=Bank(((0,x+183,-1.38),(215,x-164,.32),(456,x-7,.038),
               (533,x,.13),(623,x+6,-.08),(896,x-231,.45),(1080,x+50,1.78)))
 a=clip(half/52)
 b=hurry(t,300,346)
 left=Bank(tuple((y,v-d,s)for (y,v,s),d in zip(contour.v,(118*b+half,47*b+half,.83*half,half*.74,.84*half,123*b+half,230*b+half))))
 right=Bank(tuple((y,v+d,s)for (y,v,s),d in zip(contour.v,(152*b+half,167*b+half,.83*half,.79*half,.84*half,78*b+half,113*b+half))))
 return left,right

def reach(t):
 # At 334 the tip arrives between the upper strokes of the separated word.
 return slip(t,(299,-30),(320,274,18),(334,492.7,16),(342,608,24),(354,947,28),(363,1216))
def river_tip(t,a,d):
 head=mix(38,90,fade(t,321,353))
 yc=reach(t)-head
 xa,xb=a.x(yc),d.x(yc)
 return ((xa,yc),(xa+a.dx(yc)*head*.69,yc+head*1.28),
         (xb+d.dx(yc)*head*.91,yc+head*1.11),(xb,yc))
def river_strip(c,t):
 if t<300:return
 a,d=narrow(t)
 extent=reach(t)
 # The original cyan channel is visible. Grading belongs to the later shot.
 if extent>0:
  # A swept cap follows the tangent. The leading edge closes cleanly.
  (xa,yc),p1,p2,last=river_tip(t,a,d)
  lip=sk.Path()
  lip.moveTo(-2,-30)
  lip.lineTo(-2,yc)
  lip.lineTo(xa,yc)
  lip.cubicTo(*p1,*p2,*last)
  lip.lineTo(W,yc)
  lip.lineTo(W,-30)
  lip.close()
  with inside(c,a.clipping()):
   with inside(c,d.clipping(False)):
    with inside(c,lip):
     plate.place(c,0,rect=(-280,-572,2670,2670))
 if t<378 and extent>0:
  # Live outline on the left bank ends precisely where the cap begins.
  end=min(H,max(0,yc))
  if end>0:
   path(c,a.trace(end),alpha(TEAL,fade(t,301,309)*(1-fade(t,344,373))),2.2)

def river_text(c,t,alt=False,transfer=True):
 if t<288:
  q=cloud('river',('In Vector,','draw the','riverbank.'),t,(256,266,277),(10,11,11),early=6,shift=16)
  typographic_ink(c,q,[INK,INK,TEAL],style='ink')
  return
 g=phrase('river')
 l,r,center=middle('river','bank.')
 gap=ink_gap(t)
 # The first term retains a clear shape as the moving river separates its two roots.
 clean=lead(t,372,398,.52)
 x=-gap*.5 if t<372 else -ink_gap(372)*.5-312*clean
 with at(c,x,0):
  if t<=372:
   ink(c,g.select('In Vector, draw the'),INK)
  else:
   # The second shot owns the Vector name after its release.
   words=groups('river',('In','Vector,','draw','the','riverbank.')).parts
   for i,w in enumerate(words[:4]):
    if i==1:continue
    f=lead(t,372+i*.7,383+i*.7)
    more(c,w,alpha(INK,(1-f)**1.39),-66*f,126*f,blur=f*6)
  term=g.select('river')
  more(c,term,alpha(TEAL if not alt else BLUE,1-fade(t,378,388)),dy=clean*160)
 if t<=372:
  more(c,r,TEAL if not alt else BLUE,gap*.5)
 else:
  more(c,r,alpha(TEAL,1-fade(t,381,389)),gap*.5,dy=-clean*143)
 if t>372 and transfer:
  vector_transfer(c,t)

def vector_transfer(c,t,bar=None):
 """The word takes the glyph shapes of the UI only as it enters the control."""
 from controls import STUDIO_S
 part=phrase('river').select('Vector')
 live=letters('Vector',13.86*STUDIO_S,0,0,'ui',.5,True,-.013,560)
 x,y=part.anchor()
 run=lead(t,372,398,.52)
 destination=(72.93-12.5)*STUDIO_S
 xx,yy=mix(x-ink_gap(372)*.5,destination,run),mix(y,28.30*STUDIO_S,run)
 final=(live.ink[2]-live.ink[0])/(part.ink[2]-part.ink[0])
 z=mix(1,final,run)
 if bar is None:
  more(c,part,INK,xx-x,yy-y,z)
  return
 track=(-2,bar-2*STUDIO_S,W+4,55*STUDIO_S)
 pocket=sk.Path()
 r=13.75*STUDIO_S
 pocket.addRoundRect(box((18.7-12.5)*STUDIO_S,bar+10.36*STUDIO_S,
                         88.95*STUDIO_S,34.18*STUDIO_S),r,r)
 with inside(c,track,True,False):more(c,part,INK,xx-x,yy-y,z)
 with inside(c,track,False,False):
  with inside(c,pocket,True):more(c,part,MILK,xx-x,yy-y,z)
  with inside(c,pocket):
   with at(c,xx,yy,z/final):ink(c,live,0xff090909)

def river(c,t,alt=False):
 if t>=266:c.clear(MILK)
 river_strip(c,t)
 river_text(c,t,alt)

def show(c,t,alt=False):
 if t<134:facing(c,t,alt)
 else:c.clear(BLACK)
 if 122<=t<266:second(c,t)
 if 256<=t<266:
  with inside(c,white_passage(t)):river(c,t,alt)
 elif t>=266:river(c,t,alt)
