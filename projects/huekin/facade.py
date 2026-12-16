"""Four registered wall designs for the hall."""
from printshop import *
def fan(c,x,y,width,tilt,opening,base,accent,cuts=12):
 scale=width/450
 with local(c,x,y,scale):
  s=sin(tilt)
  # Engraved leaf cuts rotated with the O of Open Studios.
  radii=430
  run=opening
  for i in range(cuts):
   a=-pi*1.1 + (i*2)*run
   b=a+run*.91
   u=s*27
   x0,y0=cos(a)*radii,sin(a)*radii
   x1,y1=cos(b)*radii,sin(b)*radii
   r=100
   wedge=path((cos(a)*r,sin(a)*r),(x0,y0),(x1,y1),(cos(b)*r,sin(b)*r))
   colorpath(c,wedge,base if i%2 else accent)
def wall(c,f,variant=0):
 u=move(f,1185,1232,1.42)
 v=move(f,1204,1296,1.51)
 t=move(f,1274,1325,1.44)
 block(c,0,304,1920,1081,PERI)
 block(c,0,304,810,1081,POP)
 colorpath(c,coved(-650,304,940,1160,751,727,'ne'),CORN)
 colorpath(c,coved(888,304,2660,1160,730,723,'nw'),IRIS)
 for d in (-1,1):
  with local(c,0 if d<0 else 1920,0,-d,sy=1):
   with clip(c,(-1,304,698,1082)):
    a,b,c1,c2,c3,c4=(POP,CORN,OLD,0xff7638,0xff4821,BOOK) if d<0 else (PERI,IRIS,0x211164,0x936cf3,0x631ff0,POOL)
    if variant==0:
     # A grooved roll cut from the crest of the event O.
     x=22;y=745+68*cos(pi*(.17+.54*v))
     rad=306
     disk(c,x,y,rad,c3)
     with clip(c,sk.Path().addCircle(x,y,rad-2)):
      with local(c,x,y,rot=-27+48*v):
       for i in range(-4,5):
        cx=74*i-6
        block(c,cx-17,-344,cx+17,344,c1)
     disk(c,x,y,111,c4)
     disk(c,x,y,81,b)
    if variant==1:
     # Two rows of arches, the front cut to align with the back vault.
     for i in range(7):
      x=-34+i*132
      z=sin(i*.46+.42*v+1)+.19*(1-u)
      y=664-265*z
      colorpath(c,arch(x,y,136,1124,107),c1)
      colorpath(c,arch(x,y+43,84,1124,86),c3)
      colorpath(c,arch(x,y+88,27,1124,76),b)
      colorpath(c,arch(x+66,802+121*z,136,1124,73),a)
      colorpath(c,arch(x+66,859+114*z,61,1124,73),b)
    if variant==2:
     # One tapered waving engraving, each culm reaching the deck.
     for i in range(18):
      x=-28+i*54
      peak=427+38*sin(i*.88+.32)+60*cos(i*.44+.72*v+1)
      xw=(35+120*v)*sin(.49*i)
      contour=path((x,peak),(x+34,peak+42,x+42,peak+96,x+40,peak+130),
                   (x+41,peak+272,x-76+xw,764,x-68,1112),(x-123,1112),
                   (x-134,774,x-6,peak+217,x,peak))
      colorpath(c,contour,c3 if i%2 else c1)
    if variant==3:
     with local(c,119,901,rot=165+24*v):
      disk(c,0,0,449,c3)
      fan(c,0,0,500,0,pi/14,c1,c4,14)
      disk(c,0,0,153,b)
      disk(c,0,0,114,c1)
      disk(c,0,0,60,c3)
    if variant==4:
     with local(c,75,741,rot=165+24*v):
      disk(c,0,0,311,c3)
      fan(c,0,0,320,0,pi/18,c1,c2,18)
      disk(c,0,0,115,b)
     for y in (1054,1078):
      line(c,0,y,494,y,c1,10)
    if variant==5:
     with local(c,80,855,rot=165+24*v):
      disk(c,0,0,391,c3)
      with clip(c,sk.Path().addCircle(0,0,389)):
       for i in range(-6,7):
        x=i*68; t=i%3
        colorpath(c,arch(x,-400+60*t,42,400,23),c1)
      disk(c,0,0,151,c4)
      disk(c,0,0,127,b)
      disk(c,0,0,99,c2)
def compare(c,f):
 v=f%10
 f=1269
 canvas(c,BOOK)
 revival(c,f,BERRY)
 wall(c,f,v)
 with clip(c,portal_mask(f)):
  canvas(c,PINK)
  rising(c,f,1,704)
  event_below(c,f)
