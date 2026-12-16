"""Spacing as a physical design operation.

The base and alternate weave are shaded once. A timing map visits individual
courses from the center seam out. This is a material change across the 3D knit
surface, with a stationary view and illumination.
"""
from clockwork import *
from controls import *
from pinning import spacing
from wool_atlas import Wool

def bgr(a):
 return sk.Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2BGRA),
  colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kOpaque_AlphaType)
def plate(filename):
 p=D/'cache'/filename
 image=cv2.imread(str(p),cv2.IMREAD_UNCHANGED)
 if image is None:raise FileNotFoundError(f'Generate the wool buffers first. Missing {p.name}.')
 return image

class Courses:
 def __init__(self):
  check()
  red=plate('knit-cor.png')
  cream=plate('knit-ivory.png')
  index=plate('knit-rows.png')
  # Dye the exact visible yarn at high resolution, then resolve 4 samples.
  def mix(offset,distance):
   fn=np.where(np.mod(np.arange(256)-127-offset+1,distance)<3,255,0).astype('uint8')
   a=cv2.resize(cv2.LUT(index,fn),(W,H),interpolation=cv2.INTER_AREA).astype('float32')*(1/255)
   return cv2.blendLinear(red,cream,1-a,a)
  self.a=mix(8,16)
  self.b=mix(6,12)
  self.pre,self.post=bgr(self.a),bgr(self.b)
  # This control map has a quarter-frame interval. No time-based image
  # sequence is stored on disk. A small delay separates adjacent courses.
  yy=np.arange(H,dtype='float32')[:,None]+.5-H/2
  xx=np.arange(W,dtype='float32')[None,:]+.5-W/2
  row=(index[1::2,1::2].astype('float32')-127)
  r=np.abs(row)
  n=np.floor((r+5.4)/6)
  wave=np.abs(yy+.026*xx+.068*np.abs(xx)+17*np.sin(np.abs(row)*2.12))/540
  needle=n*3.86+22.1*wave+.8*((r+5.1)%6)
  needle+=np.where(row<0,1.26,0)
  needle+=.14*np.sin(yy*.061+row)
  self.times=np.clip(np.rint(4*(needle+2)),0,255).astype('uint8')
  self.samples=np.arange(256,dtype='float32')
  self.arrivals=(float(self.times.min())*.25+427,float(self.times.max())*.25+427)
 def show(self,c,t):
  if t<=self.arrivals[0]-1:img=self.pre
  elif t>=self.arrivals[1]+1:img=self.post
  else:
   v=np.clip(.5+((t-427)*4-self.samples)*.175,0.,1.)
   lut=v*v*(3-2*v)
   f=cv2.LUT(self.times,lut)
   img=bgr(cv2.blendLinear(self.a,self.b,1-f,f))
  c.drawImage(img,0,0,SAMPLE)

@memo(1)
def knit():return Courses()
def inspector(c,t):
 v=spacing(t)
 ap=snapin(t,420,438,.046,.74)
 end=leave(t,482,503)
 dist=.5*v*Wool().width/4
 y=540
 x=960
 n=lerp(144,dist,ap)+(144-dist)*end
 k=CARBON
 for side in (-1,1):
  d=x+n*side
  line(c,x,y,d,y,3.8,k)
  dot(c,d,y,10.8,k)
  dot(c,d,y,6.6,CREAM)
 # A measured interval, registered to the two actual pale courses.
 focus_card(c,1,1,y,v)
def close(c,t):
 knit().show(c,t)
 inspector(c,t)
if __name__=='__main__':
 t=float(sys.argv[1])if len(sys.argv)>1 else 462
 s,c=dest(W,H,CREAM)
 close(c,t)
 print('first and last fibers',knit().arrivals)
 write_snapshot(s,D/f'proof/material-{round(t)}.png')
