"""Macro relay, kinetic line and chromatic pass for the second Studio."""
from stock import *
from banks import Bank, MAIN
from controls import studio_bar, handles, layers_chrome, layer, ACTIVE, BLUE_LINE, BAR, LINE
from headlines import cloud,typographic_ink,phrase,groups,held,middle
import system_frame
import retouch
import water
import plate

SEA=0xff006353
DEEP_SEA=0xff063831
MOON=0xff88c2ff
MIST=0xffb3f1ea
SKY=0xff79adfe
BASE=0xff111945
def window_origin(t):
 # Registration is locked to the actual pixel taken from the previous shot.
 x,y=system_frame.spread_pos(water.WATER_X+plate.PX,water.WATER_Y+plate.PY,536)
 q=lead(t,539,565,.60)
 z=slip(t,(534,1.08),(546,1.94,.17),(553,5.17,.92),(562,16.9,.94),(576,23.1))
 return mix(x,CX,q),mix(y,CY,q),z
def pixel_window(t,sx,sy,z):
 # One sample admits neighboring samples of the same topological image.
 # Each raster row opens on a different musical subdivision. Shared integer
 # dimensions prevent gaps or tiny overlaps at the cell edges.
 s=z*12
 r=slip(t,(533,.5),(541,3.8,.7),(551,14.2,1.09),(557,17.1))
 p=sk.Path()
 h=s*.5
 extend=ceil(r+1)
 px=sx-s*(6.5/12)
 py=sy-s*(6.5/12)
 for j in range(-extend,extend+1):
  d=abs(j+.5)
  a=floor(r-d*.84+.72*sin(.93*j+.48))
  b=floor(r-d*.71+1.04*cos(1.38*j))
  if a+b<0 or d>r:continue
  p.addRect(box(px-s*max(0,a),py+s*j,(max(a,0)+max(b,0)+1)*s,s+.39))
 return p
def grow(c,t):
 if t<556:system_frame.show(c,t)
 if t<=534:return
 sx,sy,z=window_origin(t)
 if t<556:
  p=pixel_window(t,sx,sy,z)
  with inside(c,p,aa=False):water.lattice(c,sx,sy,z)
 else:
  water.lattice(c,sx,sy,z)
 if t>555:rect(c,0,0,W,H,alpha(SEA,fade(t,555,576)))
def bottom(t):
 return slip(t,(586,-162),(602,145,27),(616,614,23),(632,756),
             (711,756),(735,772,3),(748,1214))
def edge(t,grid=24):
 # A pixel row recedes into the complete upper photograph.
 p=sk.Path();p.moveTo(-2,-2)
 y0=bottom(t)
 h=mix(181,0,fluid(t,597,642))+47*ripple(t,721,747)
 dx=W/grid
 for i in range(grid):
  u=(i+.5)/grid
  k=sin(u*6.29+.12+.021*(t-605))*1.06+sin(u*14.75-1.11)*.39
  k=round(k*2.7)/2.7
  a=y0+h*k*.6
  p.lineTo(i*dx,a);p.lineTo((i+1)*dx,a)
 p.lineTo(W+2,-2);p.close()
 return p
@lru_cache(8)
def exposed_word(step,col):
 """Sample a single run at the resolution of the enlarged water cells."""
 g=phrase('pixel').select('In Pixel,')
 x,y,a,b=g.ink
 w,h=ceil((a-x)/step)+4,ceil((b-y)/step)+4
 s=sk.Surface(w,h)
 c=s.getCanvas();c.clear(0);c.scale(1/step,1/step)
 with at(c,2*step-x,2*step-y):ink(c,g,col)
 img=s.makeImageSnapshot()
 return img,(x-2*step,y-2*step,w*step,h*step)
def chunky(c,text,t,col):
 # A brief lattice handoff. No tracking changes and no independent punctuation.
 t0=lead(t,559,576,.39)
 if t0<=0:return
 if t0>=1:ink(c,text,col);return
 x,y,a,b=text.ink
 n=mix(x-44,a+62,t0)
 step=10 if t<567 else 7
 img,q=exposed_word(step,col)
 with inside(c,(x-31,y-23,n-x+31,b-y+45),aa=False):
  ink(c,text,col)
 t1=lead(t,557,568,.29)
 with inside(c,(n,y-23,max(.001,mix(x-2,a+31,t1)-n),b-y+45),aa=False):
  draw(c,img,q,sampling=NEAR,opacity=fade(t,556,564))
def caption(t):
 all_words=groups('pixel',('In Pixel,','turn the','water','blue.'))
 starts=(546,583,590,595)
 gates=all_words.at(t,starts,duration=(7,11,11,10))
 # This one enters at more than triple ordinary size. Avoid a sudden
 # acceleration of the left stem when the next word begins to make room.
 shifts=all_words.shifts
 center=shifts[0]
 for i,onset in enumerate(starts[1:]):
  center+=fluid(t,onset-8.55,onset+5.)*(shifts[i+1]-shifts[i])
 cloud=tuple(kinetic.Word(w.ink,center,w.phase)for w in gates)
 # The reduction anticipates the width of "turn the". Let the first twelve
 # frames of the studio name hold at the larger scale, then release smoothly.
 z=slip(t,(555,4.24),(570,3.16,-.023),(576,3.046,-.036),(582,2.21,-.202),
            (586,1.649,-.094),(591,1.29,-.048),(606,1))
 y=slip(t,(555,534),(584,546),(602,658,8),(624,901),(637,910),(721,910),(744,929,3),(756,1034))
 return cloud,y,z
def water_title(c,t):
 if not 556<t<754:return
 cloud,y,z=caption(t)
 fore=fade(t,653,698)
 with at(c,CX,y,z,0,CX,CY):
  cols=[MILK,MILK,tint(MIST,MILK,fore),tint(MILK,MOON,fore)]
  for i,w in enumerate(cloud):
   exit=lead(t,728+1.35*i,737+1.35*i,.61)
   if exit>=1 or w.phase<=0:continue
   if i==0 and t<576:
    with at(c,w.dx,0):
     chunky(c,w.ink,t,cols[0])
   else:
    # The adjective catches the tint of the selected channel.
    d=1-w.phase
    dy=71*d+172*exit
    focus=3.1*d+2.2*exit
    more(c,w.ink,alpha(cols[i],w.phase*(1-exit)**1.35),w.dx+31*d,dy,blur=focus)
def dark(t):
 return tint(tint(SEA,DEEP_SEA,fade(t,590,628)),BASE,fade(t,655,699))
def grade_shot(c,t):
 c.clear(dark(t))
 p=edge(t)
 with inside(c,p,aa=False):
  water.selective(c,t)
  if retouch.VIEW!='plain':retouch.first(c,t)
 if retouch.VIEW=='plain':retouch.first(c,t)
 water_title(c,t)
def show(c,t,alt=False):
 if t<539:system_frame.show(c,t)
 elif t<580:
  grow(c,t)
  water_title(c,t)
 else:
  grade_shot(c,t)
