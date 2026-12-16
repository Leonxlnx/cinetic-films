"""Windward | deterministic art plates. Draw vector contours at their closest photography scale.
A roughness field gives dry edges; fine pigment is in the image rather than a screen-space overlay.
Usage through queue_run.py only for a complete cache build.
"""
import gc
from cutter import *
from sea import *
BGRA=sk.ColorType.kBGRA_8888_ColorType
PRE=sk.AlphaType.kPremul_AlphaType
Q=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)
LIN=sk.SamplingOptions(sk.FilterMode.kLinear)
DRAFT=0x51677b
STOCK=0xffeed2
def draught(c,d,n,w,a=1,col=DRAFT,seed=0):
 g=random.Random(seed)
 for i in range(n):
  with saved(c,g.gauss(0,w*.7),g.gauss(0,w*.7),1,g.gauss(0,.1)):
   pen(c,d,col,g.uniform(.4,w),a*g.uniform(.22,.77))
def boatpencil(c):
 for j,d in enumerate([
  'M-315 -458Q-198 -535 -128 -532M-326 -462Q-330 -304 -449 -174',
  'M-124 -542Q-112 -348 -23 -189',
  'M-320 -450Q-259 -335 -373 -176M-215 -512Q-183 -353 -302 -165M-134 -530Q-88 -348 -194 -189',
  'M-410 -215Q-233 -247 -15 -221M-362 -284Q-182 -339 -26 -313M-345 -366Q-174 -423 -73 -390',
  'M-80 -532Q115 -422 322 -163M-74 -531Q-19 -333 10 -162',
  'M-23 -492Q182 -317 173 -135M-41 -502Q172 -321 82 -142',
  'M-22 -335Q90 -323 146 -355M-7 -256Q128 -239 221 -286M3 -226Q184 -201 276 -253',
  'M-247 -176Q-70 -205 5 -171Q210 -146 353 -174',
  'M-459 -188L-16 -169M-310 -469L-276 -362M-338 -374L-281 -339M-465 -156L-404 -200',
  'M-332 -444L-283 -420M-144 -533L-102 -451M-83 -497Q100 -371 316 -178',
  'M-428 -172L-377 -192M-82 -537L-64 -451M-46 -180L-97 -213',
  'M-514 42Q-105 70 447 -77M-510 -89L457 -152M-418 27L-262 53M-358 -47L-264 74',
  'M-102 -563L22 -68M-146 -624L-7 -13'
 ]):draught(c,d,3,2.1,.38,seed=j)
 for k,x,y,theta in [(11,-240,-339,-19),(23,-320,-222,-10),(64,-66,-214,13),(14,183,-215,-23)]:
  with saved(c,x,y,1,theta):
   g=random.Random(k)
   for j in range(13):
    dx=g.uniform(-28,37)
    pen(c,[(dx-9,g.uniform(-9,-32)),(dx+10,g.uniform(10,26))],DRAFT,g.uniform(.7,1.9),g.uniform(.16,.42))
