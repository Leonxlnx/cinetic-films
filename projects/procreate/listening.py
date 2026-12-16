"""Windward / an applied motion passes down the rig. The pupil is the next painted dot."""
from opening import *
from wind import wind_guide
from nibsail import WHITE,SPRAY
from down import downstroke
TOP=Pose.pinned(-252,-596,(943,505),6.42,-3.9)
TIE=TOP@Pose(-133,-594,261/139,-1)@(ensemble(ID,943)[1]@Pose(-23,-46)).invert()
LOOK=Pose.pinned(-233,-118,(978,513),7.58,-4.1)
CATCH=Pose.pinned(*pupil(ID,1266),(959,527),17.6,-7.2)
MID_EYE=pupil(CATCH,1286)
SOFT_SEA=0xaacaba
INKWATER=0x116c7d
BODYWATER=0x0d334b
def strand(c,p,start,span,f,w=4,col=SALMON,alpha=1,tail=.34):
 # A broken, accelerating stroke. A moving, pressure-tapered section of the curve is visible.
 if f<=start or f>start+span:return
 t=phase(f,start,start+span)
 m=sk.PathMeasure(aspath(p),False,3)
 length=m.getLength()
 front=min(1,(1+tail)*t);rear=max(0,(1+tail)*t-tail)
 if front<=rear:return
 corners=[];back=[]
 for u in np.linspace(0,1,25):
  pt,dr=m.getPosTan(mix(rear,front,u)*length)
  radius=w*(math.sin(pi*u)**.65)*mix(.21,.76,u)*min(1,(front-rear)/tail)
  dx=-dr.y()*radius;dy=dr.x()*radius
  corners.append((pt.x()+dx,pt.y()+dy));back.append((pt.x()-dx,pt.y()-dy))
 fill(c,corners+back[::-1],col,alpha)
def gustline(c,f):
 # Whiskers left by the applied wind extend only when the painted surface is in motion.
 trails=[
  ('M1142 259C873 55 791 472 414 397Q280 367 235 297',730,64,3.8,CREAM,.86),
  ('M1020 230C834 95 771 492 302 369',739,59,2.4,CREAM,.78),
  ('M903 231Q644 428 369 336Q165 280 187 107',772,58,4.6,0xe29d6e,.53),
  ('M896 233Q610 438 341 323',778,54,2.6,0xffad5b,.73),
 ]
 for p,a,b,w,col,u in trails:strand(c,p,a,b,f,w,col,u)
def first_wind(frame,f):
 # Keep the sheet stationary while the anchored luff, free leech and pennant receive the line.
 frame.clear(RICE)
 frame.draw('sketch',ID,.34)
 t=f-17+17*ease(f,800,837)
 vessel(frame,RIG,t)
 wind_guide(frame,t)
 rail(frame.c,move(f,685,704,1.43),0,2,1,press=rising(f,690,18))
 gustline(frame.c,f)
def knot_at(p,f,scarf):
 return (ensemble(p,f)[1]@Pose(-23,-46)) if scarf else (p@Pose(-133,-594,1,-1))
def free_at(p,f,scarf,s=.91):
 q=ribbon_mesh('twill' if scarf else 'ensign',f)
 e=q[:,round(s*(q.shape[1]-1)),:2].mean(axis=0)
 return knot_at(p,f,scarf)(*e)
def broadside(frame,f):
 # One real match on a red fold. The scarf shares its seam and colors with the pennant,
 # while running on a separate arclength-conserving curve attached to the coat.
 c=frame.c
 scarf=f>=943
 p=TIE if scarf else TOP
 frame.clear(RICE)
 if scarf:
  # At this distance the scarf occludes the weather stay as it swings behind the coat.
  frame.draw('base',p)
  sail(frame,p,f)
  skipper(frame,p,f)
  frame.draw('hull',p)
 else:
  frame.draw('base',p)
  sail(frame,p,f)
  frame.draw('upper',p)
  flag(frame,p,f)
 if f<943:
  tracks=[
   ('M2249 119C1497 233 994 -19 745 241C567 419 341 252 -59 281',832,66,8.2,0xed9b62,.77),
   ('M2206 179C1503 225 1166 18 815 242C577 396 315 324 -72 272',837,71,3.7,0xf5b353,.71),
   ('M2211 497C1771 823 1248 807 959 659C747 540 286 732 -113 412',861,81,12.7,CREAM,.9),
   ('M2169 478C1784 865 1234 711 982 644Q451 534 -88 719',865,79,6.6,0xd3653d,.78),
  ]
  for d,t,w,g,k,a in tracks:strand(c,d,t,w,f,g,k,a)
  x,y=free_at(p,f,False,.94)
  for n in range(3):
   a=866+n*21
   burst(c,f,a,free_at(p,a,False,.92),7,661+n,12,187,39,4.01,17,(RED,SUNSET,0xf4a937),.49,.79)
 else:
  # Drawing on the scarf follows its deformed centerline. The minimum-radius roller
  # is held at the collar. The final arc lands inside the long fork of the end.
  knot=knot_at(p,f,True)
  net=ribbon_mesh('twill',f)
  route=[]
  for j,u in enumerate(net[0,:,2]):
   t=u/139
   if u<4.2 or u>129:continue
   v=mix(.28,-5.7,ease(t,.59,.79))
   x=np.interp(v,net[:,j,3],net[:,j,0])
   y=np.interp(v,net[:,j,3],net[:,j,1])
   route.append(knot(x,y))
  path=sk.Path()
  path.moveTo(*route[0])
  for a,b in zip(route[1:-1],route[2:]):path.quadTo(*a,*pblend(a,b,.5))
  path.lineTo(*route[-1])
  a=ease(f,949,962)*ease(f,1021,1006)
  lead(c,path,move(f,953,994,1.48),f-952,a=a,width=4.5,pressure=rising(f,990,13))
  strand(c,'M1830 224C1515 481 803 51 318 264Q66 393 -161 503',955,73,f,5.6,0xffac65,.73)
  strand(c,'M1825 203C1439 482 875 18 402 213Q84 372 -159 487',960,69,f,3.2,0xd48349,.65)
