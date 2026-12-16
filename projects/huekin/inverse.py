"""The crossbar transfers the protected role. The other end becomes the proof."""
from cuts import *
LEFT=119
RIGHT=1920-LEFT
HALF=94
TX=844
BX=1076
def rewrite_time(f):
 if f<1551:return WHITE
 u=move(f,1554,1650,1.136)
 return WHITE.towards(PAPER,u)
def underline(f):
 u=move(f,1368,1394,1.48)
 v=move(f,1385,1426,1.52)
 t=move(f,1381,1413,1.40)
 w=move(f,1395,1428,1.39)
 # The source of the white swatch is exactly the word white.
 x1=blend(613,LEFT,v); x2=blend(x1,1001,u)
 x2=blend(x2,960,v)
 y=blend(619,704,t)
 h=blend(4,HALF,v)
 x3=blend(x2,RIGHT,w)
 h2=w*HALF
 return x1,x2,x3,y,h,h2
def lower_path(f,bar_y):
 u=move(f,1551,1606,1.38)
 v=move(f,1561,1611,1.54)
 a=960
 b=RIGHT+255*move(f,1551,1593,1.38)
 top=bar_y-HALF
 base=bar_y+HALF
 if u==0:return coved(a,top,b,base,89,89,'se')
 cx=blend(a,-190,v)
 landing=blend(a,32,move(f,1677,1694,1.43))
 cx=min(cx,landing)
 by=blend(base,1398,u)
 rad=89+227*u
 ry=base+156*u
 # The field widens into the page without a kink at the old corner.
 return path((a,top),(b,top),(b,by-rad),
  (b,by-(1-K)*rad,b-(1-K)*rad,by,b-rad,by),
  (cx,by),(cx,ry),
  (cx,ry-92*u,landing-134*v,base,landing,base),(a,base))
def pairbar(c,f):
 if f<=1368:return
 x1,x2,x3,y0,h,h2=underline(f)
 y=y0-213*move(f,1540,1587,1.36)
 pair=rewrite_time(floor(f+.5));a,b=pair
 tx=TX
 away=move(f,1677,1693,1.51)
 x1=blend(x1,x2,move(f,1684,1704,1.47))
 fe=s(f,1400,1429)
 bg=s(f,1414,1443)
 transfer=move(f,1484,1520,1.51)
 contact=hump(f,1500,1526)
 if x2>x1:
  w=89*s(f,1389,1426)
  left=coved(x1,y-h,x2,y+h,w,w,'nw')
  colorpath(c,left,BLANC)
 if x3>x2 and h2>0:
  if f<1456:
   right=coved(x2,y-h2,x3,y+h2,max(1,h2*.95),max(1,h2*.95),'se')
  else:right=lower_path(f,y)
  colorpath(c,right,b)
  with clip(c,right):
   with clip(c,(x2,y-59,x3,y+59)):
    col=BLANC if p_passes(pair) else dark_or_light(b)
    if bg and away<1:
     j=y-108*away
     icon(c,'base',1176+33*(1-bg),j,col,47,bg)
     inline(c,'Background',47,1218+29*(1-bg),j,col,507,-.018,0,a=bg)
     inline(c,web(b),47,1726+49*(1-bg),j,col,456,-.019,1,a=bg,num=True)
 if fe and away<1:
  with clip(c,(x1,y-59,x2,y+59)):
   j=y+108*away
   icon(c,'T',281-25*(1-fe),j,TEXT,47,fe)
   inline(c,'Text',50,338-21*(1-fe),j,TEXT,504,-.016,0,a=fe,body=47)
   inline(c,web(a),50,705-20*(1-fe),j,TEXT,458,-.019,1,a=fe,num=True,body=47)
 # One pin. Exchange the held role as the two centers meet the same stem.
 def socket(x,color,v,ink):
  with clip(c,(x1,y-59,x3,y+59)):
   with local(c,x,y+123*away*(1 if x==TX else -1),1-.10*contact):
    block(c,-55,-55,55,55,ink,23,.34*v,2.7)
    if v>.001:
     with group(c,v):icon(c,'pin',0,0,ink,55,change=0)
 if fe>0:socket(TX,BLANC,fe,TEXT)
 if bg>0:
  socket(BX,b,bg,BLANC if p_passes(pair) else dark_or_light(b))
  x=blend(BX,TX,transfer)
  pin_y=y-59*hump(f,1484,1520)+9*contact+123*away
  with clip(c,(x1,y-(130 if away==0 else 59),x3,y+(85 if away==0 else 59))):
   with group(c,bg):
    with local(c,x,pin_y,1-.09*contact):
     block(c,-55,-55,55,55,DUSK,23)
     block(c,-55,-55,55,55,BLANC,23,hump(f,1484,1520),4)
     icon(c,'pin',0,0,blend_color(b,BLANC,transfer),55,change=1-.93*hump(f,1484,1520))
 if 1578<f<1710:
  show=move(f,1578,1599,1.33)
  with clip(c,(780,y+110,1140,y+251)):
   readout(c,960,y+184-123*(1-show),pair,1.14)
