"""A print-space mask travels along measured channels in the USGS crop.
 
HSL modifies the source cyan range only. The temporary color front is a graphic
metaphor. Distances are measured along a hand-fitted centerline in plate pixels.
Nothing from this intermediate mask is part of the finished printed page.
"""
from stock import *
from functools import lru_cache as cache
import plate
from plate import cv, SIDE
import os

# The editorial closeup, including the bleed below the caption.
STEM=((2314,575),(2125,694),(1932,749),(1870,825),(1903,1014),(1810,1117),
      (1623,1063),(1568,1149),(1564,1233),(1520,1355),(1521,1502),(1601,1697))
HERO_Z=1.48
HERO_X=-1238
HERO_Y=-1058
HERO=(HERO_X,HERO_Y,SIDE*HERO_Z,SIDE*HERO_Z)
# Sample at the source water bend where the right side of the crop was clipped.
WATER_X,WATER_Y=1886.5,1037.5
HEIGHT=808

def point(x,y):
 return HERO_X+x*HERO_Z,HERO_Y+y*HERO_Z

def arrival(W0=640,H0=278):
 from scipy.interpolate import CubicSpline
 from scipy.spatial import cKDTree
 v=np.array(STEM)
 d=np.hypot(*np.diff(v,axis=0).T)
 t=np.cumsum(np.r_[0,d])
 p=CubicSpline(t,v,bc_type='natural')
 t0=np.linspace(0,t[-1],700)
 center=p(t0)
 tree=cKDTree(center)
 yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32)
 plane=np.stack((W*(xx+.5)/W0,HEIGHT*(yy+.5)/H0),axis=-1)
 xy=(plane-[HERO_X,HERO_Y])/HERO_Z
 delta,idx=tree.query(xy,workers=1)
 # A two-pass front. Half the speed in the cutoffs. The join to the last
 # strata is softly modulated by distance from the active water course.
 s=t0[idx]+np.minimum(110,delta*.59)
 p=np.clip((s-248)/(1030-248),0,1)
 p=.45*cv.GaussianBlur(p,(0,0),5.6)+.55*cv.GaussianBlur(p,(0,0),1.6)
 p=cv.resize(p,(W,HEIGHT),interpolation=cv.INTER_CUBIC)
 return (np.clip(p,0,1)*255+.5).astype(np.uint8)

def array(i=0):
 return cv.cvtColor(cv.imread(str(bench.P/'cache'/f'plate-{i}.png')),cv.COLOR_BGR2RGB)
def bake():
 bench.budget()
 t=arrival()
 base=array(0)
 # The source envelope is retained as a physical alpha layer for one graphic shot.
 matte=np.empty((SIDE,SIDE),np.uint8)
 for y in range(0,SIDE,192):
  h,l,s=cv.split(cv.cvtColor(base[y:y+192].astype(np.float32)/255,cv.COLOR_RGB2HLS))
  q=plate.cyan_weights(h)*np.clip(s*1.67,0,1)*np.clip(l*9.3-.1,0,1)
  matte[y:y+192]=np.uint8(255*q+.5)
  if y%576==0:bench.budget()
 cv.imwrite(str(bench.P/'cache'/'water.png'),matte)
 cv.imwrite(str(bench.P/'cache'/'travel.png'),t)
 # The macro sample is a real 12×12 px box-average aligned with the selected bend.
 for n in [12]:
  h=SIDE//n-1
  x,y=int(WATER_X%n)-n//2,int(WATER_Y%n)-n//2
  x%=n;y%=n
  dest=cv.resize(base[y:y+h*n,x:x+h*n],(h,h),interpolation=cv.INTER_AREA)
  cv.imwrite(str(bench.P/'cache'/f'lattice-{n}.png'),cv.cvtColor(dest,cv.COLOR_RGB2BGR))
  print('macro sample',n,x,y,h,dest[round((WATER_Y-y)/n-.5),round((WATER_X-x)/n-.5)])
 print('matte',matte.nbytes,round(float(matte.mean())/255,5))
 print('flight',t.shape,[round(float(v),3) for v in np.percentile(t[:,864:],[0,20,65,90,100])])
