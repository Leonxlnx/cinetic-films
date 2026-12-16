"""The single repaired date returns to its original placement."""
from lifter import *
GALE=0x663ade
MANGO=0xff852f
MELON=0xff6a48
LIME=0xfaed92
def head_mask(f):
 g=display(P8,140,450,-.023)
 l,t,r,b=g.piece('ink').ink
 w=(r-l)+116
 cx=984+(l+r)/2
 left=blend(cx-w*.5,-410,move(f,1100,1117,1.32))
 right=blend(cx+w*.5,2260,move(f,1104,1121))
 top=blend(156,-320,move(f,1103,1119))
 bottom=blend(372,1430,move(f,1112,1145,1.38))
 return surround((left+right)*.5,(top+bottom)*.5,right-left,bottom-top,-177*hump(f,1112,1144))
def articulated(c,f):
 # As the right swatch spreads under the line, it prints the phrase in
 # reverse. Its final 'the' is held across the two different lines.
 paintroller(c,f)
 if f>1100:
  with clip(c,head_mask(f)):
   canvas(c,FIXED.ink)
   g=display(P8,140,450,-.023)
   flat(c,g.piece('Huekin deepens the').path,BOOK,936,264)
   flat(c,g.piece('ink').path,BOOK,984-48*move(f,1104,1113,1.51),264)
def revival(c,f,col):
 old=display(P8,140,450,-.023)
 g=display(P9,140,450,-.023)
 x0,y0=old.piece('the').anchor()
 x1,y1=g.piece('the').anchor()
 ax=936+x0-x1;ay=264+y0-y1
 x=blend(ax,960,move(f,1114,1149,1.35))
 y=blend(ay,178,move(f,1124,1167,1.45))
 z=blend(1,.94,move(f,1142,1176,1.4))
 with local(c,x,y,z):
  colorpath(c,g.piece('until the').path,col)
  for part,t in (('date',1118),('stands',1129),('out.',1140)):
   if f<=t:continue
   p=g.piece(part)
   # Reveal each word from its own baseline as there is room for it.
   dy=g.h*(1-openup(f,t,t+15,2.52))
   l,T,r,b=p.ink
   with clip(c,(l-5,T-8,r+8,b+3)):
    with local(c,0,dy):colorpath(c,p.path,col,blur=dy*.084)
def portal_mask(f):
 u=move(f,1117,1150,1.6)
 # First the short cove moves up over the slider. It then draws the wide
 # opening that the repaired date will occupy.
 v=move(f,1185,1232,1.36)
 x=blend(PINX,960,u)
 y=blend(567,319,u)-15*v
 w=blend(66,2770,u)-(2770-1566)*v
 h=blend(663,1351,move(f,1117,1134,1.48))
 r=blend(14,329,u)+126*v
 return arch(x,y,w,h,r)
def band_colors(c,f):
 # The printed arches at each margin share the geometry of the original.
 u=move(f,1185,1232,1.42)
 v=move(f,1204,1296,1.51)
 t=move(f,1274,1325,1.44)
 block(c,0,304,1920,1081,PERI)
 block(c,0,304,810,1081,POP)
 arch_art(c,159,PINK)
 # Slip the grooves of the engraved O around the curved edges of the hall.
 for d in (-1,1):
  with local(c,0 if d<0 else 1920,0,-d,sy=1):
   with clip(c,(-1,304,656,1082)):
    dr=sk.Path()
    for i in range(-1,12):
     q=i/10
     angle=-.5+.8*v
     x=37+i*51+142*(1-u)-67*v
     y=558-138*cos(q*pi+angle)-32*u+146*t
     col1,col2=(MELON,MANGO) if d<0 else (GALE,0x936cf3)
     if i%2==0:
      cap=coved(x-287,y,x+51,1167,215,342,'ne')
      colorpath(c,cap,col1)
     else:
      cap=coved(x-287,y,x+51,1167,184,309,'ne')
      colorpath(c,cap,col2)
     low=y+44+54*(1-sin(q*pi-v))
     colorpath(c,coved(x-85,low,x+31,1168,154,229,'ne'),CORN if d<0 else PERI)
def event_below(c,f):
 u=move(f,1186,1236,1.33)
 v=move(f,1201,1247,1.42)
 z=move(f,1216,1266,1.52)
 with clip(c,(352,408,1568,558)):
  lettering_lock(c,960,500-178*(1-u),65,BERRY,PINK,1-1.6*move(f,1182,1308,1.3))
 if v>0:
  line(c,960-419*v,848,960+419*v,848,BERRY,2.2,.69*v)
 if z>0:
  with clip(c,(450,879,1470,968)):
   y=919+92*(1-z)
   inline(c,GALLERY,48,541,y,BERRY,500,-.014,align=0,a=s(z,.21,.56))
   inline(c,'11 am to 5 pm',48,1379,y,BERRY,479,-.015,align=1,a=s(z,.21,.56))
def room(c,f,shade=1):
 if f<1141:paintroller(c,1110)
 else:canvas(c,FIXED.ink)
 cover=head_mask(f)
 with clip(c,cover):
  canvas(c,FIXED.ink)
  revival(c,f,BOOK)
 if f>1184:
  colonnade(c,move(f,1185,1232,1.42),move(f,1204,1296,1.51))
  v=move(f,1184,1216,1.38)
  # The top of the original quick proof is back in exact registration.
  with clip(c,coved(-387,-520,-165+2570*v,304,433,283,'se')):
   canvas(c,BOOK)
   revival(c,f,BERRY)
 port=portal_mask(f)
 if f>1117:
  with clip(c,port):
   canvas(c,PINK)
   if f>1138:rising(c,f,shade,704,develop=True)
   if f>1186:event_below(c,f)
def press(c,f):
 if f<1100:hold(c,f)
 elif f<1114:articulated(c,f)
 else:room(c,f)
