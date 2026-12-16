"""Material study for Repeat. Generate the yarn buffers in the shared queue.

The tube spine is a parametric plain-knit model. See Keenan Crane,
'A Simple Parametric Model of Plain-Knit Yarns', equation 1.
https://www.cs.cmu.edu/~kmcrane/Projects/Other/YarnCurve.pdf
This renderer, geometry sampling, fibre projections, dye and lighting are
written for this production. No example assets or source code imported.
"""
from project import *
from dataclasses import dataclass
import time,functools
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
from math import floor,ceil,pi,tau,sin,cos,sqrt

@dataclass(frozen=True)
class Wool:
 stretch:float=1.35
 head:float=3.98
 depth:float=1.39
 pitch:float=4.1
 radius:float=1.4
 lean:float=.02
 width:float=36.
 dye:float=1.
 twist:float=.875

def smooth(a,sig):
 return cv.GaussianBlur(a,(0,0),sig)
def lerp(a,b,f):
 return a+(b-a)*f
def kind(x):
 return np.asarray(x,dtype='float32')

def spine(t,cfg):
 q=tau*t
 return cfg.head*np.cos(q),q+cfg.stretch*np.sin(2*q),-cfg.depth*np.cos(2*q)

@functools.lru_cache(maxsize=3)
def build_sample(cfg):
 # One period at high precision in material coordinates. An analytic
 # swept ball defines each cross section. Keep the highest intersection
 # along the orthographic ray for every point in the lookup table.
 n=1152
 sy=288
 px=sy/tau
 sx=2*ceil(px*(cfg.head+cfg.radius+.5))
 yr,xr=np.mgrid[:sy,:sx].astype('float32')
 depth=np.full((sy,sx),-9.,dtype='float32')
 offsets=np.zeros((sy,sx),dtype='int32')
 X,Y,Z=spine(np.arange(n+1)/n,cfg)
 radius=px*cfg.radius
 for i in range(n):
  y=px*Y[i]
  cx=px*X[i]+.5*sx
  for cy in [y-sy,y,y+sy]:
   if cy < -radius or cy > sy+radius:continue
   crop=(slice(max(0,floor(cy-radius)),min(sy,ceil(cy+radius+1))),
         slice(max(0,floor(cx-radius)),min(sx,ceil(cx+radius+1))))
   xx=(xr[crop]-cx)/px
   yy=(yr[crop]-cy)/px
   dd=cfg.radius**2-xx*xx-yy*yy
   pos=np.sqrt(np.maximum(0,dd))+Z[i]
   wins=(dd>=0)&(pos>depth[crop])
   depth[crop][wins]=pos[wins]
   offsets[crop][wins]=i
 q=offsets*(tau/n)
 xx=(xr-sx/2)/px-X[offsets]
 yy=yr/px-Y[offsets]
 yy-=np.round(yy/tau)*tau
 zz=depth-Z[offsets]
 # Normal at the point, and tangent of the underlying strand.
 nx,ny,nz=xx/cfg.radius,yy/cfg.radius,zz/cfg.radius
 nz[depth< -7]=0
 dx=-cfg.head*np.sin(q)
 dy=1+2*cfg.stretch*np.cos(2*q)
 dz=2*cfg.depth*np.sin(2*q)
 length=np.sqrt(dx*dx+dy*dy+dz*dz)
 tx,ty,tz=dx/length,dy/length,dz/length
 rt=np.sqrt(tx**2+ty**2)
 bx,by=ty/rt,-tx/rt
 # Angle of the surface hit in an orthogonal local frame.
 theta=np.arctan2(bx*nx+by*ny,by*tz*nx-bx*tz*ny+rt*nz)
 ds=np.sqrt(np.diff(X)**2+np.diff(Y)**2+np.diff(Z)**2)
 phase=tau*np.r_[0,np.cumsum(ds)][offsets]/np.sum(ds)
 # Plies and individual fibres are wound at varied frequencies around
 # actual arc length. Their small-scale occlusion is resolved in the bake.
 bundle=5*theta+round(8*cfg.twist)*phase
 thread=19*theta+round(32*cfg.twist)*phase+.37*np.sin(bundle)
 fine=41*theta+round(73*cfg.twist)*phase+.8*np.sin(2*phase)
 bristle=1+.043*np.cos(bundle)-.055*(.5+.5*np.cos(bundle))**8+ .042*np.sin(thread)+.028*np.cos(fine)
 N=np.stack((nx,ny,nz),axis=2)
 N[depth< -7]=np.array([0,0,1.])
 # Direct key light and a large warm return. Ambient occlusion is added
 # after assembling the adjacent rows and actual intersections.
 key=np.clip(-.49*nx-.43*ny+.759*nz,0,1)
 scatter=.5+.38*key+.18*(.5+.5*nz)
 sheen=.33*(.5+.5*np.sin(thread+1.6))*(key**4)
 color=((scatter+.32*sheen)*bristle)
 color[depth<-7]=.6
 valid=(depth>-7).astype('float32')
 tbl=kind(np.stack((depth,color,valid),axis=-1))
 return tbl,px

