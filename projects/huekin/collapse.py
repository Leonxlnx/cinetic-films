"""The device's two opposing lightness axes open at their tick marks to share a scale."""
from bisect import bisect_right
from bond import *
def sample_ramp(colors,levels,u):
 i=max(0,min(len(levels)-2,bisect_right(levels,u)-1))
 return change(colors[i],colors[i+1],at(u,levels[i],levels[i+1]))
def bend_interval(t):
 return sin(pi*clamp(t))**1.55
def loc(f,u,d,wave=1):
 t=move(f,680+10*u,712+13*u,1.52)
 oldx=(128 if d<0 else 1193)+599*u
 x=blend(oldx,(163 if d<0 else 960)+797*u,t)
 k=bend_interval(t)
 y=blend(728,615,t)
 rise0=-273*sin(.48*pi+u*3.86+d*1.65)
 # Follow the lower curl of the H, then release the upper run of inks.
 y+=k*(rise0+58*d)*wave
 height=blend(107,128,t)+k*(100+64*cos(5.3*u+f*.08+d*.7))
 return x,y,height,t,k
def banks(c,f,style=1):
 # Start from actual ticks. Each strip uses its own old and new hue and
 # accelerates in local time, so illumination follows the new position.
 n=56
 cols,pts=gauge_inks()
 for d in (-1,1):
  old,axis=ramp_colors(LIGHT if d<0 else PINK)
  for i in range(n):
   u=(i+.5)/n
   x,y,h,t,k=loc(f,u,d)
   x0,y0,h0,_,_=loc(f,i/n,d)
   x1,y1,h1,_,_=loc(f,(i+1)/n,d)
   a=sample_ramp(old,axis,u if d<0 else 1-u)
   b=sample_ramp(cols,pts,u*.5+(0 if d<0 else .5))
   sample=change(a,b,s(t,.13,.8))
   factor=1-.31*k
   w=(x1-x0)*factor
   if style==1:
    block(c,x-w*.5-.53,y-h/2,x+w*.5+.53,y+h/2,sample,round(k*4))
   else:
    # Keep one continuous edge as the adjacent samples rise and fold.
    colorpath(c,polygon([(x0-1,y0-h0/2),(x1+.5,y1-h1/2),(x1+.5,y1+h1/2),(x0-1,y0+h0/2)]),sample)
def knobs(c,f):
 for i,seed in enumerate((LIGHT,PINK)):
  x=(128+599*lab(seed)[0]) if i==0 else (1193+599*(1-lab(seed)[0]))
  t=move(f,684+8*i,725+8*i)
  k=bend_interval(t)
  xx=blend(x,163+station(seed)*1594,t)
  yy=blend(728,615,t)+(-264 if i==0 else 230)*k
  u=s(t,.25,.78)
  with local(c,xx,yy,1+k*.11):
   h=blend(48,59,u);w=blend(48,42,u);r=blend(48,20,u)
   block(c,-w-2,-h,w+2,h+4,TEXT,r,.18)
   block(c,-w,-h,w,h,BLANC,r)
   block(c,-w+9,-h+9,w-9,h-9,seed,max(3,r-8))
   with group(c,u):icon(c,'T' if i==0 else 'base',0,0,TEXT,28)
def open_ruler(c,f,style=1):
 canvas(c,SURFACE)
 toolbar(c,f)
 if f<705:
  # Get the old words out of the way of the rising ink scale.
  exit=move(f,681,696,1.65)
  with clip(c,(0,112,1920,447)):
   with local(c,960,303-257*exit):
    display(P5,108,445,-.022).ink(c,0,0,TEXT)
  with group(c,s(f,695,681)):
   line(c,128,471,1792,471,EDGE,2)
   strap(c,f,LOST,1)
 if f>=695:
  with group(c,s(f,732,714)):
   banks(c,f,style)
 if 681<f<695:
  with group(c,s(f,681,688)):banks(c,f,style)
 if f>=711:
  with group(c,s(f,710,730)):gauge(c,f)
 if f<733:knobs(c,f)
 if f>720:
  text=display(P6,130,445,-.022)
  text.sequence(c,f,960,270,TEXT,['Set a','contrast','target.'],[720,733,745],dur=14,lead=9,dist=39,mode='rise')
def test(c,f):
 if f<0:open_ruler(c,-f,2)
 else:open_ruler(c,f,1)

