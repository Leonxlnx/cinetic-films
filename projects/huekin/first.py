"""The pink search. A single bright choice crosses the sentence and costs a date."""
from shows import *
P1='You found the perfect pink.'
P2='And lost the date.'
P3='Huekin keeps text readable'
P4='as your palette changes.'
def thumb(c,x,y,col,size=1,a=1,ink=BOOK):
 with local(c,x,y,size):
  disk(c,0,3.8,25,NIGHT,a*.185)
  disk(c,0,0,25.7,NIGHT,a*.32)
  disk(c,0,0,24,ink,a)
  disk(c,0,0,16.3,col,a)
def tint_ticks(c,x,y,w,p,fill,ink,a=1,stops=40):
 l=x-w*.5
 for i in range(stops+1):
  u=i/stops
  dx=abs(u-p)
  extent=19 if i%5==0 else 8
  if dx<.05:extent+=12*s(dx,.05,0)
  line(c,l+w*u,y,l+w*u,y+extent,ink,1.8,a*(.65 if i%5==0 else .38))
def scope(c,x,y,val,ink=BOOK,inner=BERRY):
 # Tactile sampling point. The swatch is exactly the current fill.
 with local(c,x,y):
  disk(c,0,0,27,inner,1,3)
  disk(c,0,0,21,ink,1,2.7)
  disk(c,0,0,14,val)
  for i in range(4):
   with local(c,rot=i*90):line(c,0,33,0,41,inner,3.3)
def walk(c,f):
 g=display(P1,137,436,-.022)
 def words(col):
  z=key(f,[(0,1.27),(18,1.12),(38,1.),(114,1.)])
  with local(c,960,530+8*s(f,39,62),z):
   g.sequence(c,f,0,0,col,['You','found','the perfect','pink.'],[-22,-.1,13,31],dur=14,lead=7,dist=89,mode='film')
  return g
 return words
def fill_ruler(c,f,x,y,w,position,colors,a=1):
 grad=linear_fill((x-w/2,y,x+w/2,y),colors)
 block(c,x-w/2,y-8,x+w/2,y+8,grad,8,a)
 color=colors[-1]
 q=position*(len(colors)-1)
 i=min(len(colors)-2,max(0,int(q)))
 color=change(colors[i],colors[i+1],q-i)
 thumb(c,x-w/2+w*position,y,color,.92,a)
def opening(c,f,style=0):
 pen=walk(c,f)
 q=s(f,1,80);p=move(f,13,66,1.78)
 tick=s(f,58,87)
 if style==0:
  # 'You' starts in the notch of the H. Its inverted shoulder and stem grow
  # down and across the actual letterforms until the second color takes over.
  layers=[]
  left=key(f,[(0,1488),(22,1127),(42,246),(63,-211),(102,-211)],move)
  top=key(f,[(0,328),(24,120),(51,-62),(80,-210),(102,-140)],move)
  o=coved(left-216,top-66,2140,1190,810,555)
  layers.append((o,Pair(NIGHT,POP)))
  q=key(f,[(0,0),(14,.07),(34,.48),(62,1),(83,1)])
  p=coved(left,top,2090,1190,685,588)
  layers.append((p,HIGH))
  rev=key(f,[(0,590),(12,593),(37,-43),(52,-570)])
  layers.insert(0,(coved(-330,-220,rev,708,459,522,'se'),Pair(BERRY,LIGHT)))
  layers.insert(1,(coved(-430,-310,rev-97,627,386,380,'se'),Pair(BERRY,PERI)))
  cutout(c,LOW,layers,pen)
  q=s(f,53,76)
  if q>.01:
   with group(c,q):
    fill_ruler(c,f,960,715,348*q,.75*openup(f,54,93,1.8),[0xe9a7ef,0xfd8ee6,0xff85be,PINK,0xff9d91])
 elif style==1:
  w=key(f,[(0,1040),(12,1275),(32,1750),(46,1910),(69,2210),(99,2500)])
  top=key(f,[(0,257),(25,208),(55,68),(88,-315)])
  p=arch(960,top,w,1170,w*.265)
  a=arch(960,top-140,w+280,1170,w*.279)
  b=arch(960,top-281,w+505,1170,w*.285)
  cutout(c,Pair(BOOK,BERRY),[(b,Pair(BOOK,OLD)),(a,Pair(BERRY,0xff6ba5)),(p,HIGH)],pen)
  panel_tilt(c,f,w)
 else:
  # A measured lightness band sweeps through the sentence on an S.
  x=ease(f,-5,83,2448,-1180)
  schemes=[Pair(BOOK,BERRY),Pair(BOOK,0x851654),Pair(BERRY,0xff73a4),HIGH]
  layers=[]
  for i,scheme in enumerate(schemes[1:]):
   xl=x+(i-1)*312
   v=notch(xl-380,xl+380,1320,-390,False,.81)
   layers.append((v,scheme))
  cutout(c,schemes[0],layers,pen)
  if f>=52:panel_tilt(c,f,1600)
def panel_tilt(c,f,w):
 q=s(f,39,63)
 if q>0:
  u=s(f,57,90)
  with group(c,q):
   t=355*openup(f,38,69)
   fill_ruler(c,f,960,757,t,.25+.5*u,[0xe9a7ef,0xfd8ee6,0xff85be,PINK,0xff9d91])
def event_under(c,f):
 canvas(c,BOOK)
 word=display(P2,136,445,-.022)
 word.sequence(c,f,960,181,BERRY,['And lost','the date.'],[111,126],dur=12,dist=50,mode='close')
 a=s(f,159,195)
 state=FIRST.towards(LOST,a)
 ink,bg=state
 x=960
 # Canopy, the date and a graduated pink selector on the same axis.
 block(c,0,330,1920,1080,PERI)
 block(c,0,330,810,1080,POP)
 colorpath(c,coved(-650,330,940,1160,751,727,'ne'),0xffcd6d)
 colorpath(c,coved(888,330,2660,1160,730,723,'nw'),0x64208e)
 p=arch(960,330,1450,1140,461)
 colorpath(c,p,bg)
 with clip(c,p):
  lettering_lock(c,960,503,64,ink,bg,s(f,117,185))
  write(c,DATE,137,960,703,ink,455,-.019)
  fill_ruler(c,f,960,912,454,a,[OLD,0xb04778,PINK])
 return state
def option(c,f,mode=0):
 if f<111:opening(c,f,mode)
 else:event_under(c,f)
if __name__=='__main__':
 p=Plate(1380,1020)
 for j in range(4):
  for i in range(3):
   with local(p.c,640*i,360*j,1/3):
    with clip(p.c,(0,0,1920,1080)):
     option(p.c,[0,24,49,82][j] if i<2 or j<3 else 139,i)
 p.save('boards/open-study.jpg')