def sketches(c):
 # Early construction lines survive the first two edits.
 for j,d in enumerate([
  'M-95 651 Q1009 666 2083 637M58 658Q938 664 1617 649',
  'M-110 374L71 390L152 422L215 426L272 411Q327 439 338 485L419 544L458 619L688 668L895 693',
  'M239 416L243 326L267 319L272 414M233 316L257 297L274 319ZM243 340L270 341M243 363L270 361M251 295L256 279',
  'M58 432Q309 447 450 531L626 609L818 656M1333 637L1612 526L1869 388L2056 321',
  SWELL,
  'M1375 719Q1602 591 1651 494Q1681 403 1571 441Q1515 454 1511 483',
  'M1580 636Q1737 478 1691 381Q1869 464 1740 655',
  'M-190 552Q21 474 196 584Q350 694 663 685',
  'M-175 645C274 817 444 764 865 745M276 748Q562 828 869 735M-47 675Q197 770 418 768',
  'M1009 747C1721 670 1627 490 2075 517M1196 722Q1525 673 1650 575',
  'M1372 646C1401 499 1313 532 1233 631Q1125 760 728 749M616 734Q527 603 427 679',
  'M-82 737Q102 679 179 799Q311 954 629 936M822 935Q1410 946 1729 757',
  'M-39 798Q144 789 235 899Q459 1078 913 917M582 994Q1423 1002 1864 715',
  'M83 641Q397 811 672 806Q441 899 304 900'
 ]):draught(c,d,3,3,.54,seed=j+11)
 for k in range(3):dot(c,698+k*1.3,482,228-k*4,DRAFT,.32,k*.64+1)
 for seed,x,y,w in [(201,97,446,237),(203,238,545,143),(3,1517,569,235),(9,423,833,377)]:
  strokes(c,seed,(x,y,x+w,y+96),104,DRAFT,(-.7,1),119,4,.34)
def back(c):
 wires(c);pole(c);deck(c)
def upper(c):
 spars(c);cabin(c)
def bare(c):
 pen(c,MAIN,RED,6);pen(c,JIB,RED,6)
def billow(c):
 # In the close-up the sailor is seen under a modest angle from below.
 mast=0
 puffin(c)
PLATES={
 # x0 y0 x1 y1, density, nib width, grain strength, pigment seed
 'base':(back,(-502,-633,486,146),3.7,.45,.86,37),
 'upper':(upper,(-183,-614,431,26),3.7,.38,.9,67),
 'hull':(hull,(-399,-598,496,126),3.5,.4,.95,177),
 'pencil':(boatpencil,(-557,-651,515,147),3.3,.86,1.25,8),
 'sketch':(sketches,(-36,-12,1956,1090),1.6,1.24,1.22,441),
 'bare':(bare,(-480,-571,357,-103),3.8,.34,.62,716),
 'main':(mainsail,(-484,-558,-7,-141),4.65,.71,1.06,755),
 'main2':(lambda c:mainsail(c,2),(-484,-558,-7,-141),4.65,.71,1.06,755),
 'mark':(symbol,(-345,-430,-66,-251),5,.72,1.04,775),
 'jib':(foresail,(-104,-543,353,-88),4.55,.65,1.04,440),
 'captain':(billow,(-406,-181,-146,-31),5.25,.4,1.02,134),
 'pennant':(pennant,(-421,-666,-94,-533),4,.89,.98,671),
 'sky':(sky,(-45,-42,1965,1126),1.64,.96,.96,885),
 'left':(leftwave,(-156,255,992,1089),1.8,1.28,1.17,971),
 'right':(rightwave,(951,181,2121,988),2.02,1.24,1.14,734),
 'shoal':(shoal,(-196,318,2135,1251),1.74,1.34,1.13,31),
 'stem':(stem,(688,320,1777,901),2.55,1.13,1.22,794),
 'stern':(stern,(122,468,1131,873),2.41,1.39,1.11,447),
 'front':(front,(-220,458,2144,1305),1.81,1.47,1.13,969),
}
def info(w,h):return sk.ImageInfo.Make(int(w),int(h),BGRA,PRE)
def align(x):return int(math.ceil(x/8))*8
def raster(func,bb,den):
 x0,y0,x1,y1=bb
 w,h=align((x1-x0)*den),align((y1-y0)*den)
 pix=np.zeros((h,w,4),np.uint8)
 s=sk.Surface.MakeRasterDirect(info(w,h),pix)
 c=s.getCanvas();c.scale(den,den);c.translate(-x0,-y0)
 func(c);s.flushAndSubmit()
 return pix