def reflection(c,x,y,r,f,amount=1,shift=0):
 # The little picture cast in the eye becomes the brush's blue charge on the next cut.
 if amount<=0 or r<1:return
 p=sk.Path()
 p.addCircle(x,y,r)
 with saved(c,clip=p):
  with saved(c,x,y,r/100,-2):
   box(c,-102,-102,205,205,0,gradient((-9,-109,22,83),[0x0f3451,0x29707a,0xffbb60]),amount*.7)
   u=phase(f,1190,1319)
   h=41-32*ease(f,1218,1285)-shift
   dot(c,13,h-8,20.2,0xffedb5,amount*.79)
   wave='M-121 20C-75 1 -21 38 19 24C64 5 78 7 128 2L128 106L-127 105Z'
   with saved(c,0,h-4):
    fill(c,wave,BODYWATER,amount)
    pen(c,'M-114 19Q-85 11 -44 21Q12 36 41 16Q67 7 134 1',0x66d2bf,3.2,amount)
    pointed(c,(-8,34,44,28),6.4,CREAM,amount)
    pointed(c,(-15,43,37,35),4.9,0xffb255,amount)
   with saved(c,-74+u*137,h-26-16*sin(u*pi),.24,-3*sin(u*pi)):
    # A distant white tern banks into the sun.
    fill(c,'-94 -24Q-25 -43 1 -9Q31 -48 102 -30Q34 -32 3 19Q-20 -17 -94 -24Z',CREAM,amount)
    fill(c,'-8 9Q13 7 30 3L-2 17L-23 27Z',CREAM,amount)
   dot(c,21,-34,18.3,SALT,amount*.8)
   dot(c,-31,-54,5.3,CREAM,amount*.57)
def notices(frame,f,feather=True,perch=True):
 c=frame.c
 p=LOOK if f<1234 else CATCH
 frame.clear(RICE)
 vessel(frame,p,f)
 x,y=pupil(p,f)
 a=ease(f,1189,1240)
 r=p.s*.886*6.37
 reflection(c,x,y,r,f,a)
 if feather:
  _,_,face,look,jaw,*_=ensemble(p,f)
  tip=face@rotate_around(26,-56,-jaw*.42)
  downstroke(c,f,tip if perch else None)
 elif f<1234:
  strand(c,'M2139 178Q1788 333 1481 168Q1217 25 937 123',1127,59,f,5.7,CREAM,.72)
  strand(c,'M2032 237Q1769 351 1472 203Q1054 7 979 96',1132,58,f,3.1,0xf4b042,.83)
def charge(f):
 # The reflection is carried by this exact contour into the wave drawing.
 sx,sy=MID_EYE
 b=move(f,1288,1316,1.7)
 px,py=segment((sx,sy),(928,sy-89),(1012,428),(1002,606),b)
 return px,py,mix(CATCH.s*.886*6.37,58,b)+rising(f,1288,15)*8.25
def iris(frame,f):
 c=frame.c
 frame.clear(RICE)
 x,y,r=charge(f)
 r*=1-ease(f,1315,1330)
 a=ease(f,1313,1295)
 dot(c,x,y,r+3.1*a,BODYWATER)
 reflection(c,x,y,r,f,a)
 if f>=1292:
  b=ease(f,1292,1311)
  dot(c,x,y,r,INKWATER,b)
  dot(c,x+18,y-28,10*(1-b*.46),SALT,1-b*.95)
 if f>=1312:
  from current import splashmark
  splashmark(frame,f)
def listen(frame,f):
 if f<837:first_wind(frame,f)
 elif f<1029:broadside(frame,f)
 elif f<1286:notices(frame,f)
 else:iris(frame,f)

