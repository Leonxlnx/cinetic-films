from studio import *
import vent
from vent import *
PAGES=('Media','Photo','Cut','Edit','Fusion','Color','Fairlight','Deliver')
def resolve_symbol(c,x,y,size):
 c.save()
 c.translate(x,y);c.scale(size/24,size/24)
 for _ in range(3):
  p=sk.Path();p.moveTo(0,-1.25)
  p.cubicTo(-1,-1.25,-4.4,-5.7,-4.4,-8.25);p.cubicTo(-4.4,-14.05,4.4,-14.05,4.4,-8.25)
  p.cubicTo(4.4,-5.7,1,-1.25,0,-1.25)
  c.drawPath(p,ink(WHITE));c.rotate(120)
 c.restore()
def page_icon(c,page,x,y,selected=True,size=1):
 c.save();c.translate(x,y);c.scale(size,size)
 un=0x75757a
 def pick(h):return h if selected else un
 if page=='Color':
  for i,t in enumerate([0xb7509d,0x775399,0x575ec8,0x338cb6,0x02af61,0xc0c642,0xe29d3f,0xe65745]):
   ang=(-111+45*i)*pi/180
   ring(c,9.8*cos(ang),9.8*sin(ang),2.33,pick(t))
  ring(c,0,0,2.4,pick(0x9e9c9b))
 elif page=='Edit':
  for xx,yy,w,k in [(-12,-6,9,0x6aadde),(-8,0,5,0x3c7dba),(-12,6,9,0x72b854),(3,-6,8,0x398ac2),(3,0,10,0x3c7dba),(3,6,11,0x75b652)]:
   grad(c,xx,yy-1.6,w,3.2,[pick(k+0x101010),pick(k-0x151515)],1.5)
  box(c,-.8,-9,1.6,20,pick(RED),.66)
  poly(c,[(-2.2,-11),(2.2,-11),(2.2,-8),(0,-6),(-2.2,-8)],pick(RED))
 elif page=='Fairlight':
  c.save();c.skew(0,-.24)
  p=linear(0,-9,0,8,[pick(0xb1e657),pick(0x30cec5)])
  c.drawRoundRect(rect(-5.4,-9,13,4),.6,.6,p)
  for xx in [-5.4,6.1]:
   c.drawRect(rect(xx,-7,1.5,13),p);c.drawOval(rect(xx-4.9,3.3,6.4,5.25),p)
  c.restore()
 elif page=='Fusion':
  c.save();c.rotate(32)
  grad(c,1,-11,4.3,20,[pick(0xfafafa),pick(0x939398)],2)
  box(c,2,-4,2.3,11.3,CHROME,1);c.restore()
  for x0,y0,r in [(-1,-9,3.6),(-8,-5,2.8),(-5,1,2.35)]:
   p=[]
   for a in range(8):
    q=r if a%2==0 else .19*r
    p.append((x0+cos(a*pi/4)*q,y0+sin(a*pi/4)*q))
   if selected:ring(c,x0,y0,1.04*r,0xfffc8c,.08)
   poly(c,p,pick(0xfffc8c))
 elif page=='Media':
  box(c,-10,-6,20,14,un,1,1,1.2);line(c,-8,-8,8,-8,un);line(c,-6,-10,6,-10,un)
  ring(c,-3,-2,1.45,un);poly(c,[(-8,6),(-4,1),(0,4),(3,-1),(8,6)],un,1)
 elif page=='Photo':
  box(c,-9,-6,18,14,un,4,1,1.4);ring(c,0,1,4,un,1,1.3)
  for t in range(2):line(c,7+2*t,-8,11,-11+4*t,un)
 elif page=='Cut':
  c.save();c.skew(-.3,0)
  box(c,-6,-7,14,14,un,1,1,1.2)
  for i in range(-1,2):
   line(c,-13-3*(i==0),4*i,-2,4*i,un,1.3)
   box(c,5,4*i-1.1,1.1,2.2,un)
  c.restore()
 elif page=='Deliver':
  c.save();c.rotate(34)
  p=sk.Path();p.moveTo(-2,6);p.cubicTo(-6,0,-3,-6,0,-10);p.cubicTo(3,-6,6,0,2,6);p.close()
  c.drawPath(p,ink(un,1,1.25));ring(c,0,-2,1.65,un,1,1)
  for d in [-1,1]:poly(c,[(d*3,0),(d*7,4),(d*3.4,5)],un,1)
  line(c,0,7,0,11,un,1.2);c.restore()
 c.restore()
