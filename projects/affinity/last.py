"""Recall the adjective in the printed article. Its adjustment remains live."""
from stock import *
from banks import Bank, MAIN, active
from controls import layer, TEXT, BAR, LINE
from headlines import cloud,typographic_ink,phrase,groups,held,middle
import retouch
import journal
import plate
import edits

COBALT=0xff103ce1
OCEAN=0xff006857
SHALLOW=0xff0055bd
CLOUD=0xfff6f7ed
BANK=active(1.)
@lru_cache(1)
def source_line():
 return next(r for r in journal.layout(BANK) if r.column==0 and 'blue' in r.text)
@lru_cache(1)
def source():
 return next(w for w in source_line().words if w.text=='blue')

def hue(t):
 return slip(t,(2142,-51),(2164,-23,1.94),(2174,0),(2181,-3,-1),(2204,-38))
def grade(t):
 h=-hue(t)
 if h>=38:return 2,3,(51-h)/(51-38)
 if h>=23:return 3,6,(38-h)/(38-23)
 return 6,5,(23-h)/23
def color(t):
 a,b,q=grade(t)
 table={2:COBALT,3:SHALLOW,5:OCEAN,6:0xff00769c}
 return tint(table[a],table[b],q)
def photo_cam(t):
 x=slip(t,(1977,610),(1994,1064,39),(2018,1580),(2041,1538,-4),
        (2076,1134,-4.3),(2107,1109),(2152,1118),(2205,1120))
 y=slip(t,(1977,604),(2018,578),(2045,526,-6.7),(2078,324),(2152,318),(2207,305))
 z=slip(t,(1977,1),(2017,1.14),(2083,1.5),(2207,1.59))
 return x-610*z,y-604*z,z
def sky(c,t):
 with at(c,*photo_cam(t)):
  with inside(c,BANK.clipping(True,-220,1650,2910)):
   a,b,u=grade(t)
   plate.place(c,a,b,u)
def printing(c,t):
 # Strip out only the one word that becomes the next moving title.
 with at(c,*photo_cam(t)):
  ink_level=1-fade(t,1979,1998)
  journal.furniture(c,alpha(journal.ARTICLE,ink_level))
  for r in journal.layout(BANK):
   y=abs(r.y-434.5)
   u=lead(t,1975+.006*y,1990+.005*y,.49)
   top=r.y<434
   col=alpha(journal.ARTICLE,(1-u)*(1-fade(u,.62,.825)if top else 1))
   if r==source_line():
    for g in r.words:
     if g.text!='blue':more(c,g,col,-206*u)
   else:more(c,r.run,col,-166*u,(-49 if top else 49)*u)
def pull_blue(c,t):
 g=source()
 a,b=g.anchor()
 k=lead(t,1979,2013,.56)
 target=phrase('blue').select('blue?')
 color_word=phrase('blue').select('blue')
 ax,ay=target.anchor()
 ox,oy=color_word.anchor()
 qx,qy,qz=question(t)
 starting=(g.ink[2]-g.ink[0])/(color_word.ink[2]-color_word.ink[0])
 zoom=mix(starting,qz,k)
 tx=slip(t,(1978,a),(1998,889,46),(2014,qx+qz*(ax-CX)))
 ty=mix(b,qy+qz*(ay-CY),k)-96*ripple(t,1979,2013)
 shade=tint(journal.ARTICLE,COBALT,fade(t,1970,1983))
 if t<1987:
  m=zoom/starting
  more(c,g,shade,tx-a,ty-b,m)
 else:
  rx=fade(t,1987,2011)
  with at(c,tx,ty,zoom,0,mix(ox,ax,rx),mix(oy,ay,rx)):
   ink(c,target,shade)
   r=lead(t,1997,2013,.52)
   first=phrase('blue').select('And that')
   with inside(c,(-150,0,1240,1080)):
    more(c,first,alpha(INK,r),-107*(1-r),blur=8*(1-r))
def question(t):
 x=slip(t,(1987,960),(2013,878),(2039,846,-2.36),(2076,568),(2111,557))
 y=slip(t,(1987,540),(2013,540),(2039,515,-3.6),(2078,332),(2110,321))
 z=slip(t,(1987,1.0),(2013,1.072),(2040,1.021,-.0052),(2077,.87),(2111,.87))
 return x,y,z
def adjustment(c,t):
 # The same selected child. This is a large detail crop of the earlier row.
 outer=lead(t,2048,2079,.58)
 if t<=2048:return
 base=mix(H+16,732,outer)
 attention=fade(t,2075,2086)
 w=324
 with at(c,0,base,W/w):
  rect(c,0,0,w,100,BAR)
  layer(c,'hsl',0,w,32,attention,0,0,True,2,height=59.6)
def inspector_origin(t):
 x0=W/409
 y=slip(t,(2096,1121),(2118,671,-7),(2132,630),(2208,630),(2236,1162))
 return -5.51*x0,y-293*x0,x0
def inspector(c,t):
 if t<2097:return
 x,y,z=inspector_origin(t)
 with at(c,x,y,z):
  with inside(c,(-2,293,426,110)):
   rect(c,0,292,420,112,BAR)
   retouch.channels(c)
   retouch.dial(c,371,hue(t),0)
def adjustment_point(t):
 x,y,z=inspector_origin(t)
 return x+z*(13.7+(hue(t)+180)/360*323.32),y+371*z
def confirm(c,t,alt=False):
 if t<2014:
  pull_blue(c,t)
  return
 if t<2121:
  u=lead(t,2098,2114,.6)
  x,y,z=question(t)
  with at(c,x,y,z,0,CX,CY):
   more(c,phrase('blue').select('And that'),alpha(INK,1-u),dx=-122*u,blur=4.6*u)
   more(c,phrase('blue').select('blue?'),alpha(COBALT,1-u),dy=-69*u,blur=4.6*u)
 if t>2113:
  terms=cloud('again',('Still','editable.'),t,(2114,2123),(13,14),early=8,shift=14)
  with at(c,553,320,.94,0,CX,CY):
   typographic_ink(c,terms,[INK,color(t)],style='focus')
def show(c,t,alt=False):
 if t<1968:edits.show(c,t,alt);return
 c.clear(CLOUD)
 if t<1999:printing(c,t)
 sky(c,t)
 if t<1998:
  with at(c,*photo_cam(t)):journal.gutter(c,weight=1-fade(t,1976,1996))
 confirm(c,t,alt)
 if t<2118:adjustment(c,t)
 inspector(c,t)
