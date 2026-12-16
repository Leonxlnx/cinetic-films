"""The shared paint operation, dress rehearsal and output selector.

Three roles for a single chosen color. The bar is the same editor control
after the ball has docked. A graphic excursion follows a pair of existing
sweater seams, then recedes into the actual linked edit.
"""
from relay import *
from controls import button,RULE,TOOL
from sweater import space,axis,stripes,shade

OPEN=1572
SWITCH=1620
RESET=1800
PACK=1693
TRIM=1900
DONE=1980
TRIP={AVATAR:1609,SQUARE:1619,STORY:1631}
# The longer run of yarn in the banner has farther to travel. The profile
# picks up the last action with its collar, ball and a small head turn.
RESTORE={STORY:(1800,1814),SQUARE:(1810,1825),WIDE:(1820,1846),AVATAR:(1841,1856)}
FLY={AVATAR:15,SQUARE:0,STORY:8,WIDE:0}
CLOUD=0xfffcf6
# One middle gutter keeps a portrait and the others optically connected.
# A 3:1 banner sits above two equal squares, one trimmed to a circle.
GROUP_H=712
SPACER=44
BANNER=(GROUP_H-.5*SPACER)*6/5
SMALL=(BANNER-SPACER)/2
TALL=GROUP_H*9/16
GROUP_X=.5*(W-TALL-SPACER-BANNER)
GROUP_Y=516-.5*GROUP_H
BASE_X=GROUP_X+TALL+SPACER
ROW=GROUP_Y+BANNER/3+SPACER
OUTPUT={
 STORY:Rect(GROUP_X,GROUP_Y,TALL,GROUP_H),
 WIDE:Rect(BASE_X,GROUP_Y,BANNER,BANNER/3),
 SQUARE:Rect(BASE_X,ROW,SMALL,SMALL),
 AVATAR:Rect(BASE_X+SMALL+SPACER,ROW,SMALL,SMALL,SMALL/2),
}

def shade_curve(t,q):
 at=TRIP.get(q,1570)
 if t<1770:
  p=quick(t,at+11,at+42)
  return p,p
 first,last=RESTORE[q]
 span=last-first
 run=key(t,(first,0),(first+.24*span,.164,1.30/span),
        (last-.24*span,.836,1.30/span),(last,1))
 return 1-run,1-quick(t,last-6,last+3)

def dressing(t,q,ink=Cobalt):
 # Cobalt picks up from the shoulder. Poppy returns along the actual
 # ribs toward the collar. Both keep the same centers at rest.
 p,accent=shade_curve(t,q)
 if t<=1770:
  a=Poppy.cloth;b=ink.cloth;wave=p
 else:a=ink.cloth;b=Poppy.cloth;wave=1-p
 stitch=Knit(yarn=a,gap=48,second=b,wave=wave,seed=t*.083,flip=t>1770)
 collar=tint(Poppy.collar,ink.collar,accent)
 flower=tint(q.field.petal,ink.field,accent)
 toy=tint(Poppy.chip,ink.chip,accent)
 return stitch,collar,flower,toy

# Export tug. Keep each complete drawing at its actual size. The first
# version opens diagonally opposite pairs, the other favors the banner.
TUGS=(
 {STORY:(-134,-14,-2),SQUARE:(-52,14,-1),WIDE:(74,-24,0),AVATAR:(136,14,2)},
 {STORY:(-128,-18,0),SQUARE:(81,14,-1),WIDE:(-67,-21,-2),AVATAR:(139,12,2)},
)
def export_slot(t,q,version=0):
 b=OUTPUT[q]
 if t<1920 or t>=1999:return b
 x,y,delay=TUGS[version][q]
 v=key(t-delay,(1926,0),(1940,.06,.021),(1955,.72,.055),(1962,1),
       (1968,.49,-.166),(1974,0,-.021),(1977,-.045),(1985,.009),(1992,0))
 return replace(b,x=b.x+x*v,y=b.y+y*v)

def slot_motion(t,q):
 if t>=1918:return export_slot(t,q)
 target=OUTPUT[q]
 if q==WIDE:return target
 src=STAGE[q]
 d={STORY:0,SQUARE:7,AVATAR:13}[q]
 v=smooth(t,PACK+d,PACK+65+d)
 xx,yy,ww,hh,rr=tween(src.parts(),target.parts(),v)
 hop=arc(t,PACK+d,PACK+65+d)
 if q==SQUARE:yy+=23*hop
 if q==AVATAR:yy+=33*hop
 return Rect(xx,yy,ww,hh,rr)
