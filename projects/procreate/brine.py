"""Windward / rolling water, launch-time pigment, three-dimensional spray and foreshortening."""
from tide import *
from sea import ripple,lacing,spindrift,arch,PINK
from editor import rail
from horizon import CLOUD_TIPS,sky
PLATES['wind_sky']=(lambda c:sky(c,True),*PLATES['sky'][1:])
MIRROR=0xffdb73
FOG=0xfff7dc
def many(name,x,y,f,power):
 water=MAT[name]
 level=rest(name,x)
 d=np.maximum(0,(y-level)*.67)
 phase=waterclock(f)
 dx=dy=dz=0
 for w in SPECTRA[name]:
  u,v=w.direction
  p=(u*(x-water.origin)+v*d)*w.k+w.freq*phase+w.phi
  amp=w.a*np.exp(-w.k*d*.94)*power
  dx=dx-w.q*u*amp*np.sin(p)
  dz=dz-w.q*v*amp*np.sin(p)
  dy=dy-amp*np.cos(p)
 return (x+dx+dz*(x-960)/3100+water.placement.x,
         y+dy+dz*(water.pitch+(y-540)/7100)+water.placement.y)
def pointed_many(c,x,y,width,colors,opacity,turn):
 # Batched jagged ribbons for the returning light. Motion follows the slope of the surface.
 p=np.stack([x,y],axis=-1)
 d=np.gradient(p,axis=1)
 l=np.maximum(.001,np.hypot(d[...,0],d[...,1]))
 lateral=np.stack([-d[...,1]/l,d[...,0]/l],axis=-1)
 ht=np.linspace(0,1,x.shape[1],dtype='f')
 s=np.maximum(0,np.sin(pi*ht))**.81
 r=width[:,None,None]*s[None,:,None]*.51
 vertices=np.concatenate((p+lateral*r,(p-lateral*r)[:,::-1]),axis=1)
 for z,col,a in zip(vertices,colors,opacity):
  if a<=.018:continue
  fill(c,z.tolist(),int(col),float(min(1,a)))
@lru_cache(maxsize=12)
def samples(name):
 config={
  'shoal':(66,(-43,2016),(-4,72),(.13,.96),(24,202),(1.2,8.7),(GLOW,AZURE,MINT,SEA,TEAL,0xaef2d4,0x219c9d)),
  'gold':(56,(330,1285),(26,153),(.18,.93),(31,119),(1.1,7.8),(0xffcb52,0xff8840,0xfe5628,0xffbf55,0x10476e,0x05567c,MIRROR)),
  'right':(26,(1514,2101),(-9,33),(.21,.82),(17,93),(1.41,7.7),(GLOW,GLOW,FOAM,MINT,0x83dbc8)),
  'left':(25,(-43,391),(-19,27),(.17,.91),(38,123),(1.84,7.1),(GLOW,FOAM,MINT,0x80e8c9)),
  'front':(38,(-140,2060),(-8,159),(.11,.76),(42,181),(1.7,11.6),(0x00678a,0x0d738b,0x10a4a8,0x76cebe,0x0c406b))
 }
 n,X,Y,A,L,W,colors=config[name]
 g=np.random.default_rng(len(name)*31+n)
 u=np.linspace(0,1,13,dtype='f')[None,:]
 def rand(a,b):return g.uniform(a,b,(n,1)).astype('f')
 cycles=np.round(rand(1.2,3.8))
 time=rand(.0,1)
 base=rand(*X);ofs=rand(*Y);bend=rand(-6.5,8.5);span=rand(*L)
 angle=rand(-.15,.18) if name!='gold' else rand(-.36,-.09)
 x=base+u*span
 return x,ofs,bend,cycles,time,u,angle,rand(*W).ravel(),g.choice(colors,n),rand(*A).ravel()
def streaks(c,f,name,power=1.):
 x0,offset,bend,speed,t,u,angle,width,colors,a=samples(name)
 water='shoal' if name=='gold' else name
 sign=-1 if name not in ('front','left') else 1
 v=((f-START)/240*speed+t)%1
 # A traveling reflection contracts, runs back over the wave surface and disappears around its rim.
 x=x0+(v-.5)*122*sign
 y=rest(water,x)+offset+bend*np.sin((u+v*.45)*pi)+angle*(x-x[:,0:1])
 x,y=many(water,x,y,f,power)
 bright=np.sin(v[:,0]*pi)**1.28
 pointed_many(c,x,y,width*(.61+bright*.4),colors,a*bright,None)
