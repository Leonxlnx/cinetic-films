"""Tangent light along a sheet of folded type. The field only changes along
the normal of the fold. Sample the optical response once along that line.
"""
from paper import *
import cv2 as cv
cv.setNumThreads(1)
N=4096
PRE=sk.AlphaType.kPremul_AlphaType
BGRA=sk.ColorType.kBGRA_8888_ColorType
LINEAR=sk.SamplingOptions(sk.FilterMode.kLinear)
CLAMP=sk.TileMode.kClamp
@lru_cache(maxsize=40)
def ramp(colors,pos):
 s=sk.Surface(N,1)
 c=s.getCanvas();c.clear(0)
 c.drawPaint(grad((0,0),(N,0),colors,pos))
 image=s.makeImageSnapshot()
 a=image.toarray(colorType=BGRA,alphaType=PRE)
 return image,a
def restricted(x,y,k,start,end):
 a=min(start,end)-.8;b=max(start,end)+.8
 return [(x+v+k*(y-h),h) for v,h in ((a,-2),(b,-2),(b,H+2),(a,H+2))]
def affine(c,x,y,k,start,end,a):
 # Inverse image of the strip. Use the actual canvas scale and position.
 # This optimisation applies to the flat paper. Non-affine transforms
 # continue to use a Skia shader in their local coordinates.
 sx,uv,tx,vv,sy,ty,u0,v0,_=c.getTotalMatrix().get9()
 if uv!=0 or vv!=0 or u0!=0 or v0!=0 or sx<=0 or sy<=0:return False
 r=(end-start)/N
 points=restricted(x,y,k,start,end)
 clipbox=c.getDeviceClipBounds()
 l=max(clipbox.left(),math.floor(min(p[0] for p in points)*sx+tx))
 u=min(clipbox.right(),math.ceil(max(p[0] for p in points)*sx+tx))
 t=max(clipbox.top(),math.floor(ty));b=min(clipbox.bottom(),math.ceil(ty+H*sy))
 if u<=l or b<=t:return True
 h=((l+.5-tx)/sx-x)+k*((t+.5-ty)/sy-y)-start
 m=np.asarray([[1/(r*sx),k/(r*sy),h/r-.5],[0.,0.,0.]],np.float64)
 tile=cv.warpAffine(a,m,(u-l,b-t),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP,
                     borderMode=cv.BORDER_REPLICATE)
 img=sk.Image.fromarray(tile,colorType=BGRA,alphaType=PRE,copy=False)
 c.save();c.resetMatrix()
 c.drawImage(img,l,t)
 c.restore()
 return True
def light(c,x,y,k,start,end,colors,pos,mode=1):
 if not hasattr(c,'getTotalMatrix'):return
 if start==end or not any(c>>24 for c in colors):return
 # The stop table must be transparent outside its endpoints.
 assert colors[0]>>24==0 and colors[-1]>>24==0
 if mode>=2:
  im,a=ramp(tuple(colors),tuple(pos))
  if mode==3 and affine(c,x,y,k,start,end,a):return
  p=sk.Paint()
  matrix=sk.Matrix.MakeAll((end-start)/N,-k,x+start,0,1,y,0,0,1)
  p.setShader(im.makeShader(CLAMP,CLAMP,LINEAR,matrix))
 else:
  z=1/(1+k*k)
  p=grad((x+start*z,y+k*start*z),(x+end*z,y+k*end*z),colors,pos)
 if mode==0:rect(c,-2,-2,W+2,H+2,p)
 else:poly(c,restricted(x,y,k,start,end),p)
def standard(c,x,y,k,d,colors,pos):
 light(c,x,y,k,-d,d,colors,pos)
def smoke():
 from expose import Exposure
 from time import perf_counter
 v=Exposure(table={});z=v.c
 for start,end in ((-184,184),(-130,130),(0,438),(0,-89)):
  reference=None
  for m in (0,1,2,3):
   elapsed=[]
   for _ in range(2):
    z.clear(WHITE);rect(z,-50,-50,X+50,1140,NAVY)
    t=perf_counter()
    light(z,X,Y,.231,start,end,
      [alpha(NAVY,0),alpha(NAVY,.128),alpha(BLUE,0),alpha(BLUE,.43),alpha(NAVY,0)],
      [0,.475,.495,.503,1],m)
    elapsed.append(perf_counter()-t)
   if reference is None:reference=v.pixels.copy()
   err=cv.absdiff(v.pixels,reference)
   print((start,end),m,round(1000*min(elapsed),2),int(err.max()),round(float(err.mean()),4),int(np.sum(err>2)),flush=True)
if __name__=='__main__':smoke()

