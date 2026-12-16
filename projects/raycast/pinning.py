"""Two fixed ends, one repeat. Program and play back the width constraint."""
from controls import *
from character import *
from opening import ANCHOR,FLOOR,Z,BACK,sentence,enter
from typeplay import word,layout,baseline
from tennis import ball

BEGIN=220
MATERIAL=420
VECTOR=503
GROW=540
WIDE=1584
SPACING=48
TRAVEL=(WIDE-840)/2
RETREAT=TRAVEL/Z
WPIN=27
def stride(t,a,b):
 t=u(t,a,b)
 return key(t,(0,0),(.175,.082,1.04),(.58,.688,1.32),(.855,.965,.48),(1.,1))
def spacing(t):
 return key(t,(434,64),(440.5,56,-1.84),(449,48))
def band_amount(t):
 # Three hand-drawn front bands. The sample nearest the empty panel
 # generates two more fitted courses as well as future width changes.
 return 3+snapin(t,359,375,.013,.82)+snapin(t,371,388,.012,.82)+19*quick(t,530,593)
def knit_stage(t):
 return Knit(gap=spacing(t),seed=t*.083,count=band_amount(t)+2*quick(t,435,452)+10*quick(t,596,634))
def shifts(t):
 # Stagger the feet so the eye can follow one pin and then the other.
 return stride(t,581,646),stride(t,543,607)
def width(t):
 left,right=shifts(t)
 return XL-left*TRAVEL,XR+right*TRAVEL
def body_act(t):
 l,r=shifts(t)
 width0=BACK+RETREAT*(l+r)
 if t<248:
  g0,e0=enter(t)
  g=g0
 else:
  g=None
 near=key(t,(241,0),(270,0),(291,30),(321,0),(532,0),(539,25),(548,0),(658,0),(673,34),(695,0))
 breathe=.77*hz(t,1.23)
 lean=key(t,(226,0),(266,1),(285,-3),(301,2),(331,0),(530,0),(539,-4),(548,0))
 root=rest(width0,breathe,crouch=.31*flick(t,269,5)+.22*flick(t,328,5)+.46*flick(t,538,6)+.24*flick(t,610,4),
        lean=lean,lift=near).move(-l*RETREAT)
 if 537<t<658:
  active=reflow(BACK,-RETREAT,RETREAT,l,r)
  # During the short overlap with the standing expression, the wrist
  # remains planted in artwork coordinates. Only the shoulder follows
  # the growing interval. Move the final hocks to their exact foothold.
  def plant(shoulder,offset):
   return replace(shoulder,near=shoulder.near.move(offset),far=shoulder.far.move(offset))
  if t<551:root=replace(root,chest=plant(root.chest,-RETREAT*r))
  if t>644:root=replace(root,pelvis=plant(root.pelvis,RETREAT*(l-1)))
  root=root.ease(active,on(t,537,551,644,655))
 if g is not None:g=g.ease(root,smooth(t,232,248))
 else:g=root
 w=on(t,530,571,639,667)
 q=Acting(
   pitch=key(t,(221,-10),(252,-11),(276,2),(304,-7),(334,-5),(377,11),(403,7),
          (505,9),(532,-12),(551,-9),(604,0),(617,-4),(643,-.5),(661,-6),(686,-14),(729,-6)),
   gaze_y=key(t,(225,-.27),(252,-.33),(264,.5),(290,-.61),(334,-.43),(362,.86),(516,.69),
           (538,-.58),(561,.06),(617,-.23),(651,-.06),(675,-.85),(714,-.46)),
   gaze=key(t,(226,.48),(246,.86),(270,-.36),(286,-.8),(319,.25),(339,.9),(367,-.47),
          (515,-.32),(536,1),(607,1),(632,-.58),(661,-.15),(693,.63)),
   head_y=key(t,(226,0),(279,4),(294,-1),(347,0),(395,7),(524,3),(543,-4),(618,4),(661,-1)),
   lid=eye(t,263,338,513,612,697),
   alert=.19+.42*flick(t,279,9)+.6*flick(t,375,9)+.54*flick(t,538,8)+.39*flick(t,674,9),
   tongue=.64+.13*hz(t,2)-.54*on(t,261,283,310,337)-.62*on(t,360,382,515,542)+.07*w,
   tail=(.44+.36*w)*hz(t,3.12,.18),curl=.61*hz(t,3.12,-.07),tip=.14*hz(t,1.72),
   ear=.14*hz(t,1.89)+.23*flick(t,264,5)+.27*flick(t,339,6)+.27*flick(t,611,5),
   bell=.22*hz(t,1.48)+.31*flick(t,261,7),pant=.2*hz(t,2.7),breeze=.14*w)
 if t<246:
  u0=smooth(t,232,246)
  a=e0.__dict__;b=q.__dict__
  q=Acting(**{k:lerp(a[k],b[k],u0)if k!='scarf_color' else b[k]for k in a})
 return g,q