@lru_cache(maxsize=14)
def cloud(kind):
 rng=np.random.default_rng({'bow':524,'aft':231,'right':1985,'left':639,'front':2664,'foam':126}[kind])
 # Each train repeats exactly on a four-second scene loop. Birth time sets the position of the moving source.
 clusters={
  'bow':[(0,57),(24,91),(39,52),(91,42),(108,34),(142,76),(181,32),(225,42)],
  'aft':[(7,21),(56,55),(85,31),(117,32),(155,55),(188,21),(216,40)],
  'right':[(10,42),(58,38),(91,27),(119,49),(177,48),(205,42),(231,22)],
  'left':[(1,29),(26,24),(62,25),(136,35),(199,23),(224,44)],
  'front':[(9,23),(63,41),(94,43),(129,16),(183,32),(211,36)],
  'foam':[(11,42),(48,42),(113,37),(148,60),(188,32),(221,36)]
 }[kind]
 data=[]
 for root,n in clusters:
  height=rng.uniform(.81,1.14)
  for j in range(n):
   z=(rng.random()-.5)*54
   born=START+root+rng.normal(0,5.1)
   fat=rng.random()**1.67
   radius=.86+fat*3.93
   grav=1.03*rng.uniform(.83,1.18)
   wind=0.
   if kind in ('bow','aft','foam'):
    x,y=contact(born,kind!='aft')
    mag=bow_pressure(born)
    if kind=='aft':
     x+=rng.normal(-30,18);y+=rng.normal(-24,10)
     vx=rng.uniform(-10.2,-4.1);vy=rng.uniform(-15,-4.7)
     radius*=.81
    elif kind=='bow':
     x+=rng.normal(25,18);y+=rng.normal(-34,17)
     vx=rng.uniform(-3.1,13.3);vy=rng.uniform(-23.6,-7.2)*(.66+mag*.33)
     grav*=.86
    else:
     x+=rng.normal(-20,10);y+=rng.normal(-26,12)
     vx=rng.uniform(-12,-1);vy=rng.uniform(-17.7,-6.2)
     radius*=.71
    life=abs(vy)*1.85/grav+rng.uniform(-2.1,4.1)
    wind=-.079
   else:
    if kind=='right':
     u=rng.uniform(1515,1860);dx=rng.uniform(-8.1,-.38)
     vy=rng.uniform(-15.2,-4.1)*height
    elif kind=='left':
     u=rng.uniform(-10,235);dx=rng.uniform(1.9,6.1)
     vy=rng.uniform(-12.2,-4.0)*height
    else:
     u=rng.uniform(-90,155) if rng.random()<.54 else rng.uniform(1824,2086)
     dx=rng.uniform(-8.1,-2) if u>1360 else rng.uniform(2,7.2)
     vy=rng.uniform(-11.1,-3.3)*height
    x,y=surface_at(kind,u,born)
    y+=rng.normal(0,9)
    vx=dx
    life=abs(vy)*1.86/grav
    radius*=.9
    wind=-.03
   vz=rng.uniform(-1.6,4.3)
   alpha=rng.uniform(.54,1.)
   col=rng.choice([GLOW,GLOW,GLOW,GLOW,MINT,0xc0eeda,0xfffacf])
   data.append((born,life,x,y,z,vx,vy,vz,radius,grav,wind,alpha,col))
 return np.array(data,dtype=np.float64).T
def scatter(c,f,kind,alpha=1.,power=1.):
 if alpha<.01:return
 a=cloud(kind)
 age=(f-a[0])%240
 visible=(age>0)&(age<a[1])
 born,life,x,y,z,vx,vy,vz,r,gravity,wind,opacity,col=a[:,visible]
 age=age[visible]
 phase=age/life
 depth=z+age*vz
 perspective=2150/(2150-depth)
 x0=960+(x-960+vx*age+.5*wind*age**2)*perspective
 y0=540+(y-540+vy*age+.5*gravity*age**2)*perspective
 if kind=='front' and power<1:y0+=(1-power)*23
 rad=r*perspective*(.81+.21*np.sin(phase*pi))
 opacity=opacity*alpha*np.minimum(np.minimum(age*.68,1),(life-age)*.18)
 drag=.24*np.hypot(vx,vy+gravity*age)
 angle=np.degrees(np.arctan2(vy+gravity*age,vx))
 for i,j,s,u,h,t,k in zip(x0,y0,rad,opacity,drag,angle,col):
  if s<1.6:dot(c,i,j,s,k.item().__int__(),u)
  else:
   with saved(c,i,j,1,t):oval(c,0,0,s+h*.59,s*.86,int(k),u)
