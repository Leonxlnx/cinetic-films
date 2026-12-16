"""The active edge, from the split word to a clipped satellite photograph."""
from stock import *
from banks import Bank, MAIN
from controls import studio_bar, handles, layers_chrome, layer, ACTIVE, BLUE_LINE, BAR, LINE
from headlines import cloud,typographic_ink,phrase,groups,held,middle
import inlet
import plate

# Screen registration of the smooth node shared by the two views.
def ink_view(t):
 run=lead(t,409,448,.58)
 return mix(1040,668,run),mix(604,713,run),mix(1,1.08,run)
def at_spread(c,t):
 x,y,z=ink_view(t)
 return at(c,x,y,z,0,1040,604)
def spread_pos(x,y,t):
 a,b,z=ink_view(t)
 return a+(x-1040)*z,b+(y-604)*z
def chosen(t):
 # A new smooth knot is shaped with its pair of opposing handles.
 a=lead(t,398,424,.41)
 return Bank(tuple((v,x-165*(1-a),mix(.52,d,a))if i==2 else (v,x,d)
                   for i,(v,x,d)in enumerate(MAIN.v)))
def approach_curve(t):
 a,b=inlet.narrow(min(t,381))
 if t<381:return a,b
 k=chosen(t)
 q=lead(t,381,402,.38)
 ys=sorted(set(a.ys+k.ys))
 left=Bank(tuple((y,mix(a.x(y),k.x(y),q),mix(a.dx(y),k.dx(y),q))for y in ys))
 right=b.offset(1078*lead(t,381,397,.61))
 return left,right

def intake(c,t):
 c.clear(MILK)
 left,right=approach_curve(t)
 with inside(c,left.clipping()):
  with inside(c,right.clipping(False)):
   plate.place(c,0,rect=(-280,-572,2670,2670))
   if t>382:
    # Let the warm print recede from the pen's passage.
    front=mix(0,2314,lead(t,382,400,.59))
    edge=left.offset(front)
    path(c,edge.clipping(False),LIME)
 if t<398:inlet.river_text(c,t,False,False)

def panel_x(t):
 return slip(t,(416,1988),(428,1810,-38),(442,1160,-33),(454,1035),(537,1035),(547,1181,38),(558,1514))
def upper(t):
 return 355+slip(t,(433,0),(457,-12),(541,-12),(557,-355))
def retained(t):
 return lead(t,496,510,.58)
DROP='chip'

def ghost(c,t,variant,pull,land):
 from controls import thumbnail,ui_text,ICE,LINE
 if t<=466 or t>=510:return
 onset=lead(t,466,473,.41)
 seat=lead(t,496,510,.58)
 value=onset*(1-seat)
 side=mix(48.8,30.5,value)
 # The released picture really seats in the indented picture well. Its
 # arrival is simultaneous with the same crop in the enlarged spread.
 x=mix(17+90*pull,33,seat)
 y=mix(76.58+60*pull,126.58,seat)
 with inside(c,(0,76,315,102)):
  with at(c,x,y):
   if variant=='chip':
    rect(c,-2,1.05,side+4,side+4,alpha(BLACK,.65*value),2.71,0,2.1)
    rect(c,-1.23,-1.23,side+2.46,side+2.46,alpha(ICE,value),2)
    thumbnail(c,'photo',0,0,side)
   elif variant=='proxy':
    w=side+min(81.,210-x-side)
    rect(c,-1,1,w+1,side+3,alpha(BLACK,.69*value),3,0,3)
    rect(c,-.7,-.54,w+.4,side+1.08,0xff466b8f,2)
    thumbnail(c,'photo',0,0,side)
    ui_text(c,'Mississippi',13,side+9,side*.5+1,WHITE,0)
   else:raise ValueError(variant)

