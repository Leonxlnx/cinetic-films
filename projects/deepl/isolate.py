"""Inspect real encoded picture detail and the held Deep Blue signature.

Call while the strict verification reader already has the selected BGR
pictures. Read at one decoded pixel per proof pixel, never resize the ink.
"""
from paper import *
import decision
import cv2 as cv
cv.setNumThreads(1)

SUBJECTS={
 24:'Ink entering the verb',
 148:'A capital fork',
 225:'The word turns over',
 416:'The opening in the o',
 713:'Selection',
 880:'Sie becomes your',
 972:'The borrowed F',
 1293:'Verb and pronoun',
 1680:'Chosen alternative',
 1693:'Changing typeface',
 1750:'Clear of the dot',
 1768:'Highlight on the n',
 1792:'First impression',
 2111:'Turning the client',
 2249:'Both voices',
 2486:'The seam',
}

class Tiles:
 def __init__(self,p,details):
  self.p=p
  self.points={f:(x,y) for f,x,y in details if p.start<=f<p.stop}
  self.W=300;self.H=210
  self.N=min(5,len(self.points));self.gap=7;self.text=31
  if not self.points:return
  self.rows=math.ceil(len(self.points)/self.N)
  width=self.N*(self.W+self.gap)+self.gap
  height=self.rows*(self.H+self.gap+self.text)+self.gap
  self.sheet=np.empty((height,width,4),np.uint8)
  info=sk.ImageInfo.Make(width,height,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
  self.surface=sk.Surface.MakeRasterDirect(info,self.sheet)
  self.c=self.surface.getCanvas()
  self.c.clear(0xffe6edf2)
  self.count=0
 def observe(self,f,image):
  if f not in self.points:return
  fx,fy=self.points[f]
  h,w=image.shape[:2]
  j=self.count;self.count+=1
  left=min(w-self.W,max(0,round(fx*w/W)-self.W//2))
  top=min(h-self.H,max(0,round(fy*h/H)-self.H//2))
  l=self.gap+(j%self.N)*(self.W+self.gap)
  t=self.gap+(j//self.N)*(self.H+self.gap+self.text)
  dst=self.sheet[t:t+self.H,l:l+self.W]
  dst[:,:,:3]=image[top:top+self.H,left:left+self.W]
  dst[:,:,3]=255
  tv=t+self.H+self.text/2
  U('f'+str(f),16,l+3,tv,520,align=0).draw(self.c,BLUE)
  U(SUBJECTS[f],15,l+64,tv,450,align=0).draw(self.c,NAVY)
 def proof(self,folder):
  if not self.points:return
  assert self.count==len(self.points)
  assert cv.imwrite(str(folder/'detail-proof.png'),self.sheet)

def luma(x):
 return cv.transform(x,np.array([[.0722,.7152,.2126]],np.float32))
def mark_check(image,earlier):
 # Compare all the logo and a 15 native-pixel margin to a freshly printed
 # version. Report displacements separately from inevitable 4:2:0 changes.
 height,width=image.shape[:2]
 dx=round((decision.WIDTH*.5+15.)*width/W)
 dy=round(131*height/H)
 xi=width//2-dx; yi=height//2-dy
 s=sk.Surface(2*dx,2*dy)
 c=s.getCanvas();c.clear(WHITE);c.translate(-xi,-yi);c.scale(width/W,height/H)
 logo(c,width=decision.WIDTH)
 region=image[yi:yi+2*dy,xi:xi+2*dx]
 head=earlier[yi:yi+2*dy,xi:xi+2*dx]
 real=pixels(s)[:,:,:3].copy()
 navy=np.array([(NAVY>>shift)&255 for shift in (0,8,16)],np.uint8)
 core_idx=np.all(real==navy,axis=2).astype(np.uint8)
 core=cv.erode(core_idx,np.ones((5,5),np.uint8))
 src=luma(real)
 dec=luma(region)
 delta=cv.absdiff(src,dec)
 first=cv.absdiff(luma(head),dec)
 mask=src<148
 intersection=int(np.logical_and(dec<148,mask).sum())
 union=int(np.logical_or(dec<148,mask).sum())
 inside=region[core>0]
 flat=np.median(inside,axis=0).astype(int)
 distance=int(np.max(np.abs(flat-navy)))
 result=dict(printed_RGB=list(map(int,navy[::-1])),median_core_RGB=flat[::-1].tolist(),
  flat_ink_error=distance,flat_pixels=len(inside),
  shape_iou=round(intersection/union,6),width=dx*2,height=dy*2,
  luma_mean_abs=round(float(delta.mean()),5),luma_peak=int(delta.max()),
  hold_luma_delta=round(float(first.mean()),5),hold_luma_peak=int(first.max()))
 assert distance<=8 and result['shape_iou']>.98 and result['luma_mean_abs']<3.,result
 return result