@lru_cache(maxsize=3)
def jetbed(fore):
 name='stem' if fore else 'stern'
 bb=source(name).box
 l,t,r,b=bb
 x,y=np.meshgrid(np.linspace(l,r,70,dtype='f'),np.linspace(t,b,37,dtype='f'))
 root=(1308,691) if fore else (674,753)
 u=x-root[0];v=y-root[1]
 sign=1 if fore else -1
 # Surface foam and ascending streaks have different ages. Each pigment is a launch sample.
 def above(z):return .5*(np.sqrt(z*z+86.)+z)
 age=(above(-v)*.081+above(sign*u)*.032+above(-sign*u)*.048)
 age=np.clip(age,0,32)
 v0=(v-.39*age*age)/np.maximum(age,.19)
 m=np.empty((*x.shape,5),np.float32)
 m[:,:,2]=x;m[:,:,3]=y
 return u,v,age,v0,m
def jet_mesh(f,fore=True):
 u,v,age,w,q=jetbed(fore)
 motion=playback_samples()
 idx=(f-age-START)%240
 a=np.minimum(239,np.floor(idx).astype('int32'))
 b=(a+1)%240
 cx=0 if fore else 2
 x0=motion[a,cx]*(1-idx+a)+motion[b,cx]*(idx-a)
 y0=motion[a,cx+1]*(1-idx+a)+motion[b,cx+1]*(idx-a)
 p=waterclock(f-age)
 pressure=.75+.21*np.sin(2*p+.67)+.17*np.sin(p+1.4)+.09*np.sin(5*p-.15)
 # Later, colder pigment slides under its newer neighbor. Broad crests rise higher with a loaded bow.
 speed=.76+.27*pressure if fore else .87+.15*pressure
 rx=u+.97*age*np.sin(4*p+(1.3 if fore else .7))*(1 if fore else -1)
 ry=w*age*speed+.39*age*age
 q[:,:,0]=x0+rx
 q[:,:,1]=y0+ry+np.minimum(1,age*.1)*np.sin(2*p-u*.018)*6
 q[:,:,4]=.984+.028*np.cos(5*p-.11*age)
 return q
def tongue(c,origin,speed,up,gravity,width,xwind,col,a=1.,head=0.,tail=1.,n=28):
 # A thin launch sheet. Its centerline is ballistic, its normal contracts with age.
 if a<.08 or tail-head<.01:return
 age=np.linspace(head,tail,n)*(-2*up/gravity)
 x=origin[0]+age*speed+.5*age**2*xwind
 y=origin[1]+age*up+.5*age**2*gravity
 s=np.maximum(0,np.sin(np.linspace(0,pi,n)))**.6*np.linspace(1.,.51,n)
 dx=speed+xwind*age;dy=up+gravity*age
 stretch=.5*width*s/np.hypot(dx,dy)
 pts=np.column_stack([x-dy*stretch,y+dx*stretch]).tolist()
 back=np.column_stack([x+dy*stretch,y-dx*stretch]).tolist()
 fill(c,pts+back[::-1],col,a)
def sprayline(c,aqua):
 # These strips follow launch time inside the spray, so an eddy leaves the
 # hull with its paint still attached. A second brush scratches through the rim.
 tint=MINT if aqua else GLOW
 glint=0xbdf7da if aqua else 0xfffedd
 edge=0x5bcfbc if aqua else 0xd4eec6
 fill(c,'M-23 -4Q141 -6.1 297 -4.7Q430 -4.2 617 -5.3L839 -4.2L859 3.8Q411 5.65 181 4.1L-14 3.9Z',tint)
 strokes(c,341,(-11,-5.7,830,-2.5),270,edge,(1,.005),39,1.38,.85)
 strokes(c,842,(-15,1.9,833,6.1),405,glint,(1,-.002),31,1.71,.96)
 strokes(c,194,(-20,-2.6,832,4.7),338,glint,(1,.002),58,1.57,.79)
 dust(c,384,395,-.8,327,3.8,1739,tint,1.47,.85)
 # A few broken patches of air inside the fast water.
 g=random.Random(38491)
 for i in range(328):
  x=g.uniform(-15,846);y=g.gauss(-2.87,2.52)
  oval(c,x,y,g.uniform(.35,2.7),g.uniform(.24,1.17),0,g.uniform(.2,.82),mode=sk.BlendMode.kDstOut)
