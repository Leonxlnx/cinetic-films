"""The result, its meaningful difference, and the two quiet signatures."""
from paper import *
import ironwork as typeiron
import elevation as graph
from sheet import CAPSULE,APP,span,stem
from fountain import fire,ledge
from iron import tower,SLATE,NIGHT,FOIL
from shavings import rake

EYE=1.242
F_X=619.
I_X=1296.
GROUND=836.
HOT_Y=GROUND-479*EYE
COOL_Y=GROUND-330*EYE
LEVEL=964.
COMPARE=2056
CHANGE=2305
LOCK=2592

def between(f,positions):
 # Stitches that retain their tangent at one or more intermediate keys.
 if f<=positions[0][0]:return positions[0][1]
 for (a,x,d),(b,y,e) in zip(positions,positions[1:]):
  if a<=f<=b:
   u=(f-a)/(b-a)
   return x*(1-u)**2*(1+2*u)+y*u*u*(3-2*u)+(b-a)*(d*u*(1-u)**2-e*u*u*(1-u))
 return positions[-1][1]
def compare_state(f):
 # The foot and zero change positions together. Only the scale of the drawing
 # changes. The relative heights stay 479 to 330 in the seated state.
 r=step(f,1810,1911,soft)
 s=lerp(typeiron.TOWER_S,EYE,step(f,1817,1913,soft))
 base=lerp(typeiron.TOWER_BASE,GROUND,r)
 x=lerp(typeiron.TOWER_X,I_X,r)
 y=base-s*330
 return x,y,s,base
def scale_line(c,f,x,y,base,u):
 if f<1719:return
 p=step(f,1722,1804,out)
 q=step(f,1815,1918)
 if p and q<1:
  u1=lerp(base,y,p)
  dx=x+161-54*q
  stem(c,dx,base,u1,1.52,SLATE,1-q)
  span(c,u1,dx-8,dx+8,1.85,SLATE,1-q)
  for m in range(10,330,10):
   yy=base-u*m
   a=unit((yy-u1+5)/13)
   if a:span(c,yy,dx-1,dx+(12 if m%50==0 else 6),1.2,SLATE,a*(1-q)*.79)
def compare_art(c,f):
 x,y,u,base=compare_state(f)
 scene=step(f,1810,1915)
 tx=x+lerp(307,167,scene)
 # The first crossing trusses leave a line at the base exactly where the
 # final paired illustration needs it.
 grow=step(f,1719,1780,out)
 if grow:
  left=lerp(590,205,step(f,1807,1904))
  right=lerp(1316,1715,step(f,1807,1904))
  span(c,base,lerp(960,left,grow),lerp(960,right,grow),1.32,INK)
  rake(c,f,1731,870,1236,base,SLATE,BURNT,55,.69)
  rake(c,f,1884,895,277,base,INK,BURNT,57,.93)
 if f<1775:
  typeiron.dustline(c,f)
 else:
  tower(c,x,base,u)
 typeiron.copper(c,f)
 scale_line(c,f,x,y,base,u)
 # A narrow leader is left behind each level as in a scientific elevation.
 first=step(f,1754,1810)
 leader=step(f,1755,1807,out)
 if leader:
  graph.dotted(c,x+17,y,(tx-x-117)*leader,WATER,1.57,leader)
 if first:
  label(c,'330 m',tx,y+17*(1-first),56,WATER,465,-.85,a=first)
 b1=step(f,1748,1803)
 label(c,'Eiffel Tower',x,base+72+17*(1-b1),42,INK,445,-.54,a=b1)
 # The hot column enters at the very same scale.
 show=step(f,1823,1917)
 show_h=step(f,1882,1996,graph.burst)
 if show:
  t=(f-1858)/60
  if show_h:fire(c,F_X,base,show_h*479,u,t)
  ledge(c,F_X,base,u,show,show)
  li=step(f,1892,1952)
  label(c,'Lava fountain',F_X,base+72+28*(1-li),42,INK,445,-.54,a=li)
 # Dates and height make the late episode distinguishable from the camera plate.
 vis=step(f,1861,1923)-step(f,2101,2136)
 caption=step(f,1880,1932)
 label(c,'Kīlauea',960,101+20*(1-vis),55,INK,473,-.79,a=vis)
 if f>1890:
  alpha=step(f,1890,1932)*(1.-step(f,2293,2315))
  label(c,'October 17–18, 2025',960,157,30,ASH,446,-.15,a=alpha)
 late=step(f,1961,2019)
 if late:
  graph.dotted(c,450,HOT_Y,102*late,BURNT,1.45,late)
  label(c,'479 m',346,HOT_Y+19*(1-late),56,BURNT,465,-.85,a=late)
 bracket(c,f)
 title=step(f,2132,2183,out)*(1.-step(f,2287,2311))
 if title:
  c.save()
  clip(c,591,42,738,98)
  label(c,'About 149 m higher',960,91-73*(1-title),61,INK,465,-.91,a=title)
  c.restore()

