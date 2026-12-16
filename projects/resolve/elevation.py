"""A year as a profile. Its columns become a live selector for the scale drawing."""
from paper import *
import sheet
from sheet import APP,span,stem,date_range,chrome
from fountain import fire,ledge
from shavings import press_pass
from collections import defaultdict

DATA=episodes()
FACET=0x536b6b
HEIGHT=0x1f3539
LIMESTONE=0xd7d6c9
BONE=0xf5f2e7
TINT=0xead6c3
BASE=750.
METRE=1.145
UNIT=.79
TLINE=943
def tick(i,profile=1):return lerp(342+i*38.2,331+i*36.,profile)
def snap(f):
 if f<1074:return 1
 if f<1274:return 12
 return 31
def flat(t):return t
def burst(q):
 # Fast separation, restrained deceleration. No overshoot in measured height.
 return 1.-(1.-q*q)**2.4
def selected(f):
 # Only real observations have printed values. The physical change of a jet
 # between selected levels is an onscreen transition.
 amount=step(f,847,923,out)
 height=DATA[1][-1]*amount
 phase=.0
 for t,idx in [(1074,12),(1274,31)]:
  height=lerp(height,DATA[idx][-1],step(f,t+1,t+82,burst))
 if f<923:phase=step(f,878,921)
 elif f<1074:phase=1.-step(f,1050,1073)
 elif f<1274:phase=step(f,1118,1159)-step(f,1247,1273)
 else:phase=step(f,1315,1356)
 return height,phase
def tick_angle(c,x,y,unit,h,col,amt):
 # The crest of each bar unweaves into half a dozen brush marks before setting.
 for i in range(-2,3):
  yy=y+unit*min(h,6+19*math.sin(13.7*x+i*2.6)**2)
  xx=x+i*2.54*unit
  line(c,xx,y,xx+.77*sin(19*x+i),yy,col,1.9,amt)
@memo(1)
def rivets():
 rng=np.random.default_rng(5912)
 n=36*23
 owner=np.arange(n)//23
 return owner,rng.uniform(0,1,n),rng.uniform(-1,1,n),rng.uniform(.69,1.21,n),rng.uniform(1,2.4,n)
def blooms(c,f,m):
 if f<619 or f>779:return
 owner,delay,vx,vy,r=rivets()
 index=owner.astype(np.float32)
 height=np.array([v[3] for v in DATA])[owner]
 t=(f-np.abs(index-1)*2.65-618.-delay*17)/57
 y=np.clip(t,0,1)
 base=858.
 x=342+38.2*index
 # A print press gives each jet a small bleed at its own maximum.
 y=base-(1.-(1.-y)**3)*height*UNIT*(1.+(.5-vy)*.10)
 local=t*(1.-t)
 x+=vx*(3+local*70)
 use=(t>0)&(t<1)
 for big in [0,1]:
  ids=np.nonzero(use&((r>1.91) if big else (r<=1.91)))[0]
  if ids.size:
   pairs=np.empty((2*len(ids),2),np.float32)
   pairs[::2,0]=x[ids];pairs[::2,1]=y[ids]
   pairs[1::2,0]=(x-.34*vx)[ids];pairs[1::2,1]=(y+1+2*vy)[ids]
   c.drawPoints(sk.Canvas.kLines_PointMode,list(zip(pairs[:,0].tolist(),pairs[:,1].tolist())),ink(BURNT if big else MANDARIN,.83,1.92 if big else 1.18))
def header(c,f,m):
 vis=step(f,585,642,out)
 if not vis:return
 # The subject line climbs out of the graphic as it becomes the subject itself.
 a=1.-step(f,793,827)
 if a>0:
  y=lerp(355,128,m)
  sheet.centered(c,'Kīlauea, 2025',960,y,46,INK,475,-.71,vis,vis*a)
  fade=step(f,607,666,soft)*(1.-step(f,793,825))
  label(c,'Approximate peak above the vent (m)',273,417,30,ASH,453,-.15,0,fade)
  label(c,'36 episodes',1707,417,30,ASH,452,-.15,1,fade)
 if f>=817:
  p=step(f,825,862)
  alpha=p
  if 1049<=f<=1108:alpha=1.-step(f,1049,1074,soft)+step(f,1074,1108,out)
  if 1249<=f<=1308:alpha=1.-step(f,1249,1274,soft)+step(f,1274,1308,out)
  ep,a,b,h=DATA[snap(f)]
  txt=date_range(a,b,True,True)
  label(c,txt,960,104+28*(1-p)+13*(1-alpha),51,INK,462,-.91,a=alpha)
  label(c,'Episode '+str(ep),960,164+23*(1-p),30,ASH,456,-.27,a=alpha)