for _aqua,_key in enumerate(('spraywhite','spraymint')):
 PLATES[_key]=(lambda c,k=_aqua:sprayline(c,k),(-8,-11,843,11),2.72,.80,1.24,826+_aqua)
def breaker(frame,f,pose,alpha=1):
 power=bow_pressure(f)
 for j,(vx,vy,g,w) in enumerate([(7.2,-15.6,.96,14),(6.1,-16.7,.82,8.1),(-7.3,-13.3,1.1,8.7),(-6.9,-12.1,.94,5.1),(10.1,-12.5,.9,6.2)]):
  a=((f-START-j*42)/(48 if j%2 else 60))%1
  width=w*(.65+.54*power)
  life=math.sin(pi*a)**.65
  head=.51*a*a
  tail=min(.98,.17+1.51*a)
  slipstream(frame,f,pose,j,vx,vy,g,width,-.084, GLOW if j!=4 else MINT,alpha*life,head,tail,a*(48 if j%2 else 60))
@lru_cache(maxsize=1)
def pressures():
 return np.array([bow_pressure(START+j) for j in range(240)],dtype='f')
def slipstream(frame,f,pose,j,vx,vy,gravity,width,xwind,col,a,head,tail,tick,n=48):
 # Each different point on this slender jet was launched from a different attitude of the bow.
 # Recover the exact launch point and accelerations as the trailing end catches the swell.
 if a<.07 or tail-head<.01:return
 source=playback_samples()
 phase=np.linspace(head,tail,n)
 t0=phase*(-2*vy/gravity)
 age=t0
 for k in range(3):
  t=f-age-START
  i=np.floor(t).astype(int);q=t-i
  m=i%240;m1=(i+1)%240
  u=.78+.33*(pressures()[m]*(1-q)+pressures()[m1]*q)
  if k<2:age=t0*u
 launch=source[m,:2]*(1-q[:,None])+source[m1,:2]*q[:,None]
 x=launch[:,0]+6+j*2+age*(vx+.5*xwind*age)
 y=launch[:,1]-35+6*np.sin(waterclock(f-age)*3)+age*(vy*u+.5*gravity*age)
 dx=np.gradient(x);dy=np.gradient(y)
 profile=np.maximum(0,np.sin(np.linspace(0,pi,n)))**.6*np.linspace(1.,.51,n)
 stretch=.5*width*profile/np.maximum(np.hypot(dx,dy),.001)
 # Material coordinates depend on the age of this fluid element. The texture
 # advances down the arc even when the ribbon's profile appears to stand still.
 material=446.+7.18*(age-tick)
 q=np.empty((5,n,5),np.float32)
 lateral=np.linspace(-2.,2.,len(q))[:,None]
 q[...,0]=x-lateral*dy*stretch
 q[...,1]=y+lateral*dx*stretch
 q[...,2]=material
 q[...,3]=lateral*5
 q[...,4]=1
 frame.mesh('spraywhite' if j!=4 else 'spraymint',q,pose,a,level=.77*pose.s)
def wake(frame,f,pose=ID,alpha=1.,level=None):
 if alpha<.01:return
 frame.mesh('stem',jet_mesh(f),pose,alpha,level)
 frame.mesh('stern',jet_mesh(f,False),pose,alpha,level)
 breaker(frame,f,pose,alpha)
 with pose.save(frame.c):
  for kind in ('bow','aft','foam'):scatter(frame.c,f,kind,alpha)
def beacon(c,f):
 t=waterclock(f)
 spin=max(0,cos(t-2.7))**18
 if spin>.015:
  # This is the location of the lamp in the painted lighthouse after its local rotation.
  with saved(c,261.42,325.4):
   pointed(c,(-91,-1,88,-1),4.3,0xffefb0,spin*.72)
   pointed(c,(0,-34,2,37),2.6,CREAM,.7*spin)
   dot(c,0,0,6.8,CREAM,.94*spin)
   dot(c,0,0,15,0xffbc4d,.18*spin,blur=8)