def bracket(c,f):
 if f<2040:return
 # The antenna sends out the lower witness line. Its point climbs by the
 # difference between the two known measurements and returns a second line.
 bottom=step(f,2040,2088,soft)
 top=step(f,2113,2165,soft)
 up=step(f,2088,2133,soft)
 x=LEVEL;y=lerp(COOL_Y,HOT_Y,up)
 chart=step(f,2057,2104)
 graph.dotted(c,I_X-17-(I_X-x-30)*bottom,COOL_Y,(I_X-x-30)*bottom,WATER,1.67,.88*bottom)
 if bottom:
  stem(c,x,COOL_Y,y,1.97,BURNT,chart)
  span(c,COOL_Y,x-13*chart,x+13*chart,2.1,WATER,chart)
 if up:
  h=COOL_Y-HOT_Y
  for i in range(1,15):
   v=COOL_Y-i*10*EYE
   if v>y:
    span(c,v,x-4,x+(9.5 if i%5==0 else 4),1.35,BURNT,unit((v-y)/6)*.8)
 if top:
  span(c,HOT_Y,x-13*top,x+13*top,2.1,BURNT,top)
  width=x-F_X-89
  graph.dotted(c,x-13-width*top,HOT_Y,width*top,BURNT,1.68,.9*top)
 if 2040<=f<=2088:
  pos=lerp(I_X,x,step(f,2040,2088,soft))
  ring(c,pos,COOL_Y,4.7,LAVA,step(f,2040,2053))
 elif f<2305:
  ring(c,x,y,4.7,LAVA)
 if f>2180:
  # Lower printed annotation attached to the event, never to the end card.
  a=step(f,2180,2214)*(1.-step(f,2281,2308))
  label(c,'Kīlauea',F_X,971,30,ASH,451,-.25,a=a)
  label(c,'Antenna included',I_X,971,30,ASH,451,-.25,a=a)
def blade(c,f):
 # Release the two halves from the same levels. A small difference in their
 # departure times leaves one clean open interval before the next sentence.
 d=step(f,2293,2381)
 if d>=1:return
 p=step(f,2290,2363)
 u=step(f,2308,2381)
 # The open area is made of two opposing edges and the actual central heights.
 c.save()
 if d:

  # Optical shutter originating in the measured interval, travelling outward.
  path=sk.Path()
  path.addRect(rect(0,0,LEVEL,1080-1080*p))
  path.addRect(rect(LEVEL,1080*u,1920-LEVEL,1080-1080*u))
  c.clipPath(path,True)
 compare_art(c,f)
 c.restore()
 if d:
  a=step(f,2287,2311)-step(f,2357,2381)
  t=lerp(0,LEVEL,step(f,2332,2360))
  b=lerp(1920,LEVEL,step(f,2340,2381))
  span(c,1080*(1-p),t,LEVEL,1.62,SLATE,a)
  span(c,1080*u,LEVEL,b,1.62,BURNT,a)
def final_words(variant):
 if variant:return 'How high?',77,452,-1.24
 return 'Custom visuals in Claude',64,451,-.82