def easel_pose(t,q,slot):
 if q==WIDE:
  g,e=art.outfit(q,t)
  x,y,z=slot.place(q,art.position(q,g))
 else:x,y,z,g,e=place(q,t,slot)
 arrive=on(t,1864,1889,1931,1972)
 smile=bell(t,1974+SHAPE_INDEX[q]*4.5,8)
 if 1780<t<1878:
  start,end=RESTORE[q]
  air=on(t,1780,1797,1861,1878)
  cuff=flick(t,start+2.5,4.9)*air
  tug=flick(t,end-.4,4.4)*air
  listen=flick(t,end+3.2,6.1)*air
  e=replace(e,tail=e.tail+.65*cuff,scarf=e.scarf+.74*tug,
       ear=e.ear+.52*listen,alert=e.alert+.25*tug,
       pitch=e.pitch-3.1*tug,head_y=e.head_y-4.9*tug,
       bell=e.bell+.46*listen,breeze=e.breeze+.61*tug)
 if q==AVATAR:
  e=replace(e,alert=e.alert+.26*smile,gaze_y=lerp(e.gaze_y,-.98,arrive),
       gaze=lerp(e.gaze,.28,arrive),pitch=e.pitch-3*arrive-2*smile,
       lid=max(e.lid,eye(t,1882,1991)))
 elif q==WIDE:
  e=replace(e,pitch=e.pitch-9*arrive,gaze_y=e.gaze_y-.4*arrive,lid=max(e.lid,eye(t,1862,1980)))
 else:
  e=replace(e,alert=e.alert+.21*smile,pitch=e.pitch-5*arrive,gaze_y=e.gaze_y-.19*arrive,
            lid=max(e.lid,eye(t,1891+4*SHAPE_INDEX[q])))
 return x,y,z,g,e
SHAPE_INDEX={q:i for i,q in enumerate((STORY,SQUARE,WIDE,AVATAR))}

def toys(q,slot,t,act):
 if q==AVATAR:
  pos=bp.badge_ball(t,slot)
 else:
  x,y,z,g,e=act
  a,b=nose(g,e)
  pos=x+(a+7)*z,y+(b-98-8*hz(t,.94))*z,38*z
 xx,yy,r=pos
 f=quick(t,OPEN+FLY[q],1592+FLY[q])
 f2=arc(t,OPEN+FLY[q],1598+FLY[q])
 return xx-9*(1-f),yy-26*f2,r*f
# Four repeat intervals at the 48 px setting. The two cream stripes
# continue onto the angled diameter of the actual tennis seam. Its
# waist is 0.32 radius from the axis on the equatorial cross section.
SKEW=atan2(22.5,75.5)
METER=4*48
GAP=METER*cos(SKEW)
DEPTH=sqrt(1-.32**2)
PALE_WIDTH=math.atan(.275*.32/DEPTH)
BALL_RADIUS=GAP/(2*.32*cos(PALE_WIDTH))
def balloon(c,q,slot,t,act,k,style=1):
 if q==WIDE:return
 x,y,r=toys(q,slot,t,act)
 v=0
 yaw=.02*t
 pitch=.038
 hem=.051
 if style and q==AVATAR:
  d=TRIP[q]
  if style in (3,4):d=1615
  up=quick(t,d,d+23)
  down=leave(t,d+(35 if style in (3,4) else 27),d+52)
  v=up-down
  # The incoming seam opens the illustration. It closes to the same
  # tennis ball and the same contact mark, now with the edited paint.
  radius=BALL_RADIUS if style==3 else slot.w*(.539 if style==4 else .502)
  x,y,r=tween((x,y,r),(slot.cx,slot.cy,radius),v)
  # A half-turn symmetry of the two arcs lets the seam take a shorter
  # route. It returns to its natural spin before opening the fourth SVG.
  if style==3:
   angle=(900+degrees(SKEW)-.52*t)*v
   yaw=lerp(yaw,5*tau,v)
   pitch=lerp(.038,0,v)
   hem=lerp(.051,PALE_WIDTH,v)
  else:
   angle=180*(up+down) if t<d+52 else 0
   pitch=.038+.17*v
 else:angle=0
 if r>.14:
  with cropped(c,*slot.parts()):
   ball(c,x,y,r,k,spin=(t*.52 if q==AVATAR else t*1.43)+angle,
        tumble=yaw,pitch=pitch,seam_width=hem)

