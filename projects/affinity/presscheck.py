"""Selected source and delivery details through the same clear aperture.

Measure the decoded luma without any resize or interpolation. Use Rec.709
nonlinear components in 0..255 code values for both sides. The colour crops
linearly upsample chroma for viewing only. This is complementary to the
separate test of the chapter hashes, colour tags and flat patches.
"""
import bench as b
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
import math,os
from cut import Sensor

INK='#151e1c'
BONE='#f6f7ed'
DIM='#4a5f58'
PATCHES=('Word splits','Vector handoff','Layer placement','Water sample',
         'Cyan shift','Selected adjustment','Crossing inks','Curved word',
         'Text Wrap','Photo type','Selected node','New measure','Hue turn',
         'Print choice','Layer separation')
# Extra pressure points, outside the director's 15 cutting details.
MORE=((454,406,774,'Moving photo'),(726,584,343,'Moving control'),
      (1267,496,648,'Article type'),(1680,1490,515,'Thin channel'),
      (2592,1196,540,'Closing signature'))
WEIGHTS=np.array([.2126,.7152,.0722],np.float32)

def observations():
 selected=b.read('details.json')
 assert len(selected)==len(PATCHES)
 chosen=[(*point,label)for point,label in zip(selected,PATCHES)]
 return chosen+list(MORE)

def clipped_origin(maximum,center,extent):
 return max(0,min(maximum-extent,int(round((center-.5*extent)*.5))*2))

def box(d,x,y):
 z=d.width/1920
 w=384 if d.width==1920 else 300
 h=178 if d.width==1920 else 152
 return clipped_origin(d.width,x*z,w),clipped_origin(d.height,y*z,h),w,h

def expand(A):return (A.astype(np.float32)-16.)*(255./219.)

def view(cv,plane,x,y,w,h):
 luma,U,V=plane
 y1=expand(luma[y:y+h,x:x+w])
 # Even origin and extent, one chroma sample per 2 x 2 luma sites.
 def reconstruct(A):
  sub=A[y//2:(y+h)//2,x//2:(x+w)//2]
  return cv.resize((sub.astype(np.float32)-128.)*(255./224.),(w,h),interpolation=cv.INTER_LINEAR)
 cb=reconstruct(U)
 cr=reconstruct(V)
 pixels=np.stack((y1+1.5748*cr,y1-.187324*cb-.468124*cr,y1+1.8556*cb),axis=-1)
 return y1,np.uint8(np.clip(pixels+.5,0.,255.))

def visibility(cv,ref,enc):
 # Sensitive to thin lines and to the loss of crisp edges.
 def energy(v):
  x=cv.Sobel(v,cv.CV_32F,1,0,ksize=3,scale=.125)
  y=cv.Sobel(v,cv.CV_32F,0,1,ksize=3,scale=.125)
  return cv.magnitude(x,y)
 g=energy(ref)
 h=energy(enc)
 active=g>14.
 edge_gain=None
 if active.sum()>200:
  edge_gain=round(float(h[active].sum()/max(1.,g[active].sum())),5)
 ad=cv.absdiff(ref,enc)
 rms=math.sqrt(float(np.mean(ad**2)))
 mae=float(np.mean(ad))
 psnr=None if rms<1e-6 else round(20.*math.log10(255./rms),3)
 return ad,dict(mean_abs=round(mae,4),p99=round(float(np.quantile(ad,.99)),3),
                max=round(float(ad.max()),3),psnr=psnr,edge_count=int(active.sum()),edge_gain=edge_gain)

class Contact:
 def __init__(self,d,where):
  self.d=d
  self.where=where
  self.marked={f:(i,x,y,name)for i,(f,x,y,name)in enumerate(observations())}
  assert len(self.marked)==len(observations())
  self.sheets={}
  self.rows={}
  self.cv=b.cv()
  self.w,self.h=box(d,960,540)[-2:]
  self.size=(3*(self.w+4),5*(self.h+28)+36)
  self.face=ImageFont.truetype(str(b.path('assets/inter.ttf')),14)
  self.head=ImageFont.truetype(str(b.path('assets/inter.ttf')),16)
  self.reference=None

 def page(self,number):
  if number not in self.sheets:
   sheet=Image.new('RGB',self.size,BONE)
   g=ImageDraw.Draw(sheet)
   for i,tag in enumerate(('Source','Decoded picture','Luma error × 6')):
    g.text((7+(self.w+4)*i,7),tag,INK,self.head)
   self.sheets[number]=sheet
  return self.sheets[number]

 def accept(self,f,image):
  if f not in self.marked:return
  assert os.getenv('CINETIC_JOB_CAPPED')
  b.budget()
  index,u,v,material=self.marked[f]
  d=self.d
  x,y,w,h=box(d,u,v)
  if self.reference is None:self.reference=Sensor(d.width,style=d.shutter)
  frame=self.reference.still(f,d.variant)
  rgb=self.cv.cvtColor(frame[y:y+h,x:x+w],self.cv.COLOR_BGRA2RGB)
  lum=self.cv.transform(rgb.astype(np.float32),WEIGHTS.reshape(1,3))
  planes=(image[:d.height],*image[d.height:].reshape(2,d.height//2,d.width//2))
  encoded,colour=view(self.cv,planes,x,y,w,h)
  delta,quality=visibility(self.cv,lum,encoded)
  rec=dict(frame=int(f),description=material,x=x,y=y,width=w,height=h,**quality)
  self.rows[index]=rec
  picture=self.page(index//5)
  top=33+(h+28)*(index%5)
  for col,tile in enumerate((rgb,colour,self.cv.convertScaleAbs(delta,alpha=6.))):
   picture.paste(Image.fromarray(tile),(2+col*(w+4),top))
  g=ImageDraw.Draw(picture)
  g.text((7,top+h+4),f'{f}    {material}',INK,self.face)
  n=quality['psnr']
  a=quality['edge_gain']
  text='Exact' if n is None else f'{n:.2f} dB'
  gain='—' if a is None else f'{a*100:.1f}%'
  g.text((w+11,top+h+4),f'Luma PSNR     {text}',DIM,self.face)
  g.text((2*w+15,top+h+4),f'Edge strength     {gain}',DIM,self.face)

 def save(self):
  assert len(self.rows)==len(self.marked)
  rows=[self.rows[i]for i in range(len(self.rows))]
  b.write(self.d.prefix+'-detail.json',dict(units='expanded 8-bit luma',observations=rows))
  for number,sheet in self.sheets.items():
   sheet.save(self.where/f'inspection-{number+1}.png',compress_level=2)
  worst=min((r['psnr']or 100,r['frame'])for r in rows)
  print(self.d.name,'Minimum detail PSNR',worst[0],'dB at',worst[1],flush=True)
  self.reference=None
  self.sheets.clear()
  return dict(apertures=len(rows),lowest_psnr=worst[0],lowest_frame=worst[1])