@memo(2)
def last_dot(variant):
 s,z,wt,tr=final_words(variant)
 # Match the exact positions of the i dot and question mark period.
 surf,c,im=canvas(k=0)
 label(c,s,960,545,z,0xffffff,wt,tr)
 sub=im[436:621,413:1507,0]
 n,ids,stats,cents=cv.connectedComponentsWithStats(np.uint8(sub>116),connectivity=8)
 dots=[j for j in range(1,n) if stats[j][2]<=15 and stats[j][3]<=15]
 if not dots:raise ArithmeticError('No matching point of type')
 j=dots[-1]
 return cents[j,0]+413.5,cents[j,1]+436.5,(stats[j,2]+stats[j,3])*.25
def end_state(variant):
 # Width is measured against the actual ink bounds, ignoring SVG viewBox padding.
 size=157. if variant else 141.
 paths,(l,t,r,b)=artwork(variant)
 px=size/(r-l)
 y=540.-.5*(t+b)*px+18*px if variant else 540.
 return size,y,14*px
def settle_point(f,variant):
 dx,dy,rad=last_dot(variant)
 if f<=2304:return LEVEL,HOT_Y
 if f<=2419:
  q=step(f,2304,2419,soft)
  return arc(q,(LEVEL,HOT_Y),(791,261),(dx,dy))
 if f<=2492:return dx,dy
 _,y,radius=end_state(variant)
 q=step(f,2492,2561,soft)
 return arc(q,(dx,dy),(906,352),(960,y))
def sentence(c,f,variant=0):
 if f<2348 or f>2542:return
 s,z,wt,tr=final_words(variant)
 head=step(f,2360,2417,out)
 end=step(f,2484,2535)
 _,ox,oy,(l,t,r,b),_=laid(s,960,545,z,wt,tr)
 # One continuous rise, from an interval that was already present.
 c.save()
 clip(c,l-80,t-4,r-l+160,b-t+8)
 shift=68*(1-head)+75*end
 if head and end<1:label(c,s,960,545+shift,z,INK,wt,tr,a=head*(1-end))
 dx,dy,rad=last_dot(variant)
 ring(c,dx,dy+shift,rad+1.23,PAPER)
 c.restore()
def emblem(c,f,variant):
 if f<2514:return
 size,y,radius=end_state(variant)
 if f>=LOCK:
  mark(c,960,540,size,variant);return
 if variant:
  # Reveal the original apron strokes from the center. The flying point takes
  # its exact place above them, on a separate layer of the same symbol.
  paths,(l,t,r,b)=artwork(1)
  s=size/(r-l)
  c.save();c.translate(960,540);c.scale(s,s);c.translate(-.5*(l+r),-.5*(t+b))
  for j,(p,k) in enumerate(paths[:3]):
   u=step(f,2534+j*4,2584+j*4,soft)
   if u:
    c.save()
    if j==1:clip(c,0,109-74*u,126,76)
    else:clip(c,63-64*u,0,128*u,110)
    c.drawPath(p,ink(k));c.restore()
  if f>=2561:c.drawPath(paths[3][0],ink(paths[3][1]))
  c.restore()
 else:
  # Mask reveal of the exact official vector. Its path, color and proportions
  # are unchanged throughout the animation.
  w=step(f,2561,2592,soft)
  if f>=2561:
   p=sk.Path()
   p.addCircle(960,540,lerp(11.6,78.4,w**.58))
   c.save();c.clipPath(p,True);mark(c,960,540,size,0);c.restore()
def signature(c,f,variant=0):
 if f<2305:return
 sentence(c,f,variant)
 if f<2561:
  a=1.
  dx,dy,rad=last_dot(variant)
  size,y,r=end_state(variant)
  x1,y1=settle_point(f-.41,variant);x2,y2=settle_point(f,variant)
  r1=key(f,(2305,4.7),(2357,6.45),(2419,float(rad)),(2490,float(rad)),(2561,r if variant else 11.6))
  tone=LAVA if variant else lerpk(LAVA,CORAL,step(f,2542,2561))
  line(c,x1,y1,x2,y2,tone,2*r1,a)
 emblem(c,f,variant)
def paint(c,f,w=1920,variant=0,full=None,seed=0):
 if f<1719:
  typeiron.paint(c,f,w,variant,full,seed);return
 paper(c)
 if f<2381:blade(c,f)
 if f>2304:
  # No variant-specific artwork occurs before CHANGE.
  signature(c,f,variant if f>=CHANGE else 0)


