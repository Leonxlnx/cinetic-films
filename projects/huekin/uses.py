"""The chosen pair is the parent of three real checked destinations."""
from inverse import *
USES=('Site','Ticket','Sign')
XX=(362,960,1558)
def glyph_link(c,x,y,u,col=BLANC,z=1):
 with local(c,x,y,z):
  # Two hooks and a connecting bar. These are also the inspector's pair tool.
  for d in (-1,1):
   p=sk.Path().moveTo(-5,-14).lineTo(-13,-14)
   p.cubicTo(-32,-14,-32,14,-13,14).lineTo(-5,14)
   with local(c,-d*(1-u)*26,0,rot=-32+90*(1-d)):colorpath(c,p,col,1,5.1)
  line(c,-12*u,7.44*u,12*u,-7.44*u,col,4.7,u)
def link_copy(c,f,col):
 g=display(P13,146,449,-.021)
 y=362-91*move(f,1734,1779,1.42)
 l=g.piece('Link')
 a=l.anchor()[0]
 q=g.piece('the pair')
 u=move(f,1725,1744,1.35)
 v=move(f,1742,1764,1.42)
 scale=1+.44*(1-u)
 w=l.ink[2]-l.ink[0]+u*(q.ink[2]-l.ink[2])+v*(g.right-q.ink[2])
 x=960-(l.ink[0]+w*.5)*scale
 with local(c,x,y,scale):
  colorpath(c,l.path,col)
  for word,enter in (('the pair',u),('across',v)):
   if enter<=0:continue
   p=g.piece(word);left,top,right,b=p.ink
   with clip(c,(left-6,top-5,left+(right-left+5)*enter,b+6)):
    with local(c,-37*(1-enter),0):colorpath(c,p.path,col,blur=4*(1-enter))
def nominated(f):
 u=move(f,1724,1774,1.53)
 v=move(f,1724,1763,1.54)
 w=blend(1610,734,u)+1130*(1-v)
 h=blend(810,184,u)+737*(1-v)
 x=960;y=blend(693,515,u)
 r=min(.5*h,blend(490,76,u))
 return capsule(box(x-.5*w,y-.5*h,x+.5*w,y+.5*h),1,r),y,u,v
def destination(c,f,x,i,stage=0):
 t=(1788,1809,1831)[i]
 down=hump(f,t-2,t+17)
 sw=move(f,t,t+14)
 u=move(f,1752+i*6,1781+i*6,1.29)
 y=864+(1-u)*43
 col=DUSK
 if u>0:
  with local(c,x,y,1-.031*down):
   w=typeset(USES[i],69,487,-.023).ink[2]*2
   total=w+193
   icon(c,USES[i].lower(),-total*.5+40,0,col,69*max(.001,u),u)
   inline(c,USES[i],69,-total*.5+108,0,col,487,-.023,0,a=u)
   with local(c,total*.5-34,0,u):
    block(c,-31,-31,31,31,DUSK,11,1-sw,3)
    block(c,-32,-32,32,32,change(FADED,PAPER.field,sw),12,sw)
    if sw>0:icon(c,'check',0,0,BLANC,53,openup(f,t+3,t+17))
def branch(c,f,d):
 x=XX[d]
 dx=x-960
 t=(1788,1809,1831)[d]
 power=move(f,1743+d*4,1784+d*4,1.39)
 hilite=move(f,t-16,t+8,1.41)
 y=693
 if d==1:route=sk.Path().moveTo(960,580).lineTo(960,757)
 else:
  n=copysign(1,dx)
  route=sk.Path().moveTo(960,580)
  route.cubicTo(960,657,960,693,960+n*73,y)
  route.lineTo(x-n*72,y)
  route.cubicTo(x-n*23,y,x,y+14,x,757)
 outline(c,route,power,EDGE,5.2)
 if hilite>0:outline(c,route,hilite,PAPER.field,6)
 if power==1:
  disk(c,x,757,11,change(EDGE,PAPER.field,hilite))
def assign(c,f):
 canvas(c,SURFACE)
 v=move(f,1741,1772)
 mask,y,u,appear=nominated(f)
 if f>1743:
  for i in range(3):branch(c,f,i)
  for i,x in enumerate(XX):destination(c,f,x,i)
 toolbar(c,f,dy=-112*(1-v),mode='Linked uses')
 link_copy(c,f,TEXT)
 with clip(c,mask):
  canvas(c,PAPER.field)
  link_copy(c,f,BLANC)
  with local(c,960+36*u,y,blend(1.276,.566,u)):
   display(DATE,141,475,-.02).ink(c,0,0,PAPER.ink)
  if u>0:
   p=move(f,1755,1778)
   edge=960+36*u-display(DATE,141,475,-.02).w*.5*blend(1.276,.566,u)
   if p>0:glyph_link(c,edge-63,y,p,z=p*1.23)
def uses(c,f):
 if f<1724:inverse(c,f)
 else:assign(c,f)
