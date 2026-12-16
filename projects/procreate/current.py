"""Windward / the pupil becomes a bead of ink. The bead makes its own horizon."""
from tide import *
from editor import MOTION_INK,handle
def line_strength(f):
 if f<1543:return mix(.4+.08*sin(waterclock(f)),.26,ease(f,1502,1543))
 return .26+.74*ease(f,1560,1638)
def line_offset(f):return -151+151*move(f,1492,1544,1.54)
def linepoint(x,f,power=None):
 if power is None:power=line_strength(f)
 return solve('shoal',x,f,power)+line_offset(f)
def liquidframe(frame,f,power,offset,dry=False):
 # Blue shadow behind the painted ridge. Keep it below all visible contact.
 lift=Pose(0,offset)
 box(frame.c,-10,958+offset,1940,430,0,NAVY)
 water(frame,'shoal',f,lift,power)
 water(frame,'front',f,lift,power)
 if dry:return
 from brine import streaks,scatter
 with lift.save(frame.c):
  streaks(frame.c,f,'shoal',power)
  scatter(frame.c,f,'front',.63,power)
@lru_cache(maxsize=3)
def pour(width):
 k=width/1920;h=round(width*9/16)
 x=(np.arange(width,dtype='f')[None,:]+.5)/k-1002
 y=(np.arange(h,dtype='f')[:,None]+.5)/k-606
 # A split wash runs along the new waterline, then capillary streams escape down the shank.
 r=np.hypot(x*.81,1.22*y)
 a=np.arctan2(y,x)
 grit=jittered(width,h,692,k)
 tongue=np.cos(a*8-.54)+.33*np.cos(a*19+.42)+.18*np.sin(a*47-.2)
 t=1315.3+r/21.6+1.6*grit+(tongue*2+x*.0012)*np.minimum(1,r*.009)
 t+=np.clip(y/48,-1,1)*2.12
 t-=np.maximum(0,(x+280)*.0042)
 return Field(np.ascontiguousarray(t,np.float32))
def splashmark(frame,f):
 c=frame.c
 if f<1312:return
 lift=line_offset(f)
 power=line_strength(f)
 if f<1375:
  layer=Frame(frame.w)
  liquidframe(layer,f,power,lift,True)
  # Pad the moving opaque layer by one brush sample at the outer canvas edge.
  safe=cv.copyMakeBorder(layer.pix,0,1,0,1,cv.BORDER_REPLICATE)
  frame.reveal(Plate(safe,0,0,frame.k),pour(frame.w),f,soft=.85,density=.17,band=3.1)
  # The wet impact is a ring seen obliquely. Under it a small fan merges with the crest.
  if f<1344:
   t=ease(f,1313,1346)
   y=605+13*t
   r=38+282*(1-(1-t)**.81)
   oval(c,1002,y,r,max(11,r*.129),INKWATER,(1-t)*.92,12*(1-t))
   oval(c,1002,y-2,r*.76,max(8,r*.083),MINT,(1-t)*.83,6*(1-t))
   oval(c,1002,y+26*t,r*.48,34*(1-t),INKWATER,1-t)
  for s in (-1,1):
   burst(c,f,1315,(1002+s*38,599),27,586+s,19.5,-93+s*47,34,6.12,35,(INKWATER,AZURE,MID,BLUE),1.08)
   burst(c,f,1327,(1002+s*200,601),13,586+s,15.7,-93+s*62,36,3.8,27,(INKWATER,MID,AZURE),.97,.91)
 else:
  if 1504<=f<1543:recall(frame,f)
  liquidframe(frame,f,power,lift)
 if f>=1352:ride(frame,f)
def foamlip(c,f,power):
 x0=234
 points=[(x,linepoint(x,f,power)-7.3) for x in range(x0,1648,14)]
 pen(c,points,0x12808a,2.7,.74)
 pen(c,[(x,y+3.4) for x,y in points],MINT,3.4,.51)
def ride(frame,f):
 if f>=1543:return
 c=frame.c
 power=line_strength(f)
 tide=guide_curve('shoal',f,power,-202,2100,138,Pose(0,line_offset(f)-3))
 above=aspath(tide+[(2191,-20),(-272,-20)])
 below=aspath(tide+[(2191,1152),(-274,1152)])
 # The upright glyphs sit on the moving tangent, and take on the reversed color below the surface.
 q=textink('Ride the line',76,468,-.019)
 for j,g in enumerate(q.clusters):
  x0=g.anchor()[0]
  z=x0/420
  entry=abs(z)*17
  wind=move(f,1357+entry,1396+entry,1.35)
  cast=move(f,1484-13*z,1531-12*z,1.65)
  if wind<.01 or cast>.999:continue
  x=960+x0+51*(1-wind)+9*sin(waterclock(f)*1.3-.52)-cast**1.25*(154+74*z)
  mid=linepoint(x,f,power)
  near=linepoint(x-27,f,power);far=linepoint(x+27,f,power)
  slope=math.atan2(far-near,54)
  leap=math.sin(pi*cast)*(.5+z*.44)
  y=mid-46+101*(1-wind)+136*cast**1.55-127*leap+2.7*sin(waterclock(f)*3-z*2.7)
  tilt=math.degrees(slope)-23*(1-wind)*(z+.31)+24*cast*sin(z*9+.16)
  rot=Pose(x,y,1-.34*cast,tilt)@Pose(-x0,0)
  p=rot.map(g.path)
  a=ease(wind,.07,.87)*ease(cast,.91,.39)
  with saved(c,clip=above):fill(c,p,CARBON,a)
  if y>mid-61:
   with saved(c,clip=below):fill(c,p,CREAM,.86*a)
  # A single tiny pool catches its own departing letter. No duplicate outline.
  if j in (0,3,7):
   if 1350<f<1421:
    burst(c,f,1371+entry,(x,mid),8,115+j,7,-112,51,2.74,16,(AZURE,MID,MINT),.92)
   if f>1490:
    burst(c,f,1512-12*z,(x,mid),12,145+j,9.3,-107,55,3.25,18,(AZURE,MID,MINT),.94)
 rail(c,1,1,0,move(f,1491,1534,1.45),press=rising(f,1513,21))