def indexer(f,q):
 transit=move(f,682,704,1.42)
 meter=move(f,700,721)
 baseline=blend(781.5,679,meter)
 gap=466*(1-transit)
 x=blend(128,163,meter);w=1920-2*x
 return x+q*(w-gap)+gap*(q>=.5),baseline,w-gap
def length(f,q):
 u=move(f,682+q*7,704+q*8,1.32)
 v=move(f,700+q*5,721+q*6,1.51)
 p=u*(1-v)
 old=sample_ramp(*ramp_colors(LIGHT if q<.5 else PINK),2*q if q<.5 else 2-2*q)
 new=sample_ramp(*gauge_inks(),q)
 tone=glide(old,new,move(f,686+q*18,705+q*19,1.7))
 # The ceiling of each tooth is a plot of contrast against the real background.
 height=log(ratio(PINK,tone))/log(21)
 return blend(107,128,v)+p*(28+height*673),tone,p
def keys(c,f,spacing=.17):
 n=56
 for i in range(n):
  q=(i+.5)/n
  x,y,w=indexer(f,q)
  h,col,p=length(f,q)
  hw=.5*w/n*(1-spacing*p)+.64*(1-p)
  r=min(hw*.91,8.5*p)
  block(c,x-hw,y-h,x+hw,y,col,r)
def track(f,points):
 # Each knot includes the film velocity in native pixels per frame.
 if f<=points[0][0]:return points[0][1]
 for (a,y0,v0),(b,y1,v1) in zip(points,points[1:]):
  if f<=b:
   dt=b-a;t=(f-a)/dt
   return blend(y0,y1,t*t*(3-2*t))+dt*t*(1-t)*((1-t)*v0-t*v1)
 return points[-1][1]
def handles(f):
 # Let go of the teeth before crossing the discontinuity between the
 # two scales. Cross at the dry tick on frame 704 and dock to the
 # actual logarithmic position of each seed. The T passes above.
 x0=128+599*lab(LIGHT)[0]
 x1=1193+599*(1-lab(PINK)[0])
 ink=163+1594*station(LIGHT)
 base=163+1594*station(PINK)
 a=track(f,[(681,x0,0),(690,753,13),(699,922,28),(704,1115,45),(709,1331,40),(717,1593,19),(723,ink,0)])
 b=track(f,[(681,728,0),(690,710,-4),(697,640,-14),(704,538,-7),(708,524,0),(717,594,6),(726,615,0)])
 u=track(f,[(681,x1,0),(690,1237,-12),(699,1134,-7),(704,1115,0),(711,1199,21),(720,1382,17),(726,base,0)])
 v=track(f,[(681,728,0),(696,737,1),(699,739,0),(704,721,-8),(711,662,-6),(721,619,-2),(726,615,0)])
 return ((a,b),(u,v))
def thumb_motion(c,f):
 pts=handles(f)
 for i,seed in enumerate((LIGHT,PINK)):
  x,yy=pts[i]
  t=move(f,698+6*i,721+4*i,1.3)
  phase=move(f,684,720)
  k=bend_interval(t)
  r=blend(48,20,phase)
  with local(c,x,yy,1+k*.11):
   h=blend(48,59,phase);w=blend(48,42,phase)
   block(c,-w-2,-h,w+2,h+4,TEXT,r,.18)
   block(c,-w,-h,w,h,BLANC,r)
   block(c,-w+9,-h+9,w-9,h-9,seed,max(3,r-8))
   # Establish each role before the paths exchange order.
   with group(c,move(f,685+2*i,700+2*i,1.42)):
    icon(c,'T' if i==0 else 'base',0,0,TEXT,28)
 return pts
def change_rail(c,f):
 canvas(c,SURFACE)
 toolbar(c,f)
 if f<700:
  with clip(c,(0,112,1920,447)):
   with local(c,960,303-257*move(f,681,696,1.65)):
    display(P5,108,445,-.022).ink(c,0,0,TEXT)
  with group(c,s(f,691,681)):
   line(c,128,471,1792,471,EDGE,2)
   # Retract the role names before the old tick marks rise through them.
   with clip(c,(96,545+128*move(f,680,686),1820,950-141*move(f,681,689))):
    strap(c,f,LOST,1,rails=False)
 if f<733:
  with group(c,s(f,733,719)):keys(c,f)
 if f>715:
  with group(c,s(f,715,729)):gauge(c,f,markers=False)
 thumb_motion(c,f)
 if f>720:
  text=display(P6,130,445,-.022)
  text.sequence(c,f,960,270,TEXT,['Set a','contrast','target.'],[720,733,745],dur=14,lead=9,dist=39,mode='rise')

