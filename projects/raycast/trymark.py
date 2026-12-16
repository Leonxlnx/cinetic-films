"""Independent identity drawings. Standalone stationary type specimen."""
from dachshund import *

SIENNA=0xf85743
DEEP=0x1d1c28
CANVAS=0xfff4dd
COOL=0x3054ec
WARM=0xff8a30
VINE=0x116c42
MINT=0xc4e5bf
LILAC=0xcecafa
def icon(c,x,y,side,k=SIENNA,index=0):
 with move(c,x,y,side/100,anchor=(50,50)):
  if index==0:
   for j in (0,44):
    shape(c,[(7+j,26),(24+j,79),(31+j,96,39+j,77),(54+j,31)],k,1,16)
   dot(c,51,9,10,k)
  if index==1:
   shape(c,[(5,20),(26,84),(50,20),(74,84),(95,20)],k,1,19)
  if index==2:
   for j in [0,45]:
    shape(c,[(4+j,26),(23+j,79),(25+j,86,31+j,86,34+j,78),(49+j,27)],k,1,16)
   dot(c,51,6,9,k)
  if index==3:
   shape(c,svg('M0 13H21L34 64L43 32L54 69Q51 88 34 88Q21 88 18 73Z M33 13H54L68 64L81 13H102L85 73Q80 88 68 88Q55 88 51 74Z'),k)
  if index==4:
   shape(c,svg('M0 14H23L35 60L43 32L53 72L50 81Q49 87 40 87H28Q20 87 18 80Z M30 14H53L66 59L78 14H101L84 80Q82 87 74 87H62Q55 87 53 80Z'),k)
  if index==5:
   for j in range(3):
    with move(c,14+31*j,50,1,18):
     rr(c,-10,-34+11*(j==1),20,68-11*(j==1),10,k)
   dot(c,51,10,10,k)
  if index==6:
   # W made from separated cap stripes. Intersections reserved.
   shape(c,svg('M0 19Q-2 12 6 12H16Q21 12 22 17L37 74L32 88H25Q19 88 18 82Z M36 19Q34 12 42 12H54Q58 12 59 17L74 74L69 88H62Q56 88 55 82Z M40 87L48 60L44 45L33 87Z M75 87Q81 87 83 81L99 18Q101 12 94 12H83Q78 12 77 17L68 48L78 82Z'),k)
  if index==7:
   # W and sloping inner weft.
   shape(c,svg('M2 32 Q-3 17 10 14 L19 12 L34 62 L42 39 L52 75 L49 86 H33 Q21 86 18 77Z M32 13 H55 L68 61 L81 12 L90 14 Q102 17 98 32 L82 77 Q79 86 67 86 H56 Z'),k)
  if index==8:
   # Two curves with jigsaw negative.
   shape(c,svg('M4 33 Q-3 7 11 7 Q20 7 23 19 L34 62 C37 76 41 78 49 82 C44 90 23 90 18 73Z M32 22 Q28 7 41 7 Q51 7 54 21 L64 59 Q66 71 69 60 L79 21 Q83 7 91 7 Q103 7 99 23 L84 73 Q81 87 66 87 Q50 87 47 74Z'),k)
  if index==9:
   # four angled pins
   for i in [0,2]:
    x0=i*23
    shape(c,[(x0+2,19),(x0+22,79),(x0+24,88,x0+27,79),(x0+46,19)],k,1,16)
   dot(c,24,24,9,k)
  if index==10:
   # Capped W with interrupted upstroke.
   shape(c,svg('M7 11 Q18 8 21 19 L38 82 C39 89 21 95 17 81 L0 25 Q-3 14 7 11 M38 11 Q48 8 52 20 L70 81 Q71 91 64 91 Q52 91 50 80 L33 28 Q29 14 38 11 M86 11 Q99 8 99 23 L83 80 Q81 90 77 90 L68 58 L78 18 Q80 13 86 11 M42 47 L48 69 L43 86 L37 64 Z'),k)
  if index==11:
   # Three joined / detached sloped bars.
   for i in [0,1,2]:line(c,3+31*i,22,18+31*i,79,20,k)
   for i in [0,1]:
    shape(c,[(27+31*i,82),(35+31*i,53),(41+31*i,76),(36+31*i,87),(27+31*i,87)],k)
if __name__=='__main__':
 s,c=dest(W,H,CANVAS)
 for i in range(12):
  x=185+i%3*615;y=130+i//3*256
  ff=('geist','dmsans','manrope','plusjakartasans')[i//3]
  icon(c,x,y,118,SIENNA,i)
  label(c,('wefto','Wefto','wefto')[i%3],x+94,y,106,DEEP,f=ff,wt=(525,505,555)[i%3],ls=-.044,opt=30,exact=True)
  center(c,ff+' '+str(i),x+156,y+109,24,DEEP,f='dmsans',wt=460)
 write_snapshot(s,D/'proof/identity-options.png')
