"""Measured surfaces for the pin and the lightness roller."""
from collapse import *
SLIDER_X=163
SLIDER_W=1594
BASE=615
FIX_X=lambda val:SLIDER_X+SLIDER_W*station(val)
PINX=FIX_X(PINK)
STOPX=PINX-SLIDER_W*at_ratio(4.5)
def capsule(p,t,r):
 # Interpolating a rounded lozenge to a square with two opposing arched corners.
 l,y,x,b=bounds(p)
 c=sk.Path()
 h=min((x-l)/2,(b-y)/2,r)
 k=h*(1-t)
 c.moveTo(l,y+h).cubicTo(l,y+(1-K)*h,l+(1-K)*h,y,l+h,y)
 c.lineTo(x-k,y).cubicTo(x-k*(1-K),y,x,y+k*(1-K),x,y+k)
 c.lineTo(x,b-h).cubicTo(x,b-(1-K)*h,x-(1-K)*h,b,x-h,b)
 c.lineTo(l+k,b).cubicTo(l+k*(1-K),b,l,b-k*(1-K),l,b-k)
 return c.close()
def opencolor(f,d=0):
 u=move(f,867+d,899+d,1.71)
 v=move(f,866.1+d,896+d,1.59)
 x=blend(PINX,987,u)
 y=blend(BASE,540,v)
 halfw=blend(33,1350,u)
 halfh=blend(50,880,v)
 p=box(x-halfw,y-halfh,x+halfw,y+halfh)
 return capsule(p,s(f,867+d,882+d),blend(13,587,v))
def swatch_row(c,f,dy=0):
 p=move(f,928,950,1.58)
 pulse=hump(f,929,949)
 q=1-move(f,952,969)
 if q<.001:return
 with local(c,960,674+dy):
  length=move(f,898,928,1.35)
  line(c,410-861*q*length,112,410,112,TEXT,2.4,.43*q*length)
  with clip(c,(243-736*q,-60,243,60)):
   icon(c,'base',-421,0,DARK,52)
   inline(c,'Background',52,-360,0,DARK,496,-.021,0)
   inline(c,web(PINK),52,-27,0,DARK,441,-.017,0,num=True)
def chosen_pin(c,f,dy=0):
 p=move(f,928,950,1.58)
 pulse=hump(f,929,949)
 u=move(f,951,988,1.57)
 v=move(f,955,988,1.55)
 x=blend(1286,PINX,u)
 y=blend(675,615,u)-39*hump(f,912,940)+11*pulse-88*hump(f,952,985)
 dx=blend(76,33,v)
 h=blend(76,50,v)
 z=blend(86,34,v)
 radius=blend(34,13,v)
 # The same pin and color from activation to the working marker. The back
 # turns over only once the luminance of the rose is past the dark branch.
 with local(c,x,y+dy,1-.10*pulse):
  if v>0:
   block(c,-dx-11,-h-11,dx+11,h+11,TEXT,radius+8,.14*v)
   block(c,-dx-9,-h-9,dx+9,h+9,BLANC,radius+7,v)
  block(c,-dx,-h,dx,h,change(BLUSH,DARK,p),radius)
  block(c,-dx,-h,dx,h,DARK,radius,.35*(1-p),2.6)
  icon(c,'pin',0,-1,PINK if p>.43 else DARK,z,change=p)
  if v>0:
   with clip(c,(-dx-2,h+2-(2*h+4)*v,dx+3,h+3)):
    block(c,-dx,-h,dx,h,PINK,radius)
    block(c,-dx,-h,dx,h,TEXT,radius,.1,1.65)
    icon(c,'pin',0,0,TEXT,z,change=1)
def instrument(f):
 u=move(f,957,988,1.56)
 x0=1286+158.42*u
 y0=blend(1255,402,u)
 h=331+340*u
 half=128+2220*u
 return arch(x0,y0,2*half,1570,h)
def keep(c,f):
 g=display(P7,192,450,-.023)
 if f<895:
  ruler(c,min(f,869))
  # Retain the real rim thickness of the fast-growing selected chip.
  # No oversized dark border when the shape is moving at its fastest.
  p=opencolor(f)
  colorpath(c,p,BERRY,.16,23)
  colorpath(c,p,BLANC,1,18)
  colorpath(c,p,BERRY,.36,3.8)
 p=opencolor(f)
 def chosen():
  canvas(c,PINK)
  y1=blend(468,269,move(f,951,988))
  z=blend(1.,.823,move(f,951,988))
  x1=blend(1451,960,move(f,873,894,1.35))
  with local(c,x1,y1,z):
   g.sequence(c,f,0,0,DARK,['Keep','your','pink.'],[875,881,887],dur=12,lead=4,dist=-21,mode='close')
  arr=move(f,887,917,1.32)
  # The button and code rise through a slot rather than fading over the copy.
  if arr>0:
   with clip(c,(458,547,1450,803)):
    swatch_row(c,f,250*(1-arr))
 if f<=895:
  with clip(c,p):chosen()
 else:chosen()
 if f>=957:
  u=move(f,957,988,1.65)
  # Turn the underside of the rose sheet back into the measurement rail.
  ground=instrument(f)
  with clip(c,ground):
   canvas(c,SURFACE)
   # The calibrated rule appears before its detail row and travels with
   # the crown of the negative arch instead of showing the bottom first.
   with local(c,0,853*(1-move(f,957,988,1.56))):roller(c,f,fixed=False)
 if f>889:
  with clip(c,(1103,808*(1-s(f,889,915)),1661,808)):
   chosen_pin(c,f,266*(1-move(f,889,915,1.44)))