def wisps(c,f):
 # Two adjacent clouds condense and dissolve. Their fine tails travel west,
 # in the direction of the knot-free ends of the pennant and the skipper's scarf.
 for j,(x,y,w,h) in enumerate(CLOUD_TIPS):
  if x==44:continue
  step=(41.7+abs(h)*4.3)
  slope=-(10 if w>280 else 3)/w
  for k in (0,.5):
   a=((f-START)/240+j*.31+k)%1
   light=sin(pi*a)**2
   if light<.007:continue
   dx=(.5-a)*step
   reach=w*(.91+.13*light)
   dy=slope*dx+cos(j*8.15+k*6.28)*1.31
   l=x+dx-.5*(reach-w)
   t=y+dy
   d=(l,t,l+reach,t+reach*slope)
   pointed(c,d,abs(h)*(.79+.23*light),0xffcf88,.91*light)
   if w>134:pointed(c,(l+6,t+1.9,l+reach*.67,t+reach*.67*slope+1.9),1.2,0xffefb5,.73*light)
def distance(frame,f,p=ID,level=None):
 frame.draw('wind_sky',p,level=level)
 with p.save(frame.c):
  wisps(frame.c,f);beacon(frame.c,f)
 water(frame,'left',f,p,level=level)
 water(frame,'right',f,p,level=level)
 with p.save(frame.c):
  for k in ('left','right'):
   streaks(frame.c,f,k)
   scatter(frame.c,f,k,.81)
def nearside(frame,f,p=ID,level=None):
 water(frame,'shoal',f,p,level=level)
 with p.save(frame.c):
  streaks(frame.c,f,'shoal')
  streaks(frame.c,f,'gold')
 wake(frame,f,p,1.,level)
 water(frame,'front',f,p,level=level)
 with p.save(frame.c):
  streaks(frame.c,f,'front')
  scatter(frame.c,f,'front',.91)
def broad(frame,f,p=ID,bird=True,level=None):
 distance(frame,f,p,level)
 vessel(frame,p@ship(f),f,level or p.s,bird)
 nearside(frame,f,p,level)


def rolling_foam(c):
 """Foreground curl. Its material fills the screen around the collision with the lens."""
 top='M-650 265 C-212 301 52 122 441 160C987 216 1103 -21 1426 61 Q1692 135 1805 59C2063 -42 2319 123 2784 -47'
 trail='M-665 1778Q-258 1965 195 1797Q362 1729 618 1744Q979 1777 1198 1682C1681 1495 1690 1759 1981 1618Q2287 1458 2787 1533'
 d=top+'L2843 1499 Q2287 1458 1981 1618 C1690 1759 1681 1495 1198 1682 Q979 1777 618 1744 Q362 1729 195 1797 Q-258 1965 -665 1778Z'
 fill(c,d,gradient((495,133,712,1741),[0xeaf0ca,0x82e0c3,0x09adad,0x044d73,0x0e294e,0x03668d,0x0b9a9e,0xfff8d5],[0,.09,.16,.34,.49,.73,.88,1]))
 with saved(c,clip=d):
  # The concave blade at the front stays readable for one beat.
  fill(c,'-388 115Q-138 361 447 208Q990 62 1465 133Q496 129 -137 902L627 366Q218 809 -338 1099Z',0x13b7ad,.79)
  fill(c,'-637 639C143 466 764 101 1202 82C681 278 406 588 -278 723L-81 680Q-299 787 -702 807Z',0x61d6c6,.7)
  fill(c,'M-339 1208Q149 843 781 534Q397 652 43 995C377 887 582 555 1075 514C662 616 655 913 405 1010Q964 761 1089 565Q1304 370 1799 247Q1465 368 1394 538C1693 244 2304 85 2901 37Q2114 275 1794 793C1241 1652 85 990 -792 1908Z',0x0b4060,.69)
  fill(c,'M-592 1575Q-221 1442 213 1269Q-53 1369 -51 1435Q384 1163 735 1191C1231 1213 1632 440 2146 405C1850 501 1869 1122 2260 704Q1959 1095 1600 1197Q1982 1118 2424 774Q1905 1233 1164 1304Q1309 1227 1592 935Q938 1481 355 1372Q40 1394 -592 1575Z',0x05567c)
  for s,w,col in [
   ('M-421 680C114 407 615 533 1168 144',44,0x8ddfcd),
   ('M-255 906C329 696 636 375 1097 221',18,MINT),
   ('M-592 1221Q561 1079 1328 336',88,0x026d89),
   ('M-688 1410Q730 897 1338 392',46,0x082856),
   ('M-82 1495C1027 1184 998 852 2252 276',32,0x11858f),
   ('M82 1504Q1439 1151 2112 540',117,0x007488),
   ('M-232 1742Q1156 1486 2054 673',41,0x1abaad),
   ('M-203 1755Q1376 1549 2152 786',24,0x41c5b7),
   ('M-362 1832Q1350 1703 2408 1178',52,0x7ad4c3)]:
   arch(c,s,w,col,.86)
  ripple(c,537,580,-609,304,2371,1207,431,-104,339,-220,27,[0x008891,0x014667,BLUE,SEA,AZURE],.89)
  ripple(c,221,290,-500,1245,2369,1676,245,-18,477,-125,21,[MINT,SEA,0x048e95,TEAL],.8)
  ripple(c,681,470,-551,260,2331,1601,294,-18,247,-189,7,[BLUE,SEA,0x048e95,TEAL,GLOW],.69)
  ripple(c,592,278,-441,1727,2396,1892,244,57,515,-94,32,[GLOW,FOAM,MINT],.88)
  dust(c,311,983,359,669,316,6321,MINT,4.7,.74,-12)
  dust(c,843,1201,1440,777,143,6015,MINT,4.3,.73,-11)
 fill(c,'-650 264C-168 287 98 93 430 153C1082 224 1049 -72 1431 43Q1652 131 1845 34Q2080 -42 2822 -75L2886 69Q2118 46 2060 89Q1813 152 1635 103Q1709 166 1719 184Q1540 130 1467 151 Q1405 176 1297 132Q1361 192 1370 224C1044 18 961 224 670 323Q561 355 423 280Q497 329 489 389Q398 284 205 302Q257 303 264 338Q-89 278 -665 382Z',GLOW)
 arch(c,'M-601 1803Q429 1585 924 1768Q1455 1910 2358 1380',54,GLOW)
 for ink in (top,trail):
  m=sk.PathMeasure(path(ink),False)
  length=m.getLength()
  for j in range(32):
   pt,n=m.getPosTan(length*(j+.22)/32)
   if j%4!=3:
    with saved(c,pt.x(),pt.y(),1,math.degrees(math.atan2(n.y(),n.x()))):
     if ink==trail:c.scale(-1,-1)
     spindrift(c,29,18,1.71+1.23*sin(j*.7)**2,7*sin(j),False,603+j)
  pen(c,ink,GLOW,36)
  lacing(c,ink,355,41,GLOW,89,.98)
  for dy,w in [(-33,23),(44,31),(66,16)]:
   with saved(c,0,dy):lacing(c,ink,305,w,GLOW,923+dy,.94)
  for k in range(9):
   center,n=m.getPosTan((k+.54)*length/9)
   dust(c,381+k,center.x(),center.y(),145,61,753,GLOW,7.77,.97,-10)
