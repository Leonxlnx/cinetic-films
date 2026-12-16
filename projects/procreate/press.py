"""Nibsail / Windward. Fixed art coordinates, premultiplied covers, CPU rendering only."""
from pigment import *
from dataclasses import dataclass
import platform,os,ctypes,hashlib,subprocess
from ctypes import c_int as I,c_float as R,c_void_p as P,c_uint32 as U
CACHE=D/'cache'
SCRIPTS=D.parents[1]/'cinetic-studio/scripts'
WIN=os.name=='nt'
KERNEL=D/'ink.cpp'
DLL=CACHE/('ink-'+hashlib.sha256(KERNEL.read_bytes()).hexdigest()[:14]+('.dll' if WIN else '.so'))
def compile_kernel(force=False):
 if DLL.exists() and not force:return DLL
 assert_budget()
 env={**os.environ,'TEMP':str(CACHE),'TMP':str(CACHE),'TMPDIR':str(CACHE)}
 if WIN:
  vf=Path(os.environ['ProgramFiles(x86)'])
  tools=sorted(vf.glob('Microsoft Visual Studio/*/*/VC/Tools/MSVC/*/bin/Hostx64/x64/cl.exe'))
  if not tools:raise FileNotFoundError('Visual C++ x64 compiler not found')
  compiler=max(tools,key=lambda p:tuple(map(int,p.parents[3].name.split('.'))));vc=compiler.parents[3];kits=vf/'Windows Kits/10'
  win=max(x for x in (kits/'Include').iterdir() if (x/'ucrt/stdio.h').is_file() and (kits/'Lib'/x.name/'um/x64/kernel32.lib').is_file())
  lib=kits/'Lib'/win.name
  env['PATH']=str(compiler.parent)+';'+env.get('PATH','')
  env['INCLUDE']=';'.join(map(str,[vc/'include',win/'ucrt',win/'shared',win/'um']))
  env['LIB']=';'.join(map(str,[vc/'lib/x64',lib/'um/x64',lib/'ucrt/x64']))
  args=[str(compiler),'/std:c++17','/nologo','/O2','/MT','/fp:precise','/EHsc','/LD',str(KERNEL),'/Fo'+str(DLL.with_suffix('.obj')),'/Fe'+str(DLL),'/link','/NOLOGO','/INCREMENTAL:NO']
 else:args=['g++','-std=c++17','-O3','-msse2','-fPIC','-shared',str(KERNEL),'-o',str(DLL)]
 subprocess.run(args,cwd=CACHE,env=env,check=True)
 return DLL
@lru_cache(maxsize=1)
def lib():
 if not DLL.is_file():raise RuntimeError('Compile the renderer through the queue first with press.py --compile.')
 library=ctypes.CDLL(str(DLL))
 def bind(name,*args):
  func=getattr(library,'ink_'+name)
  func.argtypes=args;func.restype=None
 bind('affine',P,I,I,P,I,I,P,I,I,I,I,I,I)
 bind('mesh',P,I,I,P,I,I,P,I,I,I)
 bind('bird',P,P,I,I,P,I,I,P,I,I,I,U)
 bind('stamp',P,I,I,P,I,U)
 bind('reveal',P,I,I,P,I,I,P,I,I,I,I,P,R,R,R,R,U,I,I)
 bind('trace',P,I,I,P,P,R,R,I,I,I,I,I)
 return library
def ptr(ar):return ar.ctypes.data
def valid(ar,dt=np.uint8,dims=3,channels=4):
 return ar.dtype==dt and ar.flags['C_CONTIGUOUS'] and ar.ndim==dims and (dims!=3 or ar.shape[2]==channels)
def bounds(t,bb):
 x,y,r,b=bb
 if abs(t.rot)<1.e-9:return t.x+t.s*x,t.y+t.s*y,t.x+t.s*r,t.y+t.s*b
 pts=[t(x,y),t(r,y),t(x,b),t(r,b)]
 return min(v[0] for v in pts),min(v[1] for v in pts),max(v[0] for v in pts),max(v[1] for v in pts)
def union(a,b):
 return min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])
def curve(a,b,c,t):
 u=1-t
 return tuple(u*u*x+2*u*t*y+t*t*z for x,y,z in zip(a,b,c))