def patch(X,Y,cfg,detail,shape_offset):
 # Warp in *material* space. Uneven woven tension and the cylindrical
 # contour of the garment affect both the yarn path and the depth test.
 base,pixels=build_sample(cfg)
 amount=pixels*cfg.pitch/cfg.width
 epoch=shape_offset
 v=(X-960)-.000175*(Y-545)**2+.048*(Y-545)+4.8*np.sin((Y+X*.42+epoch)/186)+2.7*np.sin((Y-X*.16)/85)
 v+=.75*np.sin(Y*.018+X*.037)+.56*np.cos(Y*.041-X*.014)
 u=Y+cfg.lean*X+6.6*np.cos((X+epoch*.64)*.009)+1.55*np.sin(.018*X+.078*Y)
 # Material shear stays in 3D before visibility. A small row-to-row seed
 # gives neighbouring stitches slightly different properties.
 zbuf=np.full(X.shape,-10,dtype='float32')
 light=np.empty(X.shape,dtype='float32')
 jref=np.rint(v/cfg.width)
 rows=jref.astype('int16')
 light.fill(.49)
 for k in (-1,0,1):
  j=jref+k
  raw=v-j*cfg.width
  noise=2.3*np.sin(.031*Y+j*5.11)+1.46*np.cos(j*2.7+.047*Y)
  amt=amount*(1+.029*np.sin(.055*Y+j*3.1))
  us=u+noise+.71*np.sin(j*.72)
  vs=raw+.69*np.cos(j*2.73+Y*.018)+.23*np.sin(Y*.063+j)
  out=cv.remap(base,vs*amt+base.shape[1]/2,us*amount,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
  z,illum,hit=cv.split(out)
  z+=.06*noise+.019*np.cos(j*.32)
  cand=(hit>=.54)&(z>zbuf)&(abs(vs)<=(cfg.head+cfg.radius+.08)*cfg.width/cfg.pitch)
  zbuf[cand]=z[cand]
  light[cand]=illum[cand]
  rows[cand]=j[cand]
 dark=zbuf<-7
 zbuf[dark]=-2.48
 light[dark]=.24
 # Intersection darkening in the creases and projected key occlusion.
 unit=cfg.width*detail/cfg.pitch
 ambient=0
 for a,b,w in [(0.8,1,.08),(2.3,1,.16),(3.1,1,.15)]:
  # Low-frequency occlusion needs only one quarter resolution. Bound
  # the footprint under the queue ceiling without touching strand detail.
  d=cv.resize(zbuf,None,fx=.25,fy=.25,interpolation=cv.INTER_AREA)
  depth=cv.resize(cv.GaussianBlur(d,(0,0),max(.4,unit*a*.25)),(zbuf.shape[1],zbuf.shape[0]),interpolation=cv.INTER_LINEAR)
  ambient+=w*np.maximum(0,depth-zbuf)
 shadow=np.zeros_like(zbuf)
 for d in (.5,.85,1.27,1.84,2.4):
  shift=np.roll(zbuf,(round(unit*d*.54),round(unit*d*.79)),axis=(0,1))
  np.maximum(shadow,np.clip(shift-zbuf-.7*d,0,2.2)/(d+.7),out=shadow)
 shadow=smooth(shadow,max(1.1,unit*.2))
 light*=np.clip(1.-.39*ambient-.235*shadow,.39,1)
 light*=.923+.11*np.clip(zbuf*.48,-1.,1.)
 # Soft cloth shading determined by the broad light on the cylindrical bed.
 light*=1+.044*np.cos((X+362)/240)+.047*np.cos((Y-307)/290)+.012*np.cos(X*.029+Y*.007)
 # Salt the ply. Keep grain locked to the actual cloth image.
 noise=np.sin((Y*.7+X*3)+5.5*np.sin(Y*4.33-X*.028)+14*np.cos(X*2.6+Y*.78))
 light+=noise*.036
 light*=1+.027*np.sin(Y*.135+X*.012+jref*3)+.032*np.cos(Y*.077-X*.091+.87*np.sin(X))
 return np.clip(light,.16,1.36),rows

def dye(lit,yarn):
 if yarn=='coral':
  cols=[np.interp(lit,[.16,.52,.86,1.0,1.25,1.36],v)for v in (
   [64,148,222,239,254,255],[10,30,55,77,124,151],[20,33,48,62,105,126])]
 else:
  cols=[np.interp(lit,[.16,.52,.86,1,1.25,1.36],v)for v in (
   [69,169,240,251,255,255],[29,120,213,233,251,255],[31,93,191,211,239,250])]
 return np.stack(cols[::-1],axis=2).astype('uint8')
def fixed(weight,rows,cfg,step=16,band=3):
 sel=np.mod(rows+(band-1)//2,step)<band
 red=dye(weight,'coral')
 cream=dye(weight,'cream')
 return np.where(sel[:,:,None],cream,red)
def test():
 st=time.perf_counter()
 early=[]
 for i,cfg in enumerate((Wool(),Wool(radius=1.48,pitch=4.02,stretch=1.37),Wool(radius=1.5,depth=1.56,head=4.10,pitch=4.2))):
  x=np.arange(660,1280,.5,dtype='float32')
  y=np.arange(312,762,.5,dtype='float32')
  xx,yy=np.meshgrid(x,y)
  w,j=patch(xx,yy,cfg,2.,0)
  col=fixed(w,j,cfg,8,2)
  early.append(cv.resize(col,(620,450),interpolation=cv.INTER_AREA))
  check()
  print(i,float(w.mean()),float(w.std()),float((w<.37).mean()),flush=True)
 cv.imwrite(str(D/'proof/knit-study.png'),np.hstack(early),[cv.IMWRITE_PNG_COMPRESSION,1])
 print('seconds',time.perf_counter()-st,flush=True)
def generate(cfg=Wool()):
 st=time.perf_counter()
 k=2
 h=H*k;w=W*k
 light=np.empty((h,w),dtype='float32')
 ids=np.empty((h,w),dtype='int16')
 x=(np.arange(w,dtype='float32')+.5)/k
 for a in range(0,h,360):
  j0=max(a-120,0)
  b=min(a+360,h)
  j1=min(b+120,h)
  y=(np.arange(j0,j1,dtype='float32')+.5)/k
  val,rows=patch(*np.meshgrid(x,y),cfg,k,0)
  light[a:b]=val[a-j0:b-j0]
  ids[a:b]=rows[a-j0:b-j0]
  print(f'cloth {a//k}–{b//k}  {time.perf_counter()-st:.1f}s',flush=True)
  check()
 def half(img):
  return cv.resize(img,(W,H),interpolation=cv.INTER_AREA)
 def save(p,img):
  assert cv.imwrite(str(D/p),img,[cv.IMWRITE_PNG_COMPRESSION,2])
 red=dye(light,'coral')
 save('cache/knit-cor.png',half(red))
 white=dye(light,'cream')
 save('cache/knit-ivory.png',half(white))
 save('cache/knit-rows.png',(ids+127).astype('uint8'))
 save('proof/knit-material.png',half(np.where((np.mod(ids+1,16)<3)[:,:,None],white,red)))
 print('baked',time.perf_counter()-st,flush=True)
if __name__=='__main__':
 if 'build' in sys.argv:generate()
 else:test()
