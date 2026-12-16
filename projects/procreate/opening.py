"""Windward / first riff and sail. Each still frame can be generated without any prior state."""
from strokes import *
from editor import stylus,rail,lead,handle,CORAL,QUIET,ACTIVE
from nibsail import offshape
ICON=Pose(960,512,9,-2)
MACRO=Pose(883,-455,35,-1)
CROP=Pose(957,-31,22,-1.8)
CLOTH=Pose.pinned(-198,-327,(963,513),5.24,2.1)
DRY=(G(-23,31,'M-49 30 C-8 39 13 14 49 19',(1.2,5.9,10.7,12.4,11.2,7.8,1.5),.73,1.84,2.66,1.49),)
HEAD=(
 G(34,54,'M-44 24Q-9 0 -12 -47',(1,5,9.3,6,2.1),.68,1.41,1.59,1.26),
 G(52,68,'M-12 -43Q-4 -1 -26 18',(2.4,7,9,13,16,5.7),.71,1.6,1.15,1.34),
 G(60,79,'M-32 19Q-1 0 42 13',(3,13,21,13,4),.84,1.76,1.86,1.25),
 G(71,83,'M33 8Q18 -26 -9 -45',(6,13,14,9,5),.71,1.31,1.6,1.19),
)
CONTOURS=(
 G(136,170,'M-137 -615L2 -27',(15,45,29),.72,1.12,1,1.65),
 G(149,184,'M-121 -536Q-211 -521 -315 -444Q-334 -280 -448 -163',(22,68,124,145,72),.87),
 G(160,194,'M-95 -521Q203 -338 319 -166',(29,104,144,191,73)),
 G(174,199,'M-404 -64Q-88 20 427 -125',(93,166,154,88),.79)
)
SKELETON=(
 G(193,222,'M-456 -168Q-240 -153 -26 -188',(13,39,51,48,13),.79),
 G(206,232,'M-361 -439Q-183 -526 -126 -547',(21,57,79,31)),
 G(212,249,'M-137 -610Q-51 -228 0 -44',(17,77,85,96,98),.82),
 G(221,251,'M-348 -79L-136 -595L388 -152',(39,87,68,77,94,31),.82),
 G(236,254,'M-377 -55L392 -106',(33,86,66),.62),
)
HULL_INK=(
 G(177,208,'M-364 -63C-238 20 149 14 398 -142',(8,47,63,79,58,21),.89,1.73,1.91,1.21),
 G(199,226,'M359 -112Q232 91 -316 33',(14,49,85,112,89,36),.79,1.5,2.33,1.29),
 G(219,232,'M-305 46Q-366 13 -367 -74',(19,92,42),.67),
 G(220,243,'M306 -161L469 -179L323 -24',(27,19,21),.64),
 G(214,235,'M371 -112Q340 3 232 76',(3,15,21,7),.67),
 G(226,251,'M468 -177L-118 -578',(13,18,24),.83),
)
UPRIGHT=(
 G(244,268,'M-110 -578L8 -64',(21,27,42,51),.7),
 G(257,276,'M-356 -95Q-52 -44 390 -157',(37,102,80,54),.7,1.29,1.9),
 G(269,282,'M350 -148L299 -170',(61,57),.6)
)
SKIP=(G(288,308,'M-347 -105Q-258 -163 -193 -80',(13,64,78,25),.8,1.53,1.87,1.34),)
PENNED=(G(279,300,'M-131 -590Q-247 -601 -393 -579',(11,46,74,41),.83,1.24,1.09,1.34),)
SAIL=(
 G(330,365,'M-120 -531Q-196 -525 -314 -448Q-334 -327 -437 -175',(4,17,32,37,42,19),.73,1.54,1.43,1.22),
 G(358,384,'M-423 -178Q-179 -192 -35 -195Q-102 -379 -119 -535',(13,28,47,38,26,34,11),.69,1.5,1.4,1.34),
 G(379,408,'M-127 -494Q-196 -494 -318 -272Q-281 -207 -115 -384',(21,74,93,85,77,42),.68,1.71,2.15,1.26),
 G(400,426,'M-107 -375Q-56 -197 -324 -210',(33,62,70,62,27),.87,1.47,1.71,1.41)
)
JIB_PAINT=(
 G(421,445,'M-74 -511Q191 -306 312 -168',(11,29,53,61,23),.77,1.74,2.1,1.24),
 G(439,465,'M279 -173Q180 -159 23 -166L-70 -479',(17,62,83,73,55,18),.78,1.63,2.28,1.27),
 G(459,480,'M-31 -361Q110 -236 253 -217',(22,63,77,62,16),.75,1.53,1.58,1.51),
)
TERN=(
 G(635,654,'M-316 -351Q-242 -378 -206 -326',(3,12,22,10),.65,1.3,1.38,1.15),
 G(644,666,'M-206 -318Q-191 -395 -122 -413',(9,17,22,19,2),.73,1.34,1.43,1.27),
 G(656,674,'M-168 -337Q-221 -319 -252 -277',(3,13,15,7),.94,1.18,1.62,1.41),
 # Follow the outer quills separately. They were the only parts that used to
 # fill from the pooled ink after the large brush had already left the cloth.
 G(635,646,'M-320 -341Q-272 -360 -252 -348',(1,9,13,4),.84,1.32,1.44,1.38),
 G(652,666,'M-172 -377Q-134 -400 -115 -402',(1,6,9,6,1),.8,1.34,1.21),
 G(663,674,'M-230 -302Q-259 -288 -271 -278',(2,9,5,1),.79,1.16,1.23),
)
def pen_gesture(frame,f,steps,p=RIG,col=SALMON):
 # The tool is the split nib itself. Pick the most recent charged stroke only.
 for g in reversed(steps):
  if g.a-2<=f<g.b+3:
   x,y,t,r=g.point(f,p)
   a=ease(f,g.a-2,g.a+2)*ease(f,g.b+3,g.b-.5)
   stylus(frame.c,x,y,14+r*.21,col,a,.5+sin(g.progress(f)*pi)*.46,angle=t+90)
   return