def tooth(im,den,ink,strength,seed):
 """Multi-scale dry contact edge with crackle, pigment pooling and a low frequency variable pressure."""
 g=np.random.default_rng(seed)
 h,w=im.shape[:2]
 shape=h,w
 def field(d,s=1,y=None):
  Y=max(2,round(h/(den*(d if y is None else y))))
  X=max(2,round(w/(den*d)))
  r=g.standard_normal((Y,X),np.float32)
  if (Y,X)!=shape:r=cv.resize(r,(w,h),interpolation=cv.INTER_CUBIC)
  if s!=1:r*=s
  return r
 def side():
  z=field(17,.34);z+=field(4.3,.32);z+=field(1.7,.25);z+=field(.82,.19);z+=field(.36,.14)
  z*=ink*den
  return z
 x=side();x+=np.arange(w,dtype=np.float32)[None,:]
 y=side();y+=np.arange(h,dtype=np.float32)[:,None]
 out=cv.remap(im,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
 del x,y
 wool=field(74,2.7);wool+=field(19,1.95);wool+=field(6,1.65)
 grain=field(.55,5.3);grain+=field(1.3,3.8);grain+=field(2.4,1.66);grain+=wool
 del wool
 # Scuffed patches, ragged dry bristles and traces of uncovered support.
 fibers=field(8,1,.61)
 crust=field(.88)+field(3.21,.33)+field(11,.32)+field(77,.23)
 grain+=np.maximum(0,crust-2.1)*29
 grain-=np.maximum(0,-crust-2.14)*15
 grain+=np.maximum(0,fibers-1.6)*11
 grain-=np.maximum(0,-fibers-1.5)*7
 del crust,fibers
 a=out[:,:,3]
 grain*=strength
 grain*=a;grain/=255
 # Premultiplied painted pixels. Never add light to an empty pixel.
 for j in range(3):
  v=out[:,:,j].astype(np.float32)
  v+=grain
  np.minimum(v,a,out=v);np.maximum(v,0,out=v)
  out[:,:,j]=np.round(v)
 return out
def location(k):return D/'cache'/(k+'.npy')
def bake(k):
 assert_budget();t=time.perf_counter()
 func,bb,den,ink,strength,seed=PLATES[k]
 im=tooth(raster(func,bb,den),den,ink,strength,seed)
 p=location(k)
 temp=p.with_suffix('.tmp')
 with temp.open('wb') as f:np.save(f,im)
 temp.replace(p)
 print(f'{k:<10} {p.stat().st_size/1048576:6.1f} MiB in {time.perf_counter()-t:5.2f}s',flush=True)
@lru_cache(maxsize=42)
def get(k):
 pix=np.load(location(k),mmap_mode='r')
 return sk.Image.fromarray(pix,BGRA,PRE,copy=True).withDefaultMipmaps()
def plate(c,k,alpha=1,pa=None):
 if alpha<=0:return
 func,bb,den,*_=PLATES[k]
 with saved(c,bb[0],bb[1],1/den):
  c.drawImage(get(k),0,0,Q,pa or (None if alpha>=1 else paint(0,alpha)))
def ship(c):
 for k in ['base','main','jib','upper','captain','pennant','hull']:plate(c,k)
def fleet(c):
 plate(c,'sky');plate(c,'left')
 with saved(c,39,0):plate(c,'right')
 with saved(c,1020,702,1,-5):ship(c)
 for k in ['shoal','stem','stern','front']:plate(c,k)
def test():
 s=sk.Surface(1920,1080);c=s.getCanvas()
 t=time.perf_counter();fleet(c);print('read',time.perf_counter()-t,flush=True)
 save(s,'stills/pigment.jpg')
 t=time.perf_counter()
 for i in range(8):
  with saved(c,-i,-i,1.05+i*.02):fleet(c)
 print('draw sec/frame',(time.perf_counter()-t)/8,flush=True)
 save(s,'stills/pigment-detail.jpg')
if __name__=='__main__':
 keys=sys.argv[1:]
 todo=[k for k in PLATES if not location(k).exists()] if not keys else [k for k in keys if k in PLATES]
 for k in todo:bake(k)
 if not keys or 'test' in keys:test()