def p_passes(p):return p.value>=4.5
def blend_color(a,b,t):return glide(a,b,t)
def lettering_question(c,f):
 canvas(c,DUSK)
 u=move(f,1374,1416,1.44)
 y=540-174*u
 g=headline()
 flat(c,g.piece('white').path,BLANC,960,y)
 flat(c,g.piece('Want').path,LIGHT,960,y)
 flat(c,g.piece('lettering?').path,LIGHT,960,y)
 pairbar(c,f)
def snap(c,f):
 canvas(c,DUSK)
 g=display(P11,225,452,-.022)
 old=headline().piece('i')
 q=g.piece('i')
 Z0=(old.ink[3]-old.ink[1])/(q.ink[3]-q.ink[1])
 u=move(f,1464,1488,1.27)
 scale=blend(Z0,1,u)
 x=blend(960+old.anchor()[0]-q.anchor()[0]*Z0,TX-q.anchor()[0],u)
 y=blend(366+old.anchor()[1]-q.anchor()[1]*Z0,366,u)-127*move(f,1540,1577)
 with local(c,x,y,scale):
  colorpath(c,q.path,BLANC)
  for part,start in [('P',1464),('n',1466),('it.',1472)]:
   if f<=start:continue
   p=g.piece(part)
   h=1-openup(f,start,start+16,2.23)
   with clip(c,(p.ink[0]-7,p.ink[1]-3,p.ink[2]+7,p.ink[3]+3)):
    with local(c,0,h*173):colorpath(c,p.path,BLANC,blur=h*4)
 # A single stroke shows that the chosen lettering is going to be held.
 w=move(f,1471,1500)
 rev=move(f,1495,1526)
 if w>rev:
  line(c,TX,blend(472,644,rev),TX,blend(472,644,w),BLANC,6.1)
 pairbar(c,f)
def release_mask(f):
 # The background spreads from its own control to the exact word above.
 g=display(P12,135,452,-.022)
 l,t,r,b=g.piece('background').ink
 u=move(f,1666,1689,1.47)
 v=move(f,1687,1718,1.53)
 x1=blend(960,l+888,u)-765*v
 x2=blend(1272,r+1032,u)+941*v
 y1=blend(397,t+158,u)-327*v
 y2=blend(397,1214,move(f,1688,1708))
 radius=142*u+226*v
 return coved(x1,y1,x2,y2,radius,radius,'nw')
def restored_date(c,f):
 p=rewrite_time(f)
 q=move(f,1684,1721,1.36)
 text=display(DATE,141,475,-.02)
 with local(c,960,862-169*q,1+.276*q):
  for w,start in (('Sunday,',1607),('May 16',1615)):
   if f<=start:continue
   g=text.piece(w)
   k=1-openup(f,start,start+20,2.38)
   l,t,r,b=g.ink
   with clip(c,(l-5,t-6,l+(r-l+6)*(1-k),b+3)):
    with local(c,23*k,0):colorpath(c,g.path,p.ink,blur=4*k)
def darker(c,f):
 canvas(c,DUSK)
 pairbar(c,f)
 if f>1666:colorpath(c,release_mask(f),PAPER.field)
 g=display(P12,135,452,-.022)
 # The phrase is set in the protected color, the editable role underneath it.
 y=blend(239,221,move(f,1551,1587))+141*move(f,1687,1722)
 g.sequence(c,f,960,y,BLANC,['The','background','adjusts.'],[1546,1555,1569],dur=15,lead=9,dist=39,mode='rise')
 restored_date(c,f)
def inverse(c,f):
 if f<1355:incision(c,f)
 elif f<1464:lettering_question(c,f)
 elif f<1551:snap(c,f)
 else:darker(c,f)