def ticks(c,f,m):
 if f<580:return
 # A single common zero. Labels at regular episode intervals remain attached
 # when the whole year becomes a small selector.
 base=lerp(858,TLINE,m)
 start=step(f,589,645)
 x1=lerp(317,310,m);x2=lerp(1701,1611,m)
 x=lerp(1350,x1,start)
 span(c,base,x,lerp(1351,x2,start),1.46,CHAR,start)
 chart=step(f,602,656)*(1.-step(f,786,836))
 if chart:
  for i in (0,100,200,300,400,500):
   y=base-i*UNIT
   if i:
    span(c,y,x1,lerp(x1,x2,chart),1.15,0xd3cfc5,.76*chart)
   label(c,str(i),290,y,24,ASH,445,-.21,1,chart)
 af=step(f,610,668)
 for i in (0,6,11,16,21,26,31,35):
  x=tick(i,m)
  v=lerp(911,1006,m)
  label(c,str(DATA[i][0]),x,v,27,ASH,442,0,a=af)
 label(c,'Episode',lerp(206,193,m),lerp(911,1006,m),27,ASH,450,-.16,a=af)
def crossfade(f,num):
 # The active selection moves on a springless, quick response.
 center=snap(f)
 if num==1:return step(f,729,781)-step(f,1074,1096)
 if num==12:return step(f,1074,1095)-step(f,1274,1295)
 if num==31:return step(f,1274,1295)
 return 0
def rails(c,f,m):
 # Activate each episode separately, preserving order and numeric height.
 if f<610:return
 for i,(ident,a,b,h) in enumerate(DATA):
  delay=abs(i-1)*2.65
  u=step(f,616+delay,672+delay,out)
  if not u:continue
  # The left half lays down first. Neighboring columns arrive just behind it.
  settle=step(f,644+delay,689+delay)
  tilt=progress(f,778+i*.54,854+i*.54)
  fold=glide(tilt)
  base=lerp(858,TLINE,m)
  up=lerp(UNIT,.179,fold)
  width=lerp(19.2,11.7,fold)
  sel=crossfade(f,i)
  col=lerpk(lerpk(0x446165,0xa9aea2,fold),LAVA,sel)
  x=tick(i,m)
  peak=base-up*h*u
  # The preliminary impulse is a copper silhouette. It resolves into cooled ink.
  if u and settle<1:
   hot=lerpk(0xed8956,0xc45c3a,settle)
   span(c,peak,x-width*.5,x+width*.5,2.,hot,u*(1-settle))
   tick_angle(c,x,peak,1-settle,base-peak,hot,u*(1-settle))
  left=x-width*.5
  rise=base-peak
  box(c,left,peak,width,rise,lerpk(MANDARIN,col,settle),min(width*.14,rise/3),u)
  body=lerp(.64,.22,fold)
  if rise>20:
   stem(c,x+width*.24,peak+3,base-2,1.43,lerpk(0x728989,0xffb677,sel),body)
  if sel>.002:
   # The recovered ember is now a handle one can actually select.
   p=1+press(f,1074 if i==12 else 1274 if i==31 else 848)*.12
   if f<1445:
    ring(c,x,base+13*m,11.2*sel*p,APP)
    ring(c,x,base+13*m,9.2*sel*p,LAVA)
   if i==1 and f<791:
    ht=lerp(peak-20,base+13*m,step(f,786,847))
    ring(c,x,ht,5.1*sel,LAVA)
   if m>.85:
    box(c,x-1.,base-11,2.,24,LAVA,1,sel)