def diecut(c,f,pose=ICON):
 # The split of the mark is cut out of the paint. The hand releases at the same dot.
 if f<81:return
 s=move(f,81,102,1.68)
 with pose.save(c):
  x=mix(-9.46,1,s);y=mix(-48,-4,s)
  if s>0:
   fill(c,[(-12.4,-47),(-6.3,-47),(x+3.03,y-.65),(x-3.1,y+.69)],RICE)
   dot(c,x,y,3.04,RICE)
  size=8.35*strike(f,92,116)
  if size>.05:dot(c,x,y,size,RICE)
  if f<106:
   dot(c,x,y,3.13+(1-s)*.95,PLUM,.6*ease(f,106,95),.11)
@lru_cache(maxsize=3)
def engraved(width):
 # Keep the ivory split on the same ink plate as its red edge. It has to disappear with
 # the rest of the pigment when the graphite line is revealed beneath it.
 printed=Frame(width)
 printed.draw('dry',ICON)
 printed.draw('full',ICON)
 diecut(printed.c,128)
 return printed.pix
def logoform(frame,f):
 c=frame.c
 if f<22:
  impress(frame,'dry',MACRO,f,DRY,soft=.85,dye=.29,edge=3.1)
  g=DRY[0];x,y,t,r=g.point(f,MACRO)
  if f<14:
   # The breather in the nib, as a thick stroke first makes contact.
   stylus(c,x+r*.21,y,42+r*.053,SALMON,ease(f,14,6),.32,angle=t+90)
  for n in range(-2,3):
   a=5.1*n-4.3
   fx,fy,q,r=g.point(a,MACRO)
   burst(c,f,a,(fx+.46*r,fy-.56*r),9,623+n,22,q-29,36,6.6,18,gravity=.49)
  return
 if f<36:
  impress(frame,'dry',CROP,f,DRY,soft=.89,dye=.21,edge=3)
  burst(c,f,20,(1627,340),35,42,15,-42,55,6.8,21)
  return
 if f<129:
  frame.draw('dry',ICON)
  impress(frame,'full',ICON,f,HEAD,dye=.26,edge=2.41)
  pen_gesture(frame,f,HEAD,ICON)
  burst(c,f,51,ICON(-12,-38),15,223,13,-44,61,4.7,21)
  burst(c,f,76,ICON(32,8),22,199,17,-28,57,4.9,22)
  diecut(c,f)
 else:
  sand=wavefield(frame.w,'negative')
  t=17.7-(f-129)*.43
  k=frame.k
  frame.trace(engraved(frame.w),sand,t,1.17,(int(452*k),int(18*k),int(1477*k),int(977*k)))