def pages(c,page,x=960,y=1018,hover=None):
 box(c,-500,y,3000,350,0x18191d)
 box(c,-500,y,3000,1,0x08090a)
 for i,label in enumerate(PAGES):
  cx=x+(i-3.5)*121
  active=page==label
  if active:
   box(c,cx-60,y+1,120,59,0)
   box(c,cx-60,y+59,120,2.3,RED)
  elif hover==label:box(c,cx-60,y+1,120,58,0x292a30)
  page_icon(c,label,cx,y+18,active,1.07)
  tx(c,label,cx,y+45,16.3,WHITE if active else MUTED,.5,int(active))
 resolve_symbol(c,48,y+31,20)
 tx(c,'DaVinci Resolve Studio 21',68,y+31,16.5,TEXT,0,1)
 for xx in (1746,1793,1840,1885):ring(c,xx,y+31,6.5,0x82858b,1,1.25)
def transport(c,x=960,y=527,play=False,loop=False):
 k=0x909096
 for i in [-1,1]:
  bx=x+i*47;by=y
  tri(c,bx,by,6,RED if play and i==1 else k,0 if i>0 else 180)
  for j in [0,1]:tri(c,x+i*(87+7*j),by,6,k,0 if i>0 else 180)
  box(c,x+i*101-1,y-6,2.3,12,k)
 box(c,x-6,y-5.7,11.5,11.5,k,.6)
 spin(c,x+139,y,6.25,RED if loop else k,1,1.6,-40,285)
 tri(c,x+139,y-6.2,2.95,RED if loop else k)
def speaker(c,x,y,k=TEXT):
 poly(c,[(x-8,y-3),(x-4,y-3),(x+1,y-7),(x+1,y+7),(x-4,y+3),(x-8,y+3)],k)
 for i in [4.5,7.5]:spin(c,x,y,i,k,1,1.1,-40,80)
def logo_app(c,x,y,size):
 draw(c,read('ref/icon.jpg'),x-size/2,y-size/2,size,size,1.,(426,141,348,348))
def playhead(c,x,y,h):
 line(c,x,y,x,y+h,0x0b1214,3.4,.89)
 line(c,x,y,x,y+h,RED,1.7)
 pts=[(x-8.3,y),(x+8.3,y),(x+8.3,y+6),(x,y+14),(x-8.3,y+6)]
 poly(c,pts,0x0a0a0d,2.35,1,True);poly(c,pts,RED)
def ticktrack(c,y,ph,scale=140,t=0,h=36):
 box(c,-800,y,3520,h,TRACK)
 x=ph-t*scale
 for i in range(int((-820-x)/scale)-1,int((2750-x)/scale)+2):
  u=x+i*scale
  line(c,u,y+1,u,y+14,0x86868a,.85)
  for j in range(1,10):
   xx=u+scale*j*.1
   line(c,xx,y+1,xx,y+(9 if j==5 else 5),0x6e6f73,.75)
  if i>=0:tx(c,tc(i),u+6,y+h*.63,12.2,0xa4a4a8,0)
 box(c,-800,y+h-.7,3520,.7,RIM)
@memo(128)
def thumb(i,z=1.02,x=.51,y=.5,look=0,w=244):
 return picture(grade(plate(i,z,x,y,w,False),look))
def clipthumb(c,i,x,y,w,h,look=0,z=1.02,cx=.51,cy=.5):
 im=thumb(i,z,cx,cy,look)
 draw(c,im,x,y,w,h,r=1.4)
def media(t,w=1280,zoom=1.45,cx=.56,cy=.51,look=0.,text=0.,fx=0.):
 return image(t,2.4*t,zoom,cx,cy,w,look,fx,fx*.79,text)
def button(c,x,y,w,h,label,sel=False,base=0x202126,sz=13):
 box(c,x,y,w,h,base if not sel else 0x3a2428,3)
 box(c,x,y,w,h,0x09090a if not sel else RED,3,1,.95)
 tx(c,label,x+w*.5,y+h*.5,sz,TEXT,.5,1 if sel else 0)
