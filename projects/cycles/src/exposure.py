"""Short exposure integrated over native temporal poses only where required by motion.
No optical flow, no frame interpolation, no trails. One frame is always centered on its own time.
"""
from ink import *
import reply
import cv2
cv2.setNumThreads(1)
def render_at(f,width=1920,crop=None):
 if crop is None:
  d=Desk(width)
  reply.scene(d,f)
 else:
  l,t,w,h=crop
  d=Desk(w,h,scale=1.)
  with d.pose(-l,-t):reply.scene(d,f)
 return d.image()
def memory(image):
 a=np.asarray(image)
 if not a.flags.c_contiguous or a.dtype!=np.uint8 or a.shape[2]!=4:raise ValueError((a.dtype,a.shape,a.strides))
 if image.colorType()!=sk.ColorType.kBGRA_8888_ColorType:raise ValueError(image.colorType())
 return a
def still(f,width=1920,crop=None,span=.0,n=1):
 base=render_at(float(f),width,crop)
 img=memory(base)
 if n==1 or span<=0:return img
 if n<3 or n%2==0:raise ValueError(n)
 # The centered contribution is largest. The weighted ends protect contrast and share equal duration.
 half=n//2
 step=span/(2*half)
 peak=2. if n<5 else 1.17
 weight=peak
 blend=img
 for j in range(1,half+1):
  a=render_at(f-j*step,width,crop)
  b=render_at(f+j*step,width,crop)
  group=cv2.addWeighted(memory(a),.5,memory(b),.5,0.)
  pair=1. if half==1 else 1.-.49*(j/half)**2
  total=weight+2.*pair
  blend=cv2.addWeighted(blend,weight/total,group,(2.*pair)/total,0.)
  weight=total
 return blend
# A short, tapered shutter is reserved for high-velocity portions of a gesture. A 3-point sample
# across ~2.2 native pixels won against the instant cut and a 7-point, 8 px study. Simple holds and
# fixed UI lettering stay sharp. No exposure ever straddles the two designed hard cuts.
WINDOWS=[
 (13,28,47.),(29,38,22.),(83,91,22.),(178,184,106.),(185,201,46.),(202,207,80.),
 (276,290,34.),(314,332,30.),(450,466,28.),(505,519,56.),(590,604,34.),
 (660,668,101.),(693,704,139.),(748,764,36.),(864,890,41.),(954,968,43.),
 (1070,1098,33.),(1204,1218,48.),(1219,1232,140.),(1251,1268,37.),
 (1331,1349,20.),(1406,1418,46.),(1420,1429,46.),(1466,1482,22.),(1614,1627,17.),
 (1651,1683,34.),(1726,1746,21.),(1810,1836,35.),(1873,1896,60.),(1956,1979,74.),
 (2096,2119,36.),(2122,2147,28.),(2211,2238,41.),(2262,2284,47.),(2362,2382,162.),
 (2522,2546,63.)]
def shutter(f):
 for start,end,rate in WINDOWS:
  if f<start:return 0.
  if f<=end:
   return min(.128,2.25/rate)*between(f,start-.7,start+2.7,end-2.7,end+.7)
 return 0.
def frame(f,width=1920,quality='master'):
 span=shutter(f) if quality!='instant' else 0.
 if quality=='draft' and width<800:span=0.
 return still(f,width,span=span,n=3 if span>.004 else 1)
def preview(name,index=0):
 from PIL import ImageDraw,ImageFont
 groups=[
  [(19,682,557,46.),(189,1133,540,45.),(512,496,157,55.),(665,524,534,99.),
   (688,590,477,114.),(756,1311,558,36.),(1211,1370,642,46.),(1417,800,606,45.)],
  [(1260,731,404,36.),(1662,547,175,34.),(1817,532,479,35.),(1884,1096,737,59.),
   (2108,806,207,36.),(2220,990,788,40.),(2273,906,574,46.),(2375,1536,434,83.)]]
 points=groups[index]
 w=390;h=189
 board=Image.new('RGB',(3*w+16,(h+24)*len(points)+5),(45,47,51))
 draw=ImageDraw.Draw(board)
 font=ImageFont.truetype(str(FONT),13)
 for j,(f,x,y,speed) in enumerate(points):
  guard.budget(proj,10)
  crop=(max(0,min(W-w,x-w//2)),max(0,min(H-h,y-h//2)),w,h)
  for col,(n,travel) in enumerate([(1,0.),(3,2.4),(7,8.2)]):
   u=travel/speed
   pix=still(f,1920,crop,u,n)
   tile=Image.fromarray(cv2.cvtColor(pix,cv2.COLOR_BGRA2RGB))
   ix=4+(w+4)*col;iy=4+(h+24)*j
   board.paste(tile,(ix,iy))
   draw.text((ix+4,iy+h+2),f'{f:04d}   {n} samples   {u*360.:.0f}°   {travel:.1f} nominal px',font=font,fill='#DCE1FF')
  print(f,flush=True)
 board.save(proof/(name+'.png'))
if __name__=='__main__':
 guard.budget(proj,10)
 preview(sys.argv[1],int(sys.argv[2]))
