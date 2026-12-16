"""A crossbar becomes a contrast seam. It changes words and colors without moving type off-axis."""
from rose import *
def anchor_e():
 l=display(P3,123,448,-.023)
 name=l.piece('Huekin')
 x=960-(name.ink[0]-1.39*(name.ink[3]-name.ink[1])+l.right)/2
 y=540-(name.ink[1]+name.ink[3])/2
 px,py=l.piece('e',3).anchor()
 return x+px,y+py
OLD_E=anchor_e()
def surround(x,y,w,h,skew,tip=0):
 left=x-w/2;right=x+w/2
 peak=min(w*.38,h*.46)
 a=left+peak;b=right-peak
 skew=copysign(min(abs(skew),.14*h,.17*w),skew)
 hi=y-h*.5;lo=y+h*.5
 d=(b-a)*.53
 # End curves are part of the transfer, shaped like the squared outside
 # and scooped inside of the double h. There is no independent outline.
 return path((left,y+h*.5+skew),(left,y-h*.5+peak+skew),
  (left,y-h*.5+.38*peak+skew,left+peak*.37,y-h*.5+skew,a,y-h*.5+skew),
  (a+d,hi+skew,b-d,hi-skew,b,hi-skew),(right,hi-skew),
  (right,lo-peak-skew),(right,lo-.40*peak-skew,right-.39*peak,lo-skew,b,lo-skew),
  (b-d,lo-skew,a+d,lo+skew,a,lo+skew))
def crossover(f):
 # The arriving e owns its counterpart's crossbar on the change. The change
 # in type size and optical center follows only after that shared exposure.
 size=123.
 g=display(P4,size,448,-.023)
 a,b=g.piece('e',1).anchor()
 q=move(f,360,387,1.53)
 return g,blend(OLD_E[0]-a,960,q),blend(OLD_E[1]-b,540,q),1+q*.087
def crossbar_study(c,f):
 canvas(c,BERRY)
 reassure=lambda:reassurance_line(c,f)
 if f<301:return reassure()
 x,y=OLD_E
 y-=3.9
 u=move(f,304,339,1.56)
 w=blend(36,2730,u)
 h=key(f,[(300,7.2),(313,8.5),(321,34),(334,566),(350,1822)],move)
 slit=surround(x,y,w,h,28*hump(f,309,346))
 under=surround(x,y,w*1.03,h+44*hump(f,308,348),34*hump(f,309,346))
 start=333;end=356
 if f<end:
  colorpath(c,under,OLD)
  colorpath(c,slit,PINK)
  reassure()
  with clip(c,slit):
   reassurance_line(c,f,BERRY,BERRY)
 # Start the change inside the e of text. One new e is in permanent register.
 if f>=start:
  p=move(f,start,end,1.86)
  g,px,py,z=crossover(f)
  def second():
   canvas(c,PINK)
   g.ink(c,px,py,BERRY,z=z)
  if p>=.9999:second()
  else:
   mask=surround(x,y,blend(55,2710,p),blend(72,980,p),-33*hump(f,start,end))
   with clip(c,mask):second()
def changing_study(c,f):
 text,x,y,z=crossover(f)
 def speak(col):
  text.ink(c,x,y,col,z=z)
 layers=[]
 # The central aperture is an exact upside-down match. Space between shoulders
 # is set in units of measured log luminance separation.
 families=[Pair(BERRY,PINK),Pair(SPRUCE,POOL),Pair(BOOK,IRIS),Pair(BERRY,CORN),Pair(BERRY,BOOK)]
 # Roll pigments in from the two ends of the phrase, each one holding until
 # the next one is already at its fastest.
 for i,(scheme,start,duration) in enumerate(zip(families[1:],[358,384,410,438],[39,34,32,31])):
  if f<=start:break
  q=move(f,start,start+duration,1.5)
  width=320+260*scheme.space
  dx=blend(-width,2360+width,q)
  dy=blend(1320,-140,q)
  if i%2==0:
   p=coved(-181,-845,dx,1490,width,1220,'se')
  else:
   p=coved(1920-dx,-360,2500,2150,width,1180,'nw')
  layers.append((p,scheme))
 cutout(c,families[0],layers,speak)
def crossbar(c,f):
 canvas(c,BERRY)
 x,y=OLD_E
 phase=move(f,307,345,1.66)
 width=24+2560*phase
 h=8.5+1960*move(f,308,345,1.38)
 tip=surround(x,y-4,width,h,188*hump(f,310,351))
 reassurance_line(c,f)
 with clip(c,tip):
  canvas(c,PINK)
  reassurance_line(c,f,BERRY,BERRY)
def shutter(f,go,stop,x,y,side,scheme):
 # Map both arch pressures to the same logarithmic luminance measure
 # as the live pair control. A dark/light reversal turns the stroke over.
 u=move(f,go,stop,1.66)
 w=(480+2880*scheme.space)*u+1300*push(f,go+11,stop,2.1)
 h=(1120+1460*scheme.space)*move(f,go-4,stop-3,1.35)
 # Keep the first hint of the shoulder at the same aspect as the mark.
 # Otherwise the leading edge is a hairline for the first two exposures.
 h/=pow(1+(h/max(.01,w*1.52))**4,.25)
 px=x+side*ease(f,go,stop,-47,123)
 return surround(px,y,w,h,side*230*hump(f,go,stop))
def changing(c,f):
 text,x,y,z=crossover(f)
 def speak(col):text.ink(c,x,y,col,z=z)
 strokes=[]
 for i,(start,stop,center,col) in enumerate([(359,402,(522,693),Pair(SPRUCE,POOL)),
                                           (380,422,(1467,430),Pair(BOOK,IRIS)),
                                           (404,452,(1047,520),Pair(BERRY,CORN)),
                                           (435,473,(720,593),Pair(BERRY,BOOK))]):
  if f<=start:break
  p=shutter(f,start,stop,*center,1 if i%2==0 else -1,col)
  strokes.append((p,col))
 cutout(c,HIGH,strokes,speak)
def pulse(c,f):
 if f<300:begin(c,f)
 elif f<354:crossbar(c,f)
 else:changing(c,f)