@lru_cache(maxsize=16384)
def from_meter(a):
 colors,places=gauge_inks()
 i=next((k for k,q in enumerate(places) if q>=a),len(places)-1)
 if i==0:return colors[0]
 if places[i]==a:return colors[i]
 return change(colors[i-1],colors[i],(a-places[i-1])/(places[i]-places[i-1]))
def tune(f):
 # The lighter text crosses the chosen pink, then moves below its luminance.
 # Sample the previewed ramp rather than measuring fictitious linear distances.
 u=move(f,1007,1097,1.48)
 if u>=1:return FIXED
 if u<=0:return LOST
 z=blend(station(LIGHT),station(FIXED.ink),u)
 return Pair(from_meter(z),PINK)
def meter_band(c,f,x,y,w,h,top=1):
 chart_bar(c,x,y,w,h)
 ticks=72
 for i in range(ticks+1):
  u=i/ticks
  ll=x+u*w
  height=(23 if i%6==0 else (16 if i%3==0 else 9))
  line(c,ll,y+h*.5+14,ll,y+h*.5+14+height,TEXT,1.55 if i%3 else 2,.48)
def foot(c,pair,y=868):
 # Two editable fields and the ratio. Fixed widths keep italic-looking decimal
 # shifts out of the picture as quantization changes the value.
 line(c,163,y-98,1757,y-98,EDGE,1.7)
 for i,(l,text,v) in enumerate([(163,'Text',pair.ink),(1191,'Background',pair.field)]):
  anchor_icon(c,l+34,y,v)
  inline(c,text,43,l+99,y,TEXT,486,-.016,0)
  inline(c,web(v),43,l+(482 if i==0 else 566),y,TEXT,454,-.011,1,num=True)
 readout(c,960,y,pair,1.31)
def roller(c,f,fixed=True):
 pair=tune(floor(f+.5))
 x,y,w,h=SLIDER_X,BASE,SLIDER_W,128
 bg=PINX
 ink=FIX_X(tune(f).ink)
 low=STOPX
 peak=y-h*.5-65
 meter_band(c,f,x,y,w,h)
 sep=(bg+low)/2
 guide=sk.Path().moveTo(low,y-h/2+3)
 guide.lineTo(low,peak+14).quadTo(low,peak,low+14,peak).lineTo(bg-14,peak)
 guide.quadTo(bg,peak,bg,peak+14).lineTo(bg,y-h*.5)
 colorpath(c,guide,TEXT,1,2.68)
 line(c,low,y-h*.5+1,low,y+h*.5-1,BOOK,3.8,.83)
 target_badge(c,sep,peak,'4.5:1')
 a=1-s(f,1074,1103)
 block(c,low-42,y-h*.5-8,low+42,y+h*.5+8,BOOK,18,.18*a)
 block(c,low-42,y-h*.5-8,low+42,y+h*.5+8,BOOK,18,.93*a,2.5)
 foot(c,pair)
 # The two handles temporarily occupy separate rows at their crossing.
 offset=1-s(abs(ink-bg),44,176)
 lag=136*offset
 if lag>0:
  line(c,ink,y,ink,y-lag,TEXT,3.5,.57)
  disk(c,ink,y,7.5,TEXT)
 if fixed:markstop(c,bg,y,act=1)
 markstop(c,ink,y-lag,'ink',pair.ink,size=1+.044*hump(f,1086,1106))
def ink_via_pink(f):
 # Use the actual ink in pink. Match all three outlines by scale and
 # baseline on the cut, then open the space needed for the new verb.
 before=display(P7,192,450,-.023).piece('ink')
 after=display(P8,140,450,-.023).piece('ink')
 a,b=before.anchor()
 x,y=after.anchor()
 t=move(f,988,1008,1.49)
 z=blend((192*.823)/140,1.,t)
 cx=blend(960+a*.823,984+x,t)
 cy=blend(269+b*.823,264+y,t)
 return cx-x*z,cy-y*z,z
def carrier(f):
 # This lozenge carries the exact changing ink sample over the word.
 g=display(P8,140,450,-.023)
 p=g.piece('ink')
 l,t,r,b=p.ink
 ox,y,z=ink_via_pink(f)
 x=ox+(l+r)*z/2
 rx=blend(4.,(r-l)*z/2+58,openup(f,990,1016))
 ry=blend(5.,108,openup(f,989,1015))
 return surround(x,y,rx*2,ry*2,0)
def paintroller(c,f):
 canvas(c,PINK)
 changehead=move(f,991,1023,1.42)
 toolbar(c,f,dy=-112*(1-changehead))
 ground=instrument(f)
 with clip(c,ground):
  canvas(c,SURFACE)
  roller(c,f)
 if f>=988:
  g=display(P8,140,450,-.023)
  tmp=tune(floor(f+.5))
  def linework(col):
   for term,start in [('Huekin',988),('deepens',994),('the',1004)]:
    if f<=start:continue
    piece=g.piece(term)
    l,t,r,b=piece.ink
    u=openup(f,start,start+14,2.52)
    with local(c,936,264):
     with clip(c,(l-12,t-2,r+12,b+3)):
      with local(c,0,g.h*(1-u)):colorpath(c,piece.path,col,1,blur=(1-u)*7)
   flat(c,g.piece('ink').path,col,*ink_via_pink(f))
  linework(glide(DARK,BERRY,move(f,988,1004)))
  if f>988:
   with clip(c,carrier(f)):
    canvas(c,tmp.ink)
    linework(dark_or_light(tmp.ink))
def hold(c,f):
 if f<867:ruler(c,f)
 elif f<988:keep(c,f)
 else:paintroller(c,f)