def pblend(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
def segment(a,b,c,d,t):
 return tuple((1-t)**3*x+3*t*(1-t)**2*y+3*t*t*(1-t)*z+t**3*w for x,y,z,w in zip(a,b,c,d))
@dataclass(frozen=True)
class Pose:
 x:float=0.
 y:float=0.
 s:float=1.
 rot:float=0.
 @property
 def cs(self):
  deg=math.radians(self.rot)
  return self.s*cos(deg),self.s*sin(deg)
 def __call__(self,x,y):
  a,b=self.cs
  return self.x+a*x-b*y,self.y+b*x+a*y
 def __matmul__(self,local):
  x,y=self(local.x,local.y)
  return Pose(x,y,self.s*local.s,self.rot+local.rot)
 def invert(self):
  a,b=self.cs
  d=self.s*self.s
  return Pose((-self.x*a-self.y*b)/d,(self.x*b-self.y*a)/d,1/self.s,-self.rot)
 def affine(self):
  a,b=self.cs
  return (a,-b,self.x,b,a,self.y)
 def save(self,c):
  return saved(c,self.x,self.y,self.s,self.rot)
 def map(self,q):
  return shapeat(q,self.x,self.y,self.s,self.rot)
 @staticmethod
 def pinned(x,y,target=(960,540),s=1.,rot=0.):return Pose(*target,s,rot)@Pose(-x,-y)
 @staticmethod
 def interpolate(p,q,t):return Pose(mix(p.x,q.x,t),mix(p.y,q.y,t),p.s*(q.s/p.s)**t,mix(p.rot,q.rot,t))
def shapeat(p,x,y,s=1,deg=0):
 q=sk.Path();aspath(p).transform(sk.Matrix.MakeAll(*Pose(x,y,s,deg).affine(),0,0,1),q)
 return q
ID=Pose()
RIG=Pose(1020,702,1,-5)
@dataclass(eq=False)
class Plate:
 data:np.ndarray
 x:float=0.
 y:float=0.
 den:float=1.
 def __post_init__(self):
  assert valid(self.data)
  self.h,self.w=self.data.shape[:2]
  self.pose=Pose(self.x,self.y,1/self.den)
 @property
 def box(self):return self.x,self.y,self.x+self.w/self.den,self.y+self.h/self.den
 @property
 def native(self):return ptr(self.data),self.w,self.h
 def skia(self):return sk.Image.fromarray(self.data,BGRA,PRE,copy=False)
 def draw(self,c,alpha=1):
  with self.pose.save(c):c.drawImage(self.skia(),0,0,LIN,paint(0,alpha))
 def crop(self,x0,y0,r,b):
  a=max(0,math.floor((x0-self.x)*self.den));j=max(0,math.floor((y0-self.y)*self.den))
  x=min(self.w,math.ceil((r-self.x)*self.den));y=min(self.h,math.ceil((b-self.y)*self.den))
  return Plate(np.ascontiguousarray(self.data[j:y,a:x]),self.x+a/self.den,self.y+j/self.den,self.den)
 @lru_cache(maxsize=48)
 def mip(self,k):
  if k<=0:return self
  den=self.den*2**(-k/2)
  z=den/self.den
  out=cv.resize(self.data,None,fx=z,fy=z,interpolation=cv.INTER_AREA)
  return Plate(out,self.x,self.y,den)
 def sample(self,min_density):
  # Each shot requests a constant tier to avoid visible switching during playback.
  k=max(0,int(2*math.log2(self.den/max(.045,min_density))+.06))
  return self.mip(k) if k else self
 def __repr__(self):return f'Plate({self.w}x{self.h}, {self.den:.2f} px/u)'
@lru_cache(maxsize=54)
def source(key):
 if isinstance(key,Plate):return key
 func,bb,den,*_=PLATES[key]
 return Plate(np.load(location(key),mmap_mode='r'),bb[0],bb[1],den)
def plate_from(func,bb,den=1):
 return Plate(raster(func,bb,den),bb[0],bb[1],den)
@dataclass(eq=False)
class Field:
 values:np.ndarray
 left:int=0
 top:int=0
 def __post_init__(self):
  assert valid(self.values,np.float32,2)
  self.h,self.w=self.values.shape
 @property
 def native(self):return ptr(self.values),self.w,self.h
 def stamp(self,stamps,seed=12):
  stamps=np.ascontiguousarray(stamps,np.float32)
  assert stamps.ndim==2 and stamps.shape[1]==9 and np.all(np.isfinite(stamps))
  lib().ink_stamp(*self.native,ptr(stamps),len(stamps),seed)
 @classmethod
 def blank(cls,w=1920,h=1080,left=0,top=0,start=100000.):return cls(np.full((h,w),start,np.float32),left,top)
def mipmap(img,pose,level=None):
 if isinstance(img,str):img=source(img)
 return img.sample(level if level else pose.s)
def sampler_to_source(world,img,left=0,top=0):
 return Pose(-.5,-.5)@((world@img.pose).invert())@Pose(left+.5,top+.5)
def u8(a):return min(256,max(0,round(a*256)))
class Frame:
 def __init__(self,width=1920,height=None,pix=None,alpha=False):
  self.w=int(width)
  self.h=int(height or round(width*9/16))
  self.pix=pix if pix is not None else np.zeros((self.h,self.w,4),np.uint8)
  assert valid(self.pix) and self.pix.shape==(self.h,self.w,4) and self.pix.flags['WRITEABLE']
  self.surface=sk.Surface.MakeRasterDirect(info(self.w,self.h),self.pix)
  self.canvas=self.surface.getCanvas()
  self.k=self.w/1920
  self.output=Pose(0,0,self.k)
  self.canvas.scale(self.k,self.k)
  self.c=self.canvas
  self.native=(ptr(self.pix),self.w,self.h)
 def clear(self,col):
  self.c.clear(tint(col))
 def save(self,path):
  save(self.surface,path)
 def draw(self,img,pose=ID,alpha=1,level=None,exposure=None,samples=1,window=None):
  if alpha<=0 or pose.s<=.001:return
  full=self.output@pose
  src=mipmap(img,full,(level or pose.s)*self.k)
  a=b=full
  if exposure:
   a,b=(self.output@e for e in exposure)
  bb=bounds(a,src.box)
  if b!=a:bb=union(bb,bounds(b,src.box))
  if window:
   bb=(max(bb[0],window[0]*self.k),max(bb[1],window[1]*self.k),min(bb[2],window[2]*self.k),min(bb[3],window[3]*self.k))
  if bb[0]>=self.w or bb[1]>=self.h or bb[2]<=0 or bb[3]<=0:return
  if exposure and not samples:
   x,y,r,d=src.box
   movement=max(math.dist(a(i,j),b(i,j)) for i,j in [(x,y),(r,y),(x,d),(r,d)])
   samples=max(1,min(48,math.ceil(movement/1.58)))
  if samples<2:
   aa=sampler_to_source(full,src).affine();ab=aa
  else:
   aa=sampler_to_source(a,src).affine();ab=sampler_to_source(b,src).affine()
  mat=(R*12)(*aa,*ab)
  clip=(math.floor(bb[0]),math.floor(bb[1]),math.ceil(bb[2]),math.ceil(bb[3]))
  lib().ink_affine(*self.native,*src.native,mat,*clip,u8(alpha),samples)
 def track(self,img,fun,f,alpha=1,level=None,shutter=.38):
  p=fun(f)
  self.draw(img,p,alpha,level=level,exposure=(fun(f-shutter*.5),fun(f+shutter*.5)),samples=0)
 def mesh(self,img,xyuv,pose=ID,alpha=1,level=None):
  """xyuv rows are projected position xy, original art uv and a lighting scalar."""
  if alpha<=0:return
  full=self.output@pose
  src=mipmap(img,full,(level or pose.s)*self.k)
  arr=np.empty_like(xyuv,dtype=np.float32,order='C')
  a,b=full.cs
  arr[...,0]=full.x+xyuv[...,0]*a-xyuv[...,1]*b
  arr[...,1]=full.y+xyuv[...,0]*b+xyuv[...,1]*a
  arr[...,2]=(xyuv[...,2]-src.x)*src.den-.5
  arr[...,3]=(xyuv[...,3]-src.y)*src.den-.5
  arr[...,4]=xyuv[...,4]
  assert valid(arr,np.float32,3,5) and np.isfinite(arr).all()
  lib().ink_mesh(*self.native,*src.native,ptr(arr),*arr.shape[:2],u8(alpha))
 def reveal(self,img,field,moment,pose=ID,soft=.85,band=0,density=0,col=0,alpha=1,level=None,invert=False):
  if alpha<=0:return
  assert field.left>=0 and field.top>=0
  if img is not None:
   full=self.output@pose;src=mipmap(img,full,(level or pose.s)*self.k)
   mat=(R*6)(*sampler_to_source(full,src,field.left,field.top).affine())
   srcdata=src.native
  else:
   mat=(R*6)(1,0,0,0,1,0);srcdata=None,0,0
  lib().ink_reveal(*self.native,*srcdata,*field.native,field.left,field.top,mat,moment,soft,band,density,tint(col),u8(alpha),int(invert))
 def trace(self,src,field,moment,soft=.7,window=None,alpha=1):
  if alpha<=0:return
  assert src.shape==self.pix.shape and valid(src) and field.values.shape==src.shape[:2]
  lib().ink_trace(*self.native,ptr(src),ptr(field.values),moment,soft,*(window or (0,0,self.w,self.h)),u8(alpha))
 def resolve(self):return Plate(self.pix,0,0,self.k)
def comp(imgs):
 f=Frame()
 for k,a in imgs:f.draw(k,a)
 return f
def test():
 assert_budget()
 stack=[('sky',ID),('left',ID),('right',Pose(39)),*[(k,RIG) for k in ['base','main','jib','upper','captain','pennant','hull']],*[(k,ID) for k in ['shoal','stem','stern','front']]]
 for k,a in stack:source(k).sample(a.s)
 t=time.perf_counter();u=time.process_time()
 f=comp(stack)
 print('still time',time.perf_counter()-t,time.process_time()-u,'opaque',f.pix[:,:,3].min(),flush=True)
 f.save('stills/kernel.jpg')
if __name__=='__main__':
 if '--compile' in sys.argv:print(compile_kernel())
 if '--test' in sys.argv:test()