def graphite(c,f):
 # The graphite charge touches the cap, races down the spar and leaves a slightly
 # asymmetric guide below the final line. It lifts as the hull takes the first ink.
 first='M-137 -615L3 -21'
 if f<135 or f>=251:return
 a=ease(f,247,206)
 with RIG.save(c):
  tracecurve(c,'M-140 -622L-114 -496L-77 -349L2 -18',f,131,157,DRAFT,8.35,a*.34,1.61)
  tracecurve(c,first,f,136,155,CARBON,5.21,a*.96,1.33)
  tracecurve(c,'M-138 -620L-94 -409L-41 -192',f,141,161,0x844042,1.92,a*.84,1.75)
  # A point of silver on a graphite edge. The two sea-facing edges are heavier.
  tracecurve(c,'M-133 -615L7 -17',f,146,164,CREAM,1.53,a*.68)
  tracecurve(c,'M-119 -535Q-264 -487 -325 -440',f,144,167,CARBON,4.4,a*.89)
  tracecurve(c,'M-450 -172Q-186 -194 -19 -189',f,155,175,CARBON,4.4,a*.9)
  tracecurve(c,'M-131 -572Q132 -354 379 -179',f,157,179,CARBON,2.1,a*.59)
  if f<191:
   tracecurve(c,'M-119 -593L-151 -581M-145 -599L-125 -586',f,139,145,CARBON,2.7,a*.78*ease(f,191,173))
 for j,u in enumerate((.05,.26,.54,.87)):
  x,y=RIG(mix(-137,3,u),mix(-615,-21,u))
  start=137+move(u,p=1/1.41)*19
  burst(c,f,start,(x,y),11,714+j,5.7,73,71,2.54,12,(0x263344,PLUM,CARBON),.34,.73)
def scribble(frame,f):
 c=frame.c
 a=ease(f,125,155)
 if a>0:frame.draw('sketch',ID,a*(.36+.13*ease(f,226,180)))
 impress(frame,'pencil',RIG,f+15,CONTOURS,alpha=1-.78*ease(f,257,414),edge=1.6)
 graphite(c,f)
 with RIG.save(c):
  tracecurve(c,HULL,f,131,166,CARBON,3.86,.94*ease(f,275,250),1.29)
  tracecurve(c,'M-351 -64Q-157 11 181 -63L409 -150',f,163,187,DRAFT,2.13,.77*ease(f,245,197))
  tracecurve(c,'M-331 -455Q-333 -317 -439 -170',f,153,181,DRAFT,2.5,.71*ease(f,367,332))
  tracecurve(c,MAIN,f,137,174,PLUM,3.16,.85*ease(f,373,337))
  tracecurve(c,JIB,f,149,187,PLUM,2.69,.84*ease(f,468,425))
def cutout(frame,f):
 if f<117:return
 # The puncture becomes a pencil's imprint. A little graphite snaps to the mast when the hole clears.
 x0,y0=ICON(1,-4);x1,y1=RIG(-137,-615)
 x,y=curve((x0,y0),(946,260),(x1,y1),move(f,120,137,1.35))
 r=mix(48,9,move(f,118,136,1.47))
 if f>=137:
  u=move(f,137,156,1.41)
  x,y=RIG(mix(-137,3,u),mix(-615,-21,u))
  r=9+3.1*math.sin(math.pi*u)
 opacity=ease(f,117,127)*ease(f,159,151)
 dot(frame.c,x,y,r,CARBON,opacity)
 dot(frame.c,x,y,r*.44,RICE,opacity)
 if f<145:pen(frame.c,[(x,y),(x-.34*r,y-1.11*r)],RICE,r*.31,opacity)
def printship(frame,f):
 # Interior cuts are driven by pigment. Empty paper remains where the sky will arrive later.
 if f<168:return
 impress(frame,'base',RIG,f,SKELETON)
 impress(frame,'main2',RIG,f,SAIL)
 impress(frame,'jib',RIG,f,JIB_PAINT)
 impress(frame,'upper',RIG,f,UPRIGHT)
 if 276<=f<311:
  if f<300:
   layer=Frame(frame.w)
   flag(layer,RIG,0)
   frame.trace(layer.pix,wash(frame.w,PENNED,RIG,complete=True),f)
  else:flag(frame,RIG,0)
  if f<310:
   layer=Frame(frame.w)
   skipper(layer,RIG,0)
   frame.trace(layer.pix,wash(frame.w,SKIP,RIG,complete=True),f)
  else:skipper(frame,RIG,0)
 elif f>=311:
  skipper(frame,RIG,0);flag(frame,RIG,0)
 impress(frame,'hull',RIG,f,HULL_INK)
 if 329<=f<484:
  pen_gesture(frame,f,SAIL if f<421 else JIB_PAINT,RIG)
  burst(frame.c,f,364,RIG(-428,-181),11,32,12.9,-117,62,3.71,16)
  burst(frame.c,f,445,RIG(306,-171),13,26,10.3,-31,68,3.55,19)