def hand(c,x,y,amount=1,compression=0):
 # The real example switches to a hand over active cells. Keep the fingertip
 # as the pivot so the point of contact is unchanged under a click.
 if amount<=0:return
 c.save();c.translate(x,y)
 sc=1.17-.126*compression
 c.scale(sc,sc)
 path=pathdata('M-3.1 3.4 C-3.1 -0.5 3.2 -1.3 3.5 3.1 L3.5 14.3 C5.5 11 9.5 11.6 9.8 15.9 C11.1 12.9 15.2 14 15.9 17.1 C17.4 15 21.3 15.8 21.4 19.1 C21.8 29 20.7 32.2 19.2 35.1 C18.3 36.8 17.6 39.3 17.6 40.1 L1.6 40.1 C1.6 38.5 0 36.3 -2 34.1 L-10.4 23.8 C-12.5 20.9 -10.6 18 -8.4 18.7 C-6.2 19.3 -4.5 20.8 -3 22.2 Z')
 c.save();c.translate(.3,1.6)
 p=ink(0,.35*amount);p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,1.3))
 c.drawPath(path,p);c.restore()
 c.drawPath(path,ink(0xfdfdfc,amount));c.drawPath(path,ink(0x191a17,amount,2.02))
 for xx,yy in ((3.5,15),(9.8,16),(15.9,17)):
  line(c,xx,yy,xx,yy+4.1,0x191a17,1.76,amount)
 c.restore()
def interact(c,f):
 if f<971 or f>1362:return
 pt=point(f,(971,391,1003),(1074,tick(12),927,(680,817),soft),(1110,tick(12)+8,940,(763,925),soft),
             (1152,tick(12)+15,954),(1274,tick(31),898,(1034,808),soft),(1321,tick(31)+22,921),
             (1362,tick(31)+117,977,(1480,930),soft))
 press1=press(f,1074)+press(f,1274)
 alpha=step(f,971,1007)-step(f,1318,1362)
 hand(c,*pt,alpha,press1)
def marker(c,f,a):
 if a<=0:return
 # Carry a point from the active column to the mouth of the vent.
 u=step(f,791,878,soft)
 x,y=arc(u,(tick(1,0),805.6),(648,377),(960,735))
 rx,ry=arc(max(u-.006,0),(tick(1,0),805.6),(648,377),(960,735))
 line(c,x,y,rx,ry,LAVA,9.6+5.1*sin(pi*u),a)
def dotted(c,x,y,w,k=ASH,d=1.3,a=1):
 if w<7:return
 n=max(1,int(w/10.8))
 for j in range(n):
  xl=x+w*j/n
  line(c,xl,y,xl+4.,y,k,d,a)
def terrain_scale(c,f,h,phase):
 if f<797:return
 release=step(f,797,876)
 x=960;g=BASE;u=METRE
 # Some pale paper rules stay behind the image as a visual key for change.
 scope=step(f,831,894)
 span(c,g,x-629*release,x+629*release,1.39,INK,release)
 if release:
  for i in range(1,6):
   y=g-100*i*u
   ax=x-520*release
   bx=x+520*release
   span(c,y,ax,bx,1.1,0xd8d6cb,.44*scope)
   if scope:
    label(c,str(i*100)+(' m' if i==5 else ''),ax-26,y,23,ASH,438,0,1,scope)

 # The small cone retains the same height and position through all selections.
 t=(f-876)/60
 if h>.01:fire(c,x,g,h,u,t)
 ledge(c,x,g,u,show=step(f,821,879),a=release)
 if phase:
  idx=snap(f);ep,a,b,level=DATA[idx]
  y=g-level*u
  if idx==1:
   marky=g-239
   stem(c,x,marky+59,y-24,1.46,BURNT,phase)
   ring(c,x,y-18,3.8,BURNT,phase)
   label(c,'41 m',x,marky,71,BURNT,452,-1.34,a=phase)
   label(c,'Approximate peak',x,marky-63,29,ASH,454,-.33,a=phase)
  else:
   dx=x+241
   dotted(c,x+62,y,dx-x-65,BURNT,1.39,phase)
   label(c,str(level)+' m',dx+25,y,66,BURNT,459,-1.22,0,phase)
   label(c,'Approximate peak',dx+25.8,y+59,27,ASH,451,-.18,0,phase)
 marker(c,f,step(f,766,793)-step(f,866,882))

def chart(c,f,live=True):
 m=step(f,791,868)
 header(c,f,m)
 ticks(c,f,m)
 rails(c,f,m)
 blooms(c,f,m)
 if live:
  h,phase=selected(f)
  terrain_scale(c,f,h,phase)
  press_pass(c,f,BASE)
 interact(c,f)
def paint(c,f,w=1920,variant=0,full=None,seed=0):
 if f<=580:sheet.paint(c,f,w,variant,full,seed);return
 if 861<=f<967:
  import ignition
  ignition.insert(c,f,w,full);return
 c.clear(color(lerpk(APP,PAPER,step(f,790,852))))
 sheet.first_prompt(c,f,variant)
 chart(c,f)