RECALL_MODE=2
@lru_cache(maxsize=5)
def hatch(width,mode):
 k=width/1920;h=round(width*9/16)
 x=(np.arange(width,dtype='f')[None,:]+.5)/k
 y=(np.arange(h,dtype='f')[:,None]+.5)/k
 pressure=jittered(width,h,932,k)
 if mode==1:
  # The left-hand R is the last letter to strike. A navy stroke races across the
  # floating layer. The orange along its top edge jumps to the sail at the beat.
  hull=np.abs(723-x)/99+np.maximum(0,(641-y))/33
  sail=8.1+.024*(612-y)+np.abs(x-865)/95+.24*np.sin(y*.026)
  t=np.maximum(hull,sail-2.7)+pressure*.92
  board=(719-y)/41+(x-930)**2/66000+550/(625+y)
  t=np.minimum(t,board+3*(1-np.sin(x*.009))+pressure*.67)
  t=np.where(y>557,t-1.6,t+.42*np.sin(.018*x))
  t=1517+np.clip(t,-.6,25.17)
 else:
  # The clew and two top stitches have their own painted arrival, so the spars
  # carry the shot even while the red silhouette is still opening.
  t=np.abs(820-x)/66+np.hypot((680-y)*1.17,(x-865)*.51)/36
  t+=1.03*np.cos((x-1002)*.018-y*.0091)+.67*pressure
  t=1515+np.clip(t,-.9,27.47)
 return Field(np.ascontiguousarray(t,np.float32))
def recall(frame,f):
 if RECALL_MODE==0:return
 if RECALL_MODE==2:
  frame.draw('sketch',ID,.3*ease(f,1509,1543))
  if f>=1511:
   p=Pose(1020,686,.96,-5)
   frame.draw('pencil',p,ease(f,1512,1526)*ease(f,1543,1530))
 if f<1513:return
 layer=Frame(frame.w)
 vessel(layer,Pose(1020,686,.96,-5),f,level=1)
 field=hatch(frame.w,RECALL_MODE)
 frame.reveal(layer.resolve(),field,f,soft=.85,density=.17,band=3.1)
 if RECALL_MODE==1:frame.draw('sketch',ID,.3*ease(f,1528,1543))
def guided_bow(frame,f):
 from brine import wake,streaks,scatter
 c=frame.c
 frame.clear(RICE)
 frame.draw('sketch',ID,.3)
 w=line_strength(f)
 lock=move(f,1641,1693,1.61)
 h=ship(f,w)
 tension=62*ease(f,1554,1614)*(1-lock)
 stationary=Pose(1020,686-tension,.96,-5)
 p=Pose.interpolate(stationary,h,lock)
 # The painted layer is held above the wave. Release to gravity as the two dots coincide.
 p=Pose(p.x,p.y+9*rising(f,1671,31)-3*rising(f,1698,25),p.s,p.rot)
 vessel(frame,p,f,level=1)
 water(frame,'shoal',f,ID,w)
 streaks(c,f,'shoal',w)
 if f>1683:wake(frame,f,ID,ease(f,1684,1722))
 water(frame,'front',f,ID,w)
 a=1-ease(f,1639,1657)
 if a>.01:
  curve=guide_curve('shoal',f,w,178,1742,120,Pose(0,-11))
  lead(c,curve,.05+.95*move(f,1543,1617,1.44),f-1543,a=a,width=5.1,col=0x06565e,pressure=rising(f,1614,15))
 # Hold one end of the Float connector on the keel and the other to the actual curve.
 if 1629<=f<1732:
  u=ease(f,1629,1650)
  v=ease(f,1731,1709)
  # Start in the ink of the hull and seat the square into the round wave support.
  x,y=p(3,-22)
  yp=solve('shoal',x,f,w)
  latched=move(f,1667,1675,1.53)
  y=mix(y,yp,latched)
  length=max(8,yp-y)
  tip=(x+19*sin(pi*phase(f,1642,1674)),mix(y,yp,move(f,1641,1675,1.31)))
  path=sk.Path().moveTo(x,y)
  path.cubicTo(x,y+.34*length,x+13,y+.45*length,*tip)
  if f>1641 and latched<1:lead(c,path,1,f,a=u*v*(1-latched),pinned=False,width=4.9,pressure=rising(f,1673,14))
  if latched>.001:handle(c,x,yp,False,MOTION_INK,s=1.42+.2*rising(f,1673,16),a=latched*v)
  handle(c,x,y,True,MOTION_INK,s=(1.16+.42*rising(f,1638,22)-.58*latched)*u,a=v)
  r=move(f,1674,1698,1.37)
  if 0<r<1:
   dot(c,x,yp,19+39*r,MOTION_INK,(1-r)*.79,6*(1-r))
   dot(c,x,yp,17+41*r,SALT,(1-r)*.93,2.1*(1-r))
 ctrl=1+move(f,1613,1638,1.57)
 rail(c,1,ctrl,0,1,press=max(rising(f,1544,13),rising(f,1621,16)))
def undulate(frame,f):
 if f<1543:
  frame.clear(RICE)
  splashmark(frame,f)
 elif f<1740:guided_bow(frame,f)
 else:
  from brine import crash
  crash(frame,f)

