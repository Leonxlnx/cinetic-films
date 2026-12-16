"""Small alternative designs and isolated unscaled motion studies."""
import bench as b
from cut import *
import board
import os,sys,time
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
SERIES={
 'noun':[(1817,('crop','changes')),(1829,('crop','changes')),(1833,('crop','changes')),
         (1838,('text','changes')),(1842,('text','changes')),(1847,('text','reflows')),
         (1851,('text','reflows')),(1858,('text','reflows'))],
 'pressure':[(121,690,441),(389,230,129),(503,283,535),(552,743,398),(851,407,515),
             (1174,897,330),(1281,725,467),(1678,1051,475),(1828,487,505),(2372,1211,460)]}
def paper(width,height,cols,rows,title_pad=25,left=54):
 img=Image.new('RGB',(cols*(width+2)+left,title_pad+rows*(height+2)),(25,27,26))
 pen=ImageDraw.Draw(img)
 font=ImageFont.truetype(str(b.path('assets/inter.ttf')),14)
 def place(img1,row,col,frame,tag):
  x=left+(width+2)*col
  y=title_pad+(height+2)*row
  if col==0:
   pen.text((6,y+5),str(frame),font=font,fill='#eeeeee')
  if row==0:pen.text((x,4),str(tag),font=font,fill='#efefef')
  img.paste(img1,(x,y))
 return img,place
def names():
 modes=('prior','course','parallel','contrary')
 entries=SERIES['noun']
 width,height=390,157
 sheet,paste=paper(width,height,len(modes),len(entries))
 sensor=Sensor(560,(0,0,width,height))
 for j,mode in enumerate(modes):
  exchange.MODE=mode
  for i,(frame,words)in enumerate(entries):
   tile=sensor.rgb(frame,style='sharp')
   paste(tile,i,j,frame,mode)
  b.budget()
 sheet.save(b.path('proof/recompose.jpg'),quality=96,subsampling=0)
 exchange.MODE='course'
def shutters():
 modes=('sharp','film','wide')
 spots=SERIES['pressure']
 width,height=405,169
 sheet,paste=paper(width,height,len(modes),len(spots))
 readings=[]
 for i,(frame,x,y) in enumerate(spots):
  s=Sensor(1920,(x,y,width,height))
  tic=time.perf_counter()
  for j,mode in enumerate(modes):
   out=s.rgb(frame,style=mode)
   paste(out,i,j,frame,mode)
   if not s.base[...,3].min()==255:raise RuntimeError(('Clear failed',frame))
  dt=time.perf_counter()-tic
  readings.append(dict(frame=frame,location=[x,y],samples=s.num,time=round(dt,4)))
  print(frame,'samples',s.num,round(dt,4),flush=True)
  b.budget()
 sheet.save(b.path('proof/shutter.png'))
 b.write('tests/shutter.json',readings)
def copy():
 board.contact('coda','judgment',[1299,1308,1316,1320,1390,2113,2118,2125,2218,2236,2247,2254],448,3)
 board.contact('coda','lasting',[2501,2522,2533,2542,2551,2559,2565,2583,2592],464,3)
def focus():
 # Four carefully chosen aperture crossings and the changing answer.
 from pressflow import plate as pressplate
 import pressflow
 spots=[(389,188,183),(391,184,147),(392,187,115),(393,187,103),
        (1834,573,104),(1838,601,154),(1842,782,161),(1848,855,184),
        (2124,842,252),(2126,825,205),(2370,1154,415),(2372,1211,460)]
 width=432;height=211
 img,place=paper(width,height,3,4)
 for n,(f,x,y)in enumerate(spots):
  camera=Sensor(1920,(x,y,width,height))
  tile=camera.rgb(f)
  place(tile,n//3,n%3,f,'Actual size')
  if n%3:
   pen=ImageDraw.Draw(img)
   x=54+(n%3)*(width+2)+5;y=25+(n//3)*(height+2)+5
   pen.rectangle((x,y,x+42,y+20),fill='#151714')
   pen.text((x+3,y+1),str(f),fill='#efefef',font=ImageFont.truetype(str(b.path('assets/inter.ttf')),14))
  b.budget()
 img.save(b.path('proof/crossings.jpg'),quality=96,subsampling=0)
 board.contact('cut','page-pair',[108,349,1127,1473,1893,1970,2196,2450],476,2)
 board.contact('cut','changes',[1825,1831,1835,1839,1844,1849,1852,1860,1911],448,3)
 board.contact('cut','affirm',[1987,1998,2008,2118,2124,2134],451,3)
 pressflow.ENABLED=True
def geometry():
 # Inspect the relative ink spacing numerically. A ghost with effectively
 # zero alpha has no effect on a reading interval.
 from itertools import combinations as pairs
 spacing=[];over=[]
 for t in np.arange(1732.,1968.,.25):
  g=list(edits.words(t))
  zone=edits.silhouette(t)
  for n,a in enumerate(g):
   if a.light<.24:continue
   x0,y0,x1,y1=a.bounds
   if x0>=1920 or y0>=1080 or x1<0 or y1<0:continue
   if x0<20:over.append((round(float(t),2),'left',a.word.text,round(x0,2)))
   space=zone.limit(y0,y1)-x1
   if space<9:over.append((round(float(t),2),'bank',a.word.text,round(space,2)))
   for p in g[n+1:]:
    if p.light<.24:continue
    u0,v0,u1,v1=p.bounds
    dx=max(u0-x1,x0-u1);dy=max(v0-y1,y0-v1)
    q=max(dx,dy)
    spacing.append((q,float(t),a.word.text,p.word.text))
    if q<1:over.append((round(float(t),2),'word',a.word.text,p.word.text,round(q,2)))
 # Head measure, inside the moving bank. Ignore part of a word already cut
 # away vertically by the common printing course.
 for t in np.arange(1819.,1863.,.25):
  k=edits.silhouette(t)
  x,y,z=edits.crop_origin(t)
  lines=exchange.line(t,exchange.MODE)
  _,base,_,_=exchange.footing(t)
  for i,a in enumerate(lines):
   u,v,r,d=a.bounds
   if v>base+44 or d<base-123:continue
   high=max(base-124,v)
   low=min(base+45,d)
   margin=k.limit(y+z*(high-CY),y+z*(low-CY))-(x+z*(r-CX))
   if margin<12:over.append((float(t),'title bank',a.w.text,margin))
   for w in lines[i+1:]:
    us,vs,rs,ds=w.bounds
    if vs>base+44 or ds<base-123:continue
    dx=max(us-r,u-rs)
    dy=max(vs-d,v-ds)
    if max(dx,dy)<10:over.append((float(t),'title',a.w.text,w.w.text,max(dx,dy)))
 info=dict(minimum=list(min(spacing)),risks=over)
 b.write('tests/bounds.json',info)
 print('Bounds',info['minimum'],'warnings',len(over),over[:4],flush=True)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 tasks=sys.argv[1:] or ['names','geometry','shutters','copy']
 for task in tasks:
  if task=='mix':
   import mastering
   mastering.build()
  elif task=='geometry':geometry()
  elif task=='names':names()
  elif task=='shutters':shutters()
  elif task=='copy':copy()
  elif task=='focus':focus()
  elif task=='optics':
   import optics
   optics.each()
   optics.trace()
  else:raise ValueError(task)