def switch(c,x,y,on=True):
 box(c,x,y-4.2,17,8.4,0x131318,4.2)
 ring(c,x+(12 if on else 4.5),y,3.65,RED if on else 0x9b9b9e)
def link_icon(c,x,y,k=WHITE):
 c.save();c.translate(x,y);c.rotate(-42)
 box(c,-9,-3,8.5,6,k,3,1,1.5);box(c,.5,-3,8.5,6,k,3,1,1.5)
 line(c,-3,0,3,0,k,1.6);c.restore()
def razor(c,x,y,k=MUTED,size=1):
 c.save();c.translate(x,y);c.scale(size,size)
 poly(c,[(-11,-7),(11,-7),(11,-3),(9,-3),(9,3),(11,3),(11,7),(-11,7),(-11,3),(-9,3),(-9,-3),(-11,-3)],k)
 for i in [-1,1]:
  line(c,-9,5*i,9,5*i,CHROME,1.2)
 line(c,-6,0,6,0,CHROME,1.6)
 for i in [-5,0,5]:ring(c,i,0,1.85,CHROME)
 c.restore()
def blade_pointer(c,x,y,p=0,size=1,a=1):
 c.save();c.translate(x,y);c.scale(size*(1-.09*p),size*(1-.09*p))
 c.rotate(40)
 box(c,-11.4,-14.5,29.3,19.5,0x0a0a0a,1.2,a)
 razor(c,3,-4.7,WHITE,1.22)
 c.restore()
def edittools(c,y,blade=False,hover=False):
 box(c,-650,y,3240,52,CHROME);line(c,-650,y,2590,y,RIM);line(c,-650,y+52,2590,y+52,RIM)
 yy=y+26
 for x in [899,1064,1195,1308]:line(c,x,y+12,x,y+40,0x45464a,.95)
 c.save();c.translate(576,yy-10)
 poly(c,[(0,0),(0,17),(5,13),(10,22),(12.3,20),(7.7,12.4),(14,12.4)],MUTED if blade else RED)
 c.restore()
 for i in [-1,1]:
  xx=630+i*11
  poly(c,[(xx-i*3,yy-5),(xx+i*1.3,yy),(xx-i*3,yy+5)],MUTED,1.3)
 box(c,626.5,yy-8,7,16,MUTED,1,1,1.3)
 if hover:box(c,663,y+9,36,33,0x34363b,4)
 razor(c,681,yy,RED if blade else 0xa2a3a6,1.04)
 for i in [-1,1]:chevron(c,731+6*i,yy,MUTED,5,1.25,90*i)
 for i in range(3):
  xx=790+i*44
  box(c,xx-9,yy-7,18,11,MUTED,.8,1,1.1);box(c,xx-4,yy-4,16,10,MUTED,.8,1,1.1)
  if i==0:chevron(c,xx,yy+8,MUTED,3)
 spin(c,935,yy,6.2,WHITE,1,2.9,43,185)
 for i in [-1,1]:line(c,935+i*4.5,yy-i*4.5,940+i*4.5,yy-i*4.5-5,WHITE,2.75)
 link_icon(c,979,yy)
 box(c,1016,yy-3,13,10,MUTED,1.2,1,1.8);spin(c,1022.5,yy-4,4.1,MUTED,1,1.65,180,180)
 for i in range(2):
  xx=1090+i*51
  poly(c,[(xx-5.5,yy-7),(xx+5.5,yy-7),(xx+5.5,yy+2),(xx,yy+7),(xx-5.5,yy+2)],0x068bc3)
  chevron(c,xx+20,yy-1)
 for i in range(3):
  xx=1223+i*37
  ring(c,xx,yy,5,MUTED,1,1.45);line(c,xx+4,yy+4,xx+8,yy+8,MUTED,1.45)
 for i in [-1,1]:
  xx=1400+i*65;ring(c,xx,yy,6.6,0x34353a)
  line(c,xx-3,yy,xx+3,yy,MUTED,1.4)
  if i>0:line(c,xx,yy-3,xx,yy+3,MUTED,1.4)
 line(c,1350,yy,1450,yy,RIM,3.2)
 ring(c,1395,yy,5.2,MUTED)
 speaker(c,1690,yy)
 line(c,1704,yy,1780,yy,0x368d44,3);ring(c,1774,yy,5,MUTED)
 button(c,1792,yy-9,33,18,'DIM',False,0x303036,12)


