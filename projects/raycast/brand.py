"""Wefto identity.

The three equally spaced sloping stitches are the two fixed endpoints and a
single sample of the repeating middle. A separated dot caps that shorter
stitch. The same geometry is used in the control handles, seams and ball
catching the last beat. The display lettering is drawn here, independent of
the text family.
"""
from paint import *
from dataclasses import dataclass

# Brand sRGB
PEN=0x1d1d2b
CREAM=0xfff3db
CLOUD=0xfffcf6
FLAME=0xf75243
TAPE=0x3157ec
LILAC=0xd0cefb
MINT=0xbde9cf
PINE=0x166a47
APRIL=0xffb573
SHELL=0xffd5c9
TURF=0x72BB79
ICE=0xD4EAFC
FAMILY='plusjakartasans'
LETTER_WEIGHT=505

# Union extents of the symbol at 100 px. All endpoints are round.
EDGE=12.25
HOP=34.0
DIP=22.5
DY=100-2*EDGE
HYP=hypot(DIP,DY)
SPACE=HOP*DY/HYP
THETA=degrees(atan2(DIP,DY))
SW=2*HOP+2*EDGE+DIP
spine=(-DIP/HYP,DY/HYP)
def stroke(n,fraction=0):
 x=EDGE+HOP*n+DIP;y=EDGE
 return (x+spine[0]*SPACE*fraction,y+spine[1]*SPACE*fraction,x-DIP,y+DY)
STITCHES=tuple(stroke(i,i==1) for i in range(3))
POINT=stroke(1)[:2]

def stitch(c,i,k=FLAME,kick=0.):
 a,b,u,v=STITCHES[i]
 if i==1:
  a+=kick*spine[0]
  b+=kick*spine[1]
 line(c,a,b,u,v,2*EDGE,k)
def symbol(c,x,y,z=1,k=FLAME,point=True):
 with move(c,x,y,z):
  for i in range(len(STITCHES)):stitch(c,i,k)
  if point:dot(c,*POINT,EDGE,k)
def stroke_path(p,w):
 q=P()
 ink(WHITE,1,w).getFillPath(p,q)
 return q
def convert(p,x,y,z=1,rot=0):
 m=sk.Matrix()
 m.setRotate(rot,0,0)
 m.postScale(z,z)
 m.postTranslate(x,y)
 t=P(p)
 t.transform(m)
 return t
def holes(*paths):
 p=P()
 for q in paths:p.addPath(q)
 p.setFillType(sk.PathFillType.kEvenOdd)
 return p
def circle(x,y,r):
 return P().addCircle(x,y,r)
def logotypes(version=0):
 # The foot of the W and the central notch pick up the stitch angle.
 if version==0:
  w=svg('M0 24 H10 L22.2 65.6 L34 24 H45.5 L57.7 65.6 L69.5 24 H79.5 L63.1 78 H52 L39.8 37.6 L27.7 78 H16.6 Z')
 elif version==1:
  w=svg('M0 24 H10.1 L21.8 65.6 L34 24 H45.4 L57.4 65.6 L69.4 24 H79.4 L64.4 73.1 Q62.7 78 57.7 78 Q52.7 78 51.1 73.1 L39.8 36.3 L28.3 73.1 Q26.9 78 22 78 Q17.1 78 15.5 73.1 Z')
 elif version==2:
  w=stroke_path(path([(5,28),(17.9,69.9),(20.8,78,23.3,69.8),(37.9,29.9),(40,25,42.1,29.9),(56.7,69.8),(59.2,78,62.1,69.9),(75,28)]),9.2)
 else:
  w=svg('M0 24 H10.3 L22.1 65.8 L34.2 24 H45.1 L56.8 65.8 L69.1 24 H79.3 L62.2 78 H51.7 L39.7 37.8 L27.7 78 H16.6 Z')
 # Clear aperture, low crossbar and short terminals.
 e=holes(svg('M53 54 H9.6 C10.4 64.5 17.4 71 27.1 71 Q38.6 71 43.1 61.6 L51.6 64.5 C47.5 74 38.8 79.4 27 79.4 C11.1 79.4 0 67.7 0 51.1 C0 34.8 11.6 22.6 27.1 22.6 C43.3 22.6 53.1 34 53.1 49.4 Q53.1 51.8 53 54 Z'),
          svg('M9.9 46.7 H43.6 C42.4 36.4 36.5 30.9 26.9 30.9 Q12.8 30.9 9.9 46.7 Z'))
 if version!=3:
  ft=svg('M0 24 H9 V19 C9 6.3 15.5 0 28.9 0 H33.5 V8.5 H29.8 Q18 8.5 18.5 19.3 V24 H44 V9.8 H53.5 V24 H69 V32.3 H53.5 V60 Q53.5 69.5 62.7 69.5 H69 V78 H62.2 Q44 78 44 60 V32.3 H18.5 V78 H9 V32.3 H0 Z')
 else:
  ft=svg('M0 24 H9 V19 C9 6.3 15.5 0 28.9 0 H35 V8.5 H29.8 Q18 8.5 18.5 19.3 V24 H33 V32.3 H18.5 V78 H9 V32.3 H0 Z M37 24 H46 V10 H55.5 V24 H71 V32.3 H55.5 V60 Q55.5 69.5 64.7 69.5 H71 V78 H64.2 Q46 78 46 60 V32.3 H37 Z')
 o=holes(circle(28.3,51,28.3),circle(28.3,51,19.1))
 return ((0,w),(82,e),(138,ft),(211.5+(version==3)*2,o))

@memo(8)
def types(version=1):
 return tuple(convert(p,x,0)for x,p in logotypes(version))
@memo(8)
def name(version=1):
 return holes(*types(version))
@memo(8)
def bounds(version=1):
 b=name(version).computeTightBounds()
 return b.width(),b.height()
@dataclass(frozen=True)
class Mark:
 # offsets in 100 px symbol units, relative to the sign's upper-left corner
 version:int=1
 em:float=1.
 gap:float=27
 @property
 def opening(self):return SW+self.gap
 @property
 def span(self):return self.opening+bounds(self.version)[0]*self.em
 @property
 def rise(self):return 50-bounds(self.version)[1]*self.em/2
 def corners(self,x,y,size):
  return x-.5*size*.01*self.span,y-.5*size,size*.01
 def draw(self,c,x,y,size,k=FLAME,b=PEN):
  with move(c,*self.corners(x,y,size)):
   symbol(c,0,0,1,k)
   with move(c,self.opening,self.rise,self.em):shape(c,name(self.version),b)

SIGN=Mark()
def say(c,t,x,y,z=64,k=PEN,wt=LETTER_WEIGHT,ls=-.035,o=1,align=.5):
 return label(c,t,x,y,z,k,align,o,FAMILY,wt,ls,exact=True)
def lettering(t,z=64,wt=LETTER_WEIGHT,ls=-.035):
 p,l,m=run(t,FAMILY,wt,ls)
 b=p.computeTightBounds()
 return convert(p,-b.left()*z/m,-b.centerY()*z/m,z/m)
def span(t,z=64,wt=LETTER_WEIGHT,ls=-.035):
 return lettering(t,z,wt,ls).computeTightBounds().width()

if __name__=='__main__':
 s,c=dest(W,H,CREAM)
 for i in range(4):
  x=480+i%2*960;y=240+i//2*540
  m=Mark(i)
  m.draw(c,x,y,137);m.draw(c,x,y+142,39)
  for g in types(i):
   print(i,g.computeTightBounds(),flush=True)
 write_snapshot(s,D/'proof/identity-refine.png')