def layers(c,t):
 # A real source object is dragged onto the name of its parent.
 px=panel_x(t)
 if px>=1923:return
 w=316
 with at(c,px,upper(t),4.09):
  rect(c,-.5,0,w+1,333,BAR)
  layers_chrome(c,w)
  select=fade(t,444,452)
  pull=lead(t,466,490,.52)
  land=retained(t)
  lit=fade(t,478,484)*(1-fade(t,496,501))
  rect(c,0,76,w,100,0xff292929)
  if land<1:
   layer(c,'photo',76,w,0,select)
   # Keep the actual source row until the drop, as in the Studio.
   dim=fade(t,466,473)
   if dim>0:rect(c,.5,76.4,w-1,49.16,alpha(BAR,.4*dim))
  if land>0:layer(c,'photo',126,w,16,1,waiting=land<1)
  layer(c,'bank',126-50*land,w,0,1-select,land,lit,t>=500.5)
  ghost(c,t,DROP,pull,land)
  line(c,0,0,0,328,LINE,2,False)
def shoulder(t):
 return slip(t,(378,-363),(391,-52,17),(399,0),(416,0),(430,-363))

def masks(c,t):
 # Before clipping the blue object frame describes the placed photograph.
 # On release it coincides with the vector silhouette, with a retained edge.
 if t<448:return
 a=lead(t,448,469,.41)
 b=retained(t)
 left=spread_pos(0,604,t)[0]
 right=spread_pos(W,604,t)[0]
 pen=mix(1492,left,a)
 with at_spread(c,t):
  if b>0:k=MAIN.offset(-1142*(1-b))
  else:k=None
  move=(pen-left)/ink_view(t)[2]
  with inside(c,(move,-300,W+120,1700)):
   if k is None:
    if t<469:
     with at(c,move,0):plate.place(c,0)
    else:plate.register(c,0)
   else:
    with inside(c,k.clipping(outer=3120)):
     plate.register(c,0)
 if 448<t<471 and pen>-8:
  line(c,pen,0,pen,H,ACTIVE,2.4)
  rect(c,pen-6.2,704,12.4,12.4,WHITE)
  rect(c,pen-6.2,704,12.4,12.4,ACTIVE,0,1.9)
 if t>=496:
  k=MAIN.offset(-1142*(1-b))
  with at_spread(c,t):path(c,k.trace(),alpha(ACTIVE,1-fade(t,511,528)),2.8)
def headline(c,t):
 if t<425:return
 # The live button gives way to a single sentence on the same baseline.
 parts=cloud('clip',('Clip','a photo','to the curve.'),t,
             (425,431,437),(11,12,12),early=6,shift=14)
 with at(c,CX,upper(t)*.5+7,1,0,CX,CY):
  for i,v in enumerate(parts):
   out=lead(t,543+i*3,554+i*3,.74)
   if out>=1 or v.phase<=0:continue
   pos=1-v.phase
   lum=LIME if i==0 else MILK
   if i==2:lum=tint(MILK,LIME,.82*fade(t,496,517))
   more(c,v.ink,alpha(lum,v.phase**.48),v.dx+18*pos+out*60,
        92*pos-out*186,1-.06*pos,blur=4*pos+3*out)

def draw_view(c,t):
 if t<402:
  intake(c,t)
 else:
  c.clear(MILK)
  with at_spread(c,t):
   k=chosen(t)
   path(c,k.clipping(outer=3120),LIME)
 if 390<t<454:
  with at_spread(c,t):
   k=chosen(t)
   y=1080*(1-lead(t,390,409,.67))
   a=fade(t,390,397)*(1-fade(t,435,454))
   e=lead(t,399,420,.38)
   handles(c,k,2 if y<604 else None,e,1.5,a,start=y)
   if 0<y<1080:circle(c,k.x(y),y,7.5,ACTIVE)
 if t>448:masks(c,t)
 if t>=416:
  rect(c,0,-1,W,upper(t)+1,BLACK)
 if t>=419:layers(c,t)
 if t<444:
  y=shoulder(t)
  studio_bar(c,'Vector',y,t<397.56,fade(t,382,391))
  if t<397.56:inlet.vector_transfer(c,t,y)
 if t>=425:headline(c,t)
def show(c,t,alt=False):
 if t<=377:inlet.show(c,t,alt)
 else:draw_view(c,t)