FILM='premul'
@cache(4)
def coating(grade,solid,cut,mode):
 raw=array(grade)
 matte=read('water',0)
 if solid is not None:
  rgb=[(solid>>k)&255 for k in [16,8,0]]
  raw[:,:,:]=rgb
 if cut:matte=cv.subtract(255,matte)
 rgba=cv.merge([*cv.split(raw),matte])
 if mode=='direct':return photo(rgba)
 # Filter the color and its alpha together. Isolated droplets keep their
 # luminance when they pass through the small letters or printing plate.
 premul=cv.cvtColor(rgba,cv.COLOR_RGBA2mRGBA)
 src=sk.Image.fromarray(premul,colorType=sk.kRGBA_8888_ColorType,
                         alphaType=sk.kPremul_AlphaType,copy=True)
 return src.withDefaultMipmaps()
def merged(grade=2,solid=None,cut=False):
 return coating(grade,solid,cut,FILM)
def read(name,kind=1):
 return cv.imread(str(bench.P/'cache'/(name+'.png')),kind)
@cache(1)
def macro(n=12):
 img=read(f'lattice-{n}')
 return photo(cv.cvtColor(img,cv.COLOR_BGR2RGB)),(int(WATER_X%n)-n//2)%n,(int(WATER_Y%n)-n//2)%n
def lattice(c,x,y,scale,n=12):
 img,a,b=macro(n)
 w=n*scale*img.width()
 draw(c,img,(x-(WATER_X-a)*scale,y-(WATER_Y-b)*scale,w,w),sampling=NEAR)
@cache(5)
def sampling(i):
 s,c=canvas(W,HEIGHT)
 c.resetMatrix()
 plate.place(c,i,rect=HERO)
 return srgb(s)[:,:,:3].copy()
@cache(1)
def travel():
 return read('travel',0)
def easing(u):
 u=np.clip(u,0.,1.)
 return u*u*(3-2*u)

# Local progress is staggered ~0.6 seconds down the bend.
def lane(t,shift=0):
 q=np.arange(256,dtype=np.float32)/255.
 return easing((t-shift-648-q*38)/36)
def fronts(t):
 h=lane(t)
 a=np.clip(h*1.7,0,1)
 b=np.clip(h*1.7-1,0,1.)/.70
 l=lane(t,13)
 return a,b,l
def image_on(c,i,lookup):
 if not np.any(lookup>.002):return
 if np.all(lookup>=.998):
  with inside(c,(0,0,W,HEIGHT)):plate.place(c,i,rect=HERO)
  return
 a=cv.LUT(travel(),np.uint8(np.clip(255*lookup+.5,0,255)))
 rgba=cv.merge([*cv.split(sampling(i)),a])
 draw(c,photo(rgba),(0,0,W,HEIGHT))
def selective(c,t):
 if t<=648:
  plate.place(c,0,rect=HERO)
  return
 if t>=735:
  plate.place(c,2,rect=HERO)
  return
 # Opaque registered base with successive H/S/L steps. All stops use the
 # same real plate and leave non-cyan pixels unchanged.
 with inside(c,(0,0,W,HEIGHT)):
  plate.place(c,0,rect=HERO)
  A,B,L=fronts(t)
  image_on(c,4,A)
  image_on(c,1,B)
  image_on(c,2,L)
def lift(c,region=HERO,z=1,opacity=1,solid=None,grade=2):
 import dotgain
 src=merged(grade,solid)
 sampler=LINEAR if FILM=='direct'else dotgain.sampling(c,src,region)
 draw(c,src,region,sampling=sampler,opacity=opacity)
if __name__=="__main__":
 if not os.getenv('CINETIC_JOB_CAPPED'):raise RuntimeError('Run the material bake through queue_run.py')
 bake()