def strip_mask(c,t,q,slot,act,ink=Cobalt,style=1):
 if not style or q not in (STORY,SQUARE):return
 if style in (3,4):
  relay_weave(c,t,q,slot,act,ink,style==3)
  return
 d=TRIP[q]
 dt=t-d
 if dt<=0 or dt>56:return
 x,y,z,g,_=act
 seam=stripes(g,Knit(gap=48))
 p=seam[len(seam)//2]
 cx=x+p[0]*z
 cy=y+p[1]*z
 # The three bands are extrusions following actual cloth coordinates.
 # Neither the dog nor the card scales to make this graphic wipe.
 extent=hypot(slot.w,slot.h)
 gap0=48*z
 major=extent*.392
 apex=quick(dt,0,24)-leave(dt,31,56)
 turn=lerp(g.angle,16.,apex)
 gap=lerp(gap0,major,apex)
 with cropped(c,*slot.parts()),move(c,lerp(cx,slot.cx,apex),lerp(cy,slot.cy,apex),1,turn):
  for i in range(-1,2):
   n=1-i
   delay=n*3.1
   top=quick(dt,delay,delay+20)-leave(dt,25+delay,48+delay)
   base=quick(dt,delay+2,delay+21)-leave(dt,24+delay,46+delay)
   k=min(1.,max(0.,top,base))
   if k<.001:continue
   mid=i*gap
   band=(.08+.96*smooth(k,.0,.55))*gap
   a=-gap0*.7-top*extent*.64
   b=gap0*.7+base*extent*.62
   # Deliberately broad fields with round leading terminals. A narrow
   # softer band marks the leading and trailing edges of the active yarn.
   r=min(band*.16,27)
   o=smooth(k,.0,.12)
   rr(c,mid-band*.5,a,band,b-a,r,ink.cloth.base,o)
   w=band*.269
   inset=12*(1-k)+2
   wa=a+inset+14*(1-k)*max(0,i)
   wb=b-inset-8*(1-k)*max(0,-i)
   rr(c,mid-w*.5,wa,w,wb-wa,min(18,.22*w),ink.cloth.stripe,o)
   if style==2:
    rr(c,mid+w*.65,wa,w*.17,wb-wa,4,ink.cloth.accent,o)
def relay_weave(c,t,q,slot,act,ink,registered=True):
 # At full reach the two posters share exactly one stripe grid. Their
 # independently drawn sweaters supply the five and seven actual lines.
 if not 1611<t<1678:return
 x,y,z,g,_=act
 pts=stripes(g,Knit(gap=48))
 center=pts[len(pts)//2]
 cx=x+z*center[0]
 cy=y+z*center[1]
 d=0 if q==SQUARE else 6
 sig=quick(t,1623+d,1639+d)-leave(t,1648+d,1665+d)
 oblique=degrees(SKEW)
 if registered:
  target=STAGE[AVATAR].cx-(3.5 if q==SQUARE else 6.5)*METER
 else:target=914 if q==SQUARE else 305
 gap=lerp(48*z,GAP if registered else 203*cos(SKEW),sig)
 turn=lerp(g.angle,oblique,sig)
 with cropped(c,*slot.parts()),move(c,lerp(cx,target,sig),lerp(cy,516,sig),1,turn):
  for j,pt in enumerate(pts):
   n=j-len(pts)//2
   delay=1.27*j
   # Each band lengthens out of its own center while its two adjacent
   # edges already form the next band. Only their ends appear rounded.
   up=quick(t,1615+d+delay,1634+d+delay)
   off=leave(t,1647+d+delay,1665+d+delay)
   w=up-off
   if w<=.0001:continue
   mid=-n*gap
   tall=quick(t,1618+d+delay,1635+d+delay)-leave(t,1648+d+delay,1661+d+delay)
   shoulder=quick(t,1617+d+delay,1636+d+delay)-leave(t,1649+d+delay,1663+d+delay)
   # Front band pitch is kept above one visible pixel for antialiasing.
   width=gap*(1.015-.42*(1-w)**5)
   edge=min(.13*width,20)
   top=-z*60*sat(w*4)-551*shoulder
   low=z*61*sat(w*4)+555*tall
   o=smooth(w,.0,.35)
   rr(c,mid-width*.5,top,width,low-top,edge,ink.cloth.base,o)
   s=.275*gap
   rr(c,mid-.5*s,top+4,s,low-top-8,min(10,s*.43),ink.cloth.stripe,o)
def assembly(c,q,t,slot,ink=Cobalt,style=1):
 cloth,neck,flowers,orb=dressing(t,q,ink)
 act=easel_pose(t,q,slot)
 view(c,q,t,slot,cloth=cloth,neck=neck,petal=flowers,orb=orb if q==WIDE else None,
      actor_pose=act,relay_text=False)
 if q==AVATAR and style:
  at=TRIP[q]
  orb=tint(FLAME,ink.chip,quick(t,at,at+8))if t<1671 else orb
 balloon(c,q,slot,t,act,orb,style)
 strip_mask(c,t,q,slot,act,ink,style)
def stages(c,t,ink=Cobalt,style=1,slot_fn=slot_motion):
 # Place the long output into the real negative space left by the two
 # square-shaped outputs. The reveal starts before they reach their marks.
 b=slot_fn(t,WIDE)
 if t>1714:
  lo=min(slot_fn(t,SQUARE).y,slot_fn(t,AVATAR).y)-18
  v=quick(t,1714,1764)
  h=min(b.h*v,max(0,lo-b.y))
  if h>=b.h:
   assembly(c,WIDE,t,b,ink,style)
  elif h>0:
   with cropped(c,b.x,b.y,b.w,h):assembly(c,WIDE,t,b,ink,style)
 for q in (STORY,SQUARE,AVATAR):
  assembly(c,q,t,slot_fn(t,q),ink,style)

def draw_choices(c,t,ink=Cobalt,style=1):
 i=FAN.index(ink)
 v=quick(t,1597,1620)*(1-quick(t,1785,1801))
 # The label answers to the linked pigment rather than each intermediate
 # chip passed by the white selection ring.
 name=ink.name if 1617<=t<1799 else Poppy.name
 if 1606<=t<=1619:name=Poppy.name,ink.name,smooth(t,1606,1619)
 if 1790<=t<=1802:name=ink.name,Poppy.name,smooth(t,1790,1802)
 choose(c,t,DOCK_Y,i*v,name,arc_height=11*4*v*(1-v))
def spotlight(c,t):
 open_export=quick(t,1876,1901)
 close=quick(t,1980,2004)
 toolkit(c,68,export=open_export*(1-close),solid=0)
def export_guts(c,t,y):
 v=quick(t,1974,1983)
 press=on(t,1963,1973,1977,1986)
 x=1047
 # The delivery UI retains the chosen vector format. One local check
 # replaces the export icon, leaving all four actual outputs visible.
 ui(c,'SVG',773,y,30,WHITE,w=565)
 emblem(c,'drop',839,y+1,23,WHITE)
 ink=tint(CARBON,WHITE,v)
 if v<.998:
  w=311-6*press
  h=75-3*press
  rr(c,x-w/2,y-h/2,w,h,17,tint(WHITE,0xd7e6ff,press),1-v)
 if v<.5:
  emblem(c,'export',940,y-.6+press,32,ink)
  ui(c,'Export 4 sizes',1073,y,29,ink,w=560)
 else:
  line(c,878,y-19,878,y+19,1.5,WHITE,.26)
  r=15*(.84+.16*quick(t,1979,1989))
  dot(c,930,y,r,0xace2b2)
  k=quick(t,1978,1990)
  if k>0:
   m=sat(k*3.1)
   line(c,923,y,923+5*m,y+5*m,2.4,CARBON)
   if m>.999:line(c,928,y+5,928+9*sat((k-.32)/.68),y+5-10*sat((k-.32)/.68),2.4,CARBON)
  ui(c,'4 files saved',1068,y,29,WHITE,w=555)
def export_bar(c,t):
 f=quick(t,1876,1915)
 y=DOCK_Y
 w=lerp(1092,548,f)
 toolface(c,960,y,w,108)
 with cropped(c,960-.5*w+5,y-49,w-10,98,21):
  if t<1904:
   choose(c,t,y-115*quick(t,1876,1904),0,Poppy.name,with_face=False)
  if t>1884:export_guts(c,t,y+111*(1-quick(t,1884,1915)))

def scene(c,t,ink=Cobalt,style=3):
 rr(c,0,0,W,H,0,bp.BACKGROUND)
 stages(c,t,ink,style)
 spotlight(c,t)
 if t<1876:draw_choices(c,t,ink,style)
 else:export_bar(c,t)

if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'study'
 if arg in ('study','motion','packs','rhythm'):
  if arg=='study':variants=((Cobalt,1,1690),(Lavender,1,1690),(Moss,1,1690),(Mango,1,1690))
  elif arg=='motion':variants=((Cobalt,1,1625),(Cobalt,1,1641),(Cobalt,2,1655),(Cobalt,0,1641))
  elif arg=='rhythm':variants=((Cobalt,3,1627),(Cobalt,3,1645),(Cobalt,3,1659),(Cobalt,1,1778))
  else:variants=((Cobalt,1,1676),(Cobalt,1,1738),(Cobalt,1,1775),(Cobalt,1,1859))
  s,c=dest(1539,869,PEN)
  for i,(k,l,t)in enumerate(variants):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):scene(c,t,k,l)
 else:
  s,c=dest(W,H,CREAM)
  scene(c,float(arg),Cobalt,int(sys.argv[2])if len(sys.argv)>2 else 3)
 write_snapshot(s,D/f'proof/ink-{arg}.png')