PLATES['rolling']=(rolling_foam,(-725,-387,2841,2225),1.25,2.1,1.26,1989)
def veil_pose(f):
 # Rise with acceleration from the bow. At the cut both edges are clear of the picture.
 t=(f-1846)
 return Pose(-167-t*5.1,-375-46.1*t,1+t*.00242,-.8-.018*t)
def oceanwipe(frame,f):
 if not 1798<=f<=1899:return
 frame.track('rolling',veil_pose,f,level=1.,shutter=.24)
def loopshown(frame,f):
 # In the last part of the closing breaker we are already watching the tail
 # of the preceding period. The track loops when the chorus comes back in.
 broad(frame,f)
 active=ease(f,1994,1960)
 if active>0:
  rail(frame.c,2,2,0,active,loop=1.e-5+((f-1886)%240)/240)
def crash(frame,f):
 if f<1846:
  p=Pose.pinned(*contact(1774),target=(842,885),s=2.52,rot=-5.4)
  frame.clear(RICE)
  # The foreground foam reaches us first. The horizon is stained by a second brush behind it.
  frame.reveal('sky',wavefield(frame.w,'breeze'),(f-1748)*.48,p,soft=1.19,band=3,density=.16)
  water(frame,'right',f,p)
  with p.save(frame.c):
   scatter(frame.c,f,'right')
   streaks(frame.c,f,'right')
  vessel(frame,p@ship(f),f,level=2.5)
  nearside(frame,f,p,level=2.5)
 else:loopshown(frame,f)
 oceanwipe(frame,f)
def make():
 assert_budget()
 if '--compile' in sys.argv:bake('rolling')
 from design import sheet,plan
 plan('surf')
 sheet('wake',[0+START,1902,1921,1955,1978,2008,2036,2066,2094,2119],528,2,[1921,1978,2008])
if __name__=='__main__':make()