def division(c,x1,x2,v,name,icon,mark=0):
 if v<.001:return
 x=lerp(x1,x2,snapin(v,0,1,.028,.75))
 # End constraints display above and below the artwork. Inside the
 # illustration we minimize the line to keep the figure visible.
 y=PIN_TOP;bottom=PIN_BASE
 for k in range(ceil((bottom-y)/18)):
  a=y+18*k
  line(c,x,a,x,min(bottom,a+8),2.1,SELECT,.57*v)
 dot(c,x,y,8*v,SELECT)
 dot(c,x,bottom,8*v,SELECT)
 dot(c,x,y,4.5*v,WHITE)
 dot(c,x,bottom,4.5*v,WHITE)
 rod_label(c,(x1+x2)/2,260,name,icon,open=quick(v,.22,1))
 if mark>0:
  for a in (y,bottom):
   dot(c,x,a,8+mark*12,SELECT,.31*mark,2.3)
def pane(c,x1,x2,repeat):
 # The same two-part bracket contains hard terminals and the repeat field.
 if repeat<=0:return
 fill=repeat
 r=lerp(2,8,repeat)
 line(c,x1,PIN_TOP,x2,PIN_TOP,3,SELECT,.7*repeat)
 mid=(x1+x2)/2
 rod_label(c,mid,260,'Repeat','repeat',open=repeat)
 # Registration dots pulse along the rail each time a tile is born.
 return mid

def selected_band(c,t,g,cloth):
 v=on(t,358,382,510,533)
 if v<=0:return
 points=stripes(g,cloth)
 for j,(x,y) in enumerate(points):
  x=ANCHOR+Z*x
  y=FLOOR+Z*y
  delay=369+abs(j-2)*5+(1 if j<2 else 0)*2
  q=quick(t,delay,delay+14)*v
  if q<=0:continue
  # The leading sample sets the interval for the row of bands.
  d=7.1 if j!=2 else 9.7
  yy=lerp(y-101,PIN_TOP,q)
  if yy>PIN_TOP+3:
   line(c,x,yy,x,y-94,1.6,SELECT,q*.62)
  dot(c,x,yy,d*q,SELECT)
  if j==2:dot(c,x,yy,d*q*.56,WHITE)
  if j==2:
   bx=cloth.gap*.5*Z
   for a in (-1,1):
    for b in (-1,1):
     xx=x+bx*a
     edge=y+89*b
     line(c,xx,edge,xx-a*19*q,edge,2.8,SELECT,v)
     line(c,xx,edge,xx,edge-b*19*q,2.8,SELECT,v)

def studio(c,t,bright=False,solid=0,isolated=False):
 l,r=shifts(t)
 xl,xr=width(t)
 y=PIN_TOP
 bottom=PIN_BASE
 hold=quick(t,224,241)
 bar=snapin(t,225,253,.035,.76)
 enterbar=lerp(-75,68,snapin(t,221,248,.026,.81))
 pin=quick(t,263,279)
 repeat=quick(t,348,366)
 setup=quick(t,231,256)
 stage=1-quick(t,652,686)
 labels=(1-quick(t,651,675))
 if t<232:
  sentence(c,t)
 else:
  if not isolated:rr(c,0,0,W,H,0,CREAM)
  g,q=body_act(t)
  cloth=knit_stage(t)
  bracket(c,xl,xr,y,bottom,quick(t,208,239),stage)
  grip(c,xl,y,bottom,opacity=stage,selected=pin)
  grip(c,xr,y,bottom,opacity=stage,selected=1-.6*on(t,231,246,258,271))
  # Tie the two inner constraints to the actual cuffs.
  xa=ANCHOR+Z*20-TRAVEL*l
  xb=ANCHOR+Z*(BACK-26)+TRAVEL*r
  division(c,xl,xa,quick(t,275,302)*labels,'Pinned','anchor',bell(t,299,4))
  division(c,xr,xb,quick(t,298,330)*labels,'Pinned','anchor',bell(t,325,4))
  pane(c,xa,xb,repeat*labels)
  if not isolated:actor(c,ANCHOR,FLOOR,Z,g,q,cloth)
  selected_band(c,t,g,cloth)
  measure(c,xl,xr,812,setup*labels)
 if t>=220 and not isolated:
  with move(c,0,enterbar-68):toolkit(c,68,solid=solid)
  fold=on(t,390,412,512,536)
  lift=quick(t,403,420)*(1-quick(t,503,522))
  if fold>0:focus_card(c,fold,lift,CY,spacing(t))
  else:dock(c,lerp(1160,CY,bar),pin*(1-.82*repeat),repeat,spacing(t),bright=bright)

if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'study'
 if arg=='study':
  s,c=dest(1540,868,CARBON)
  choices=[(279,False,1),(337,True,0),(402,False,0),(650,True,1)]
  for i,(t,b,a) in enumerate(choices):
   with move(c,2+i%2*770,2+i//2*434,.399),cropped(c,0,0,W,H):
    studio(c,t,b,a)
 else:
  s,c=dest(W,H,CREAM)
  studio(c,float(arg),len(sys.argv)>2)
 write_snapshot(s,D/f'proof/pin-{arg}.png')
