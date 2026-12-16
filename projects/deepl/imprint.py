"""A matched pair of shallow letterpress impressions on the dark blue stock.

The face, shallow shadow, bevel incidence and reflected grazing edge are
derived from the same shaped curves. No bitmap type or lighting overlays.
"""
from paper import *
import cv2 as cv
cv.setNumThreads(1)

def bgr(color):
 return np.array([color&255,(color>>8)&255,(color>>16)&255],np.float32)
def offset(M,dx,dy):
 # All source masks have more empty space than the maximum offset.
 return np.roll(M,(round(dy),round(dx)),axis=(0,1))
def soft(M,r):
 return cv.GaussianBlur(M,(0,0),max(.11,r),borderType=cv.BORDER_CONSTANT)
def rgba(rgb,a):
 return np.concatenate([rgb*a[:,:,None],255*a[:,:,None]],axis=-1).clip(0,255).astype(np.uint8)
def img(frame):
 return sk.Image.fromarray(np.ascontiguousarray(frame),colorType=sk.ColorType.kBGRA_8888_ColorType,
                              alphaType=sk.AlphaType.kPremul_AlphaType,copy=True)

class Impression:
 def __init__(self,m,color,ratio=1.):
  self.m=m
  self.k=ratio
  self.x=math.floor(m.box[0]-49)
  self.y=math.floor(m.box[1]-48)
  w=int((math.ceil(m.box[2])+58-self.x)*ratio)
  h=int((math.ceil(m.box[3])+58-self.y)*ratio)
  a=sk.Surface(w,h)
  c=a.getCanvas()
  c.clear(0);c.scale(ratio,ratio);c.translate(-self.x,-self.y)
  m.draw(c,WHITE)
  face=pixels(a)[:,:,3].astype(np.float32)/255
  # The observed signed distance is used only for relief. The true antialias
  # mask controls the ink, so the shape at rest stays the original glyph.
  binary=(face>.5).astype('uint8')
  d0=cv.distanceTransform(binary,cv.DIST_L2,5)
  d1=cv.distanceTransform(1-binary,cv.DIST_L2,5)
  dist=((d0-d1)-.5*np.sign(d0-d1)+face-binary)/ratio
  u=np.clip((dist+1.6)/9.6,0,1)
  surface=soft(u*u*(3-2*u),.85*ratio)
  gx=-cv.Sobel(surface,cv.CV_32F,1,0,ksize=3)*(1.43/ratio)
  gy=-cv.Sobel(surface,cv.CV_32F,0,1,ksize=3)*(1.43/ratio)
  z=(gx*gx+gy*gy+1)**-.5;gx*=z;gy*=z
  # Slightly cool key left of the top of frame, dim warm return from below.
  light=np.clip(-gx*.40-gy*.75+z*.52,-1,1)
  edge=(1-z)**.82
  spec=np.clip(-gx*.296-gy*.58+z*.760,0,1)**17
  spec2=np.clip(gx*.62+gy*.65+z*.44,0,1)**21
  rgb=bgr(color)
  self.flat=rgba(np.broadcast_to(rgb,(h,w,3)),face)
  # A paper-thin dimensional sidewall, cast in six substeps under the face.
  wall=face.copy()
  for depth in (1,2.4,4,5.6,7.3,9.3):
   wall=np.maximum(wall,offset(face,depth*.34*ratio,depth*ratio))
  shadow=np.minimum(1,.52*offset(soft(face,3*ratio),4*ratio,11*ratio)
                  +.49*offset(soft(face,7.8*ratio),4*ratio,15*ratio))
  mask=np.maximum(wall,shadow)
  base=(rgb[None,None,:]*(.76+.41*light[:,:,None])
       +edge[:,:,None]*bgr(0xff315678)*.42
       +bgr(WHITE)*(spec[:,:,None]*.44+spec2[:,:,None]*.27))
  sides=(.29+.28*light[:,:,None])*bgr(0xff51a7e4)
  clear=face[:,:,None]*base+(wall-face)[:,:,None]*sides
  clear+=(mask-wall)[:,:,None]*bgr(0xff03182c)
  self.lit=np.concatenate([clear,mask[:,:,None]*255],axis=2).clip(0,255).astype(np.uint8)
  # Dry impression. Deep lower shadow, visible reflected edge even on a phone.
  drycolor=(bgr(0xff194368)*(.49+.86*light[:,:,None])
           +edge[:,:,None]*bgr(0xff4088b7)*.69
           +spec[:,:,None]*bgr(0xff91dcff)*.78
           +spec2[:,:,None]*bgr(0xff6abbec)*.81)
  de=face[:,:,None]*drycolor+(wall-face)[:,:,None]*sides*.6
  de+=(mask-wall)[:,:,None]*bgr(0xff041527)
  self.dry=np.concatenate([de,mask[:,:,None]*255],axis=2).clip(0,255).astype(np.uint8)
  self.ridge=((spec+spec2)*.82*face*255).clip(0,255).astype(np.uint8)
  self.w,self.h=w,h
 def reveal(self,c,dx=0,dy=0,raise_=1,wet=1,opacity=1,lightx=None,scale=1):
  if opacity<=.000001:return
  if raise_<=.001:
   z=self.flat
  else:
   if wet>.998:z=self.lit
   elif wet<.002:z=self.dry
   else:z=cv.addWeighted(self.lit,wet,self.dry,1-wet,0)
   if raise_<.999:z=cv.addWeighted(z,raise_,self.flat,1-raise_,0)
   if lightx is not None and self.x+dx-193<lightx<self.x+dx+self.w/self.k+193:
    spread=(np.arange(self.w,dtype=np.float32)/self.k+self.x+dx-lightx)/156
    glow=np.exp(-spread**2*1.95)[None,:]
    add=(self.ridge*glow*(.60*raise_)).astype('uint8')
    z=z.copy()
    for ch in range(3):z[:,:,ch]=np.minimum(cv.add(z[:,:,ch],add),z[:,:,3])
  c.save()
  c.translate(dx,dy)
  if scale!=1:scale_at(c,self.m.x,self.m.y,scale)
  p=sk.Paint(AntiAlias=True);p.setAlphaf(opacity)
  c.translate(self.x,self.y);c.scale(1/self.k,1/self.k)
  c.drawImage(img(z),0.,0.,sk.SamplingOptions(sk.FilterMode.kLinear),p)
  c.restore()

_cache={}
def piece(m,col):
 k=(m.path.getGenerationID(),col)
 if k not in _cache:
  if len(_cache)>28:_cache.clear()
  _cache[k]=Impression(m,col)
 return _cache[k]
def physical(c,m,col,dx,dy,relief,wet,amount,lightx=None,scale=1):
 if amount<=.00001:return
 if relief<=.006:m.draw(c,col,dx=dx,dy=dy,opacity=amount,sx=scale);return
 piece(m,col).reveal(c,dx,dy,relief,wet,amount,lightx,scale)