def thread_pressure(f,shade=True):
 # A soft ridge moves with the pen. The sail is held by its three spars as the material
 # turns into the light, then relaxes before the bird is painted across it.
 x,y,a,h,mask,camber,q,dx,dy=surface('main')
 front=-375+303*ease(f,510,618)
 strength=ease(f,511,543)*ease(f,635,605)
 ridge=np.exp(-((x-front-21*np.sin(4*h))/86)**2)
 z=(camber*.12+14.2*ridge*mask)*strength
 q[:,:,0]=x+.145*z
 q[:,:,1]=y+.178*z
 zy,zx=np.gradient(z,dy,dx)
 q[:,:,4]=np.clip(.76+.24*(1+.58*zx+.66*zy)/np.sqrt(1+zx*zx+zy*zy),.82,1.12)
 # A narrow, curved hollow runs just above the seam. The lettering sits
 # in that pocket as the raised ridge turns away from the warm horizon.
 if shade:
  t=np.clip((x+348)/252,0,1)
  strip=y+328+33*t*(1-t)+.045*(x+206)
  falloff=np.exp(-((x+206)/146.)**4-(strip/46)**2)
  q[:,:,4]*=1-(.166-.066*t)*falloff*ease(f,512,553)*ease(f,667,625)
 return q
def thread(c,f):
 """The cream ink crosses a seam, lifts three pieces of type, then blows off into wing feathers."""
 q=textink('Draw the wind',72,458,-.023)
 openf=move(f,521,552,1.47)
 free=move(f,623,667,1.53)
 cx=960;cy=510
 # Primaries travel at different speeds, but hold on a single baseline before the gust.
 band=CLOTH.map('M-341 -302Q-211 -329 -68 -308')
 if f<650:
  a=ease(f,527,538)*ease(f,651,625)
  tracecurve(c,band,f,513,563,0xffd675,2.65,a*.86)
  if f<573:
   m=sk.PathMeasure(band,False,3)
   dotpos,dr=m.getPosTan(m.getLength()*move(f,513,563,1.24))
   dot(c,dotpos.x(),dotpos.y(),4.1,SALT,a*ease(f,573,555))
 for idx,g in enumerate(q.clusters):
  x=g.anchor()[0]
  p=(x+238)/476
  n=g.start
  group=0 if n<4 else (1 if n<8 else 2)
  local=move(f,513+group*6,544+group*6,1.52)
  lifted=move(f,616+18*(1-p),660+14*(1-p),1.68)
  if local<.001 or lifted>.99:continue
  stop=(1-local)
  delta=stop*(([96,-12,-95])[group])
  z=.84+.16*local
  flight=lifted*(122+176*p)
  x0=cx+x+delta+flight*(p-.65)
  y0=cy+stop*(82+sin(p*pi)*15)+18*lifted
  bend=sin(f*.089+p*2.35)*5.7*ease(f,537,562)
  y0+=bend-lifted**1.45*(45+178*p)+28*lifted*sin(p*tau-.2)
  tilt=stop*(2*p-1)*18+cos(f*.089+p*2.35)*1.62-lifted*(8+29*p)
  scale=z*(1-lifted**1.52*.85)
  fade=ease(local,.05,.79)*ease(lifted,.83,.33)
  with saved(c,x0,y0,scale,tilt):
   c.translate(-x,0)
   if local<.92:c.clipRect(rect(-800,-200,1600,200+mix(-31,45,ease(local,.04,.96))))
   fill(c,g.path,SALT,fade)
 # The final ascending stroke gathers the right wing of the painted emblem.
 s=ease(f,612,657)*ease(f,668,646)
 if s>0:
  tracecurve(c,'M790 573C942 610 1034 619 1133 438Q1246 304 1379 226',f,626,658,CREAM,2.7,s*.82)
  tracecurve(c,'M916 599C1101 640 1117 361 1341 259',f,629,662,CREAM,1.58,s*.61)
def inkflow(frame,f):
 frame.clear(RICE)
 if f<159:
  if f>=121:scribble(frame,f)
  logoform(frame,f)
  cutout(frame,f)
  return
 if f<514:
  scribble(frame,f)
  printship(frame,f)
  ramp=move(f,304,339,1.74)
  rail(frame.c,0,0,ease(f,469,483)*2,ramp,press=rising(f,328,15))
  if f>=485:
   a=ease(f,485,498)
   x,y=segment((1651,1008),(1655,837),(1151,810),(688,370),move(f,485,515,1.45))
   stylus(frame.c,x,y,13+17*a,CREAM,a,0,angle=-48)
  return
 if f<686:
  frame.draw('sketch',ID,.1)
  frame.draw('base',CLOTH)
  frame.mesh('main2',thread_pressure(f),CLOTH)
  frame.draw('jib',CLOTH)
  with saved(frame.c,0,-6):thread(frame.c,f)
  impress(frame,'mark',CLOTH,f,TERN,edge=2.17,dye=.15)
  burst(frame.c,f,650,CLOTH(-137,-398),12,38,12.3,-41,61,4.3,18,(CREAM,0xffdb89),.24)
  return
 raise ValueError(f)

