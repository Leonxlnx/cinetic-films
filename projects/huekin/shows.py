"""The Open Studios system. A warm-toned print language for three concrete placements."""
from hinge import *
DATE='Sunday, May 16'
EVENT='Open Studios'
GALLERY='Kiln Hall'
VERMILLION=0xff4c30
LOW=Pair(BOOK,BERRY)
HIGH=Pair(BERRY,PINK)
PORCELAIN=Pair(NIGHT,BOOK)
def exhibition_mark(c,x,y,sz,ink,rev,p=.0):
 # Cut grooves radiate out of the linocut O into the opposing S. Its rotation
 # is tied to the same artwork transformation used for the masthead.
 with local(c,x,y,sz/100,rot=-9*p):
  disk(c,0,0,50,ink)
  for i in range(-2,3):
   start=i*15
   with clip(c,sk.Path().addCircle(0,0,49)):
    with local(c,start,0,1,25*p):
     block(c,-3.6,-53,-.0+3.6,53,rev,4)
  block(c,-20,-20,20,20,rev,20)
def lettering_lock(c,x,y,size,ink,base,motion=0):
 t=typeset(EVENT,size,533,-.036)
 w=t.ink[2]-t.ink[0]
 d=size*.95
 exhibition_mark(c,x-(w+d*.23)/2,y,d,ink,base,motion)
 with local(c,x+(d+d*.23)/2,y+2):colorpath(c,t.path,ink)
def motifs(c,l,t,w,h,ink,rev,detail,phase=0,count=5):
 with local(c,l,t):
  with clip(c,(0,0,w,h)):
   d=min(w,h);r=d*.58
   block(c,0,0,w,h,rev)
   # Two engraved, tapered wall cuts. The surroundings never overlap the date.
   for i in range(count):
    q=i/(count-1)
    x=w*(.12+.85*q)-w*.25*phase
    y=h*(.12+.29*sin(q*pi+.6*phase))
    p=coved(x,y,x+w*.25,h*1.1,w*.26,h*.42,orient="nw")
    colorpath(c,p,ink if i%2==0 else detail)
    colorpath(c,coved(x+w*.07,y+h*.08,x+w*.3,h*1.1,w*.22,h*.37,'nw'),rev)
def arches(c,cx,cy,w,h,ink,field,phase=.0,spots=8):
 # A continuous run of portals in an event print.
 left=cx-w*.5;right=cx+w*.5
 top=cy-h*.5;bottom=cy+h*.5
 with clip(c,(left,top,right,bottom)):
  block(c,left,top,right,bottom,field)
  pitch=w/spots
  for i in range(-2,spots+3):
   mq=i+phase
   x=left+pitch*mq
   k=.5+.5*cos(.7*mq+phase)
   low=top+h*(.12+.27*k)
   colorpath(c,arch(x+pitch*.5,low,pitch*1.03,bottom+1,.75*h),ink)
   colorpath(c,arch(x+pitch*.5,low+.20*h,pitch*.45,bottom+1,.73*h),field)
def event(c,x,y,w,h,scheme,phase=0,mode=0,dark=True):
 # This is the actual gallery title used across all placements.
 a,b=scheme
 with local(c,x,y,w/1660,0,(830,h*1660/w*.5)):
  h=h*1660/w
  block(c,0,0,1660,h,b)
  write(c,EVENT,67,84,75,a,519,-.026,0)
  write(c,GALLERY,48,1576,73,a,470,-.018,1)
  line(c,86,143,1574,143,a,2.4)
  write(c,DATE,130,830,h*.593,a,462,-.018)
def doorway(c,x,y,w,h,pair,shift=0,analytic=1):
 ink,bg=pair
 p=arch(x,y-h*.5,w,y+h*.5,min(h*.63,w*.39))
 colorpath(c,p,bg)
 with clip(c,p):
  write(c,DATE,min(w*.106,h*.31),x,y+h*.14,ink,466,-.021)

def wall_tones(side,scheme=0):
 if scheme==0:
  return (POP,CORN,OLD,0xff4821,BOOK) if side<0 else (PERI,IRIS,0x211164,0x631ff0,POOL)
 if scheme==1:
  return (0xb7f0c2,POOL,0x00413a,0x008b6d,BOOK) if side<0 else (PINK,0xffd1c5,0xa12b55,0xfc6443,BOOK)
 if scheme==2:
  return (0x8e78fc,0x4c0ec2,0x230553,0xc0adff,0xd1ffa7) if side<0 else (0x56b873,PEAR,0x163f44,0x038d6d,BOOK)
 raise ValueError(scheme)
def colonnade(c,u,v,y0=304,scheme=0):
 # The O is scored with five parallel incisions. The same curved negatives
 # run through a wall behind the date in both the first and final prints.
 for d in (-1,1):
  a,b,dark,bright,high=wall_tones(d,scheme)
  with local(c,0 if d<0 else 1920,y0-304,-d,sy=1):
   with clip(c,(-1,304,961,1600)):
    block(c,-1,304,961,1601,a)
    colorpath(c,coved(-650,304,962,1602,751,727,'ne'),b)
    for i in range(8):
     x=-34+i*132
     phase=i*.46+.42*v+1
     z=sin(phase)+.17*(1-u)
     y=662-258*z+(1-u)*(191+34*i)
     colorpath(c,arch(x,y,136,1614,112),dark)
     colorpath(c,arch(x,y+47,83,1614,85),bright)
     colorpath(c,arch(x,y+94,27,1614,74),b)
     colorpath(c,arch(x+66,802+121*z,136,1164,73),a)
     colorpath(c,arch(x+66,859+114*z,61,1164,73),b)

