"""Director's mobile reading proof.

Build the same composition twice, once with the relevant lettering lifted
out of the plate. The difference is the ink that actually survives the
moving aperture. The measurements are visual diagnostics, not a claim about
a particular display, stream encoder or formal readability compliance.
"""
import bench as b
from cut import Sensor
from contextlib import contextmanager
import coda,wind,last,request,edits,system_frame,selective,inlet,headlines,binding
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import json,os,sys,math

# Each entry changes only the emitter of the ad line under scrutiny.
LIFT={
 'open':[(inlet,'open_type')],
 'first':[(inlet,'typographic_ink')],
 'river':[(inlet,'river_text')],
 'clip':[(system_frame,'headline')],
 'pixel':[(selective,'water_title')],
 'color':[(binding,'color_words')],
 'wrap':[(wind,'typographic_ink'),(wind.Guide,'perform')],
 'bend':[(wind.Guide,'perform')],
 'note':[(request,'append')],
 'request':[(request,'more_ink')],
 'drag':[(edits,'pull_title')],
 'crop':[(edits,'benefit')],
 'reflow':[(edits,'benefit')],
 'blue':[(last,'confirm')],
 'again':[(last,'confirm'),(coda,'more')],
 'print':[(coda,'send_caption')],
 'keep':[(coda,'keep_caption')],
 'title':[(coda,'held')]}

@contextmanager
def removed(name):
 keep=[]
 try:
  for obj,attr in LIFT[name]:
   keep.append((obj,attr,getattr(obj,attr)))
   setattr(obj,attr,lambda *a,**k:None)
  yield
 finally:
  for obj,attr,old in reversed(keep):setattr(obj,attr,old)

def rgb(cv,camera,f):
 return cv.cvtColor(camera.still(f),cv.COLOR_BGRA2RGB)
def luminance(image):
 a=image.astype(np.float32)/255
 a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
 return .2126*a[...,0]+.7152*a[...,1]+.0722*a[...,2]
def ink(cv,full,plate):
 diff=np.max(cv.absdiff(full,plate),axis=2)
 y,x=np.nonzero(diff>36)
 if not len(x):return None
 l,t=max(0,x.min()-2),max(0,y.min()-2)
 r,v=x.max()+3,y.max()+3
 a=luminance(full[t:v,l:r])
 u=luminance(plate[t:v,l:r])
 ratio=(np.maximum(a,u)+.05)/(np.minimum(a,u)+.05)
 # Remove a thin outer edge at proof size to see what happened to the
 # pigment itself. At phone size include antialiasing and partial pixels.
 z=diff[t:v,l:r]
 if full.shape[1]>=960:mask=cv.erode(z,np.ones((3,3),np.uint8))>=38
 else:mask=z>38
 q=ratio[mask]
 if not len(q):return None
 return dict(left=int(x.min()),right=int(full.shape[1]-1-x.max()),
             span=[int(x.max()-x.min()+1),int(y.max()-y.min()+1)],
             core=int(len(q)),p10=round(float(np.quantile(q,.1)),2),
             median=round(float(np.median(q)),2),p90=round(float(np.quantile(q,.9)),2),
             below2=round(float(np.mean(q<2.0)),3))

def probe(width=1280):
 cv=b.cv()
 size=(320,180)
 names={v:k for k,v in headlines.LABELS.items()}
 assert set(names.values())==set(LIFT)
 lines=[v for v in b.read('edit.json')if v.get('line')]
 camera=Sensor(width,style='sharp')
 summary={}
 pages={}
 font=ImageFont.truetype(str(b.path('assets/inter.ttf')),13)
 for i,line in enumerate(lines):
  name=names[line['line']]
  a=line['readable'];z=line.get('read_until',2700)
  tlist=[a,(a+z)//2,z-1]
  notes={'river':357,'pixel':716,'color':810,'wrap':1043,'bend':1124,
         'request':1473,'drag':1622,'blue':2049,'again':2175,'keep':2451}
  if name in notes:tlist[1]=notes[name]
  page=i//6
  if page not in pages:
   pages[page]=Image.new('RGB',(3*322,6*203),(22,24,24))
  img=pages[page]
  row=i%6
  out=[]
  b.budget()
  for j,f in enumerate(tlist):
   full=rgb(cv,camera,f)
   with removed(name):empty=rgb(cv,camera,f)
   small=[cv.resize(q,size,interpolation=cv.INTER_AREA)for q in (full,empty)]
   proof=ink(cv,full,empty)
   phone=ink(cv,*small)
   if proof is None or phone is None:raise ValueError((name,f,'no ink'))
   out.append(dict(frame=f,proof=proof,phone=phone))
   x=j*322
   y=row*203
   img.paste(Image.fromarray(small[0]),(x,y))
   footer=f'{f:04d}      {name}      {phone["span"][0]} × {phone["span"][1]}'
   ImageDraw.Draw(img).text((x+7,y+182),footer,font=font,fill=(229,232,223))
  summary[name]=out
  print(name,min(r['phone']['median']for r in out),min(r['proof']['p10']for r in out),
        min(min(r['phone']['left'],r['phone']['right'])for r in out),flush=True)
 for j,img in pages.items():
  img.save(b.path('proof')/f'mobile-{j+1}.png')
 b.write('tests/mobile.json',summary)

def drops():
 from readiness import paper
 stages=[469,477,489,498,503,507]
 modes=['chip','proxy']
 w=424;h=201
 sheet,place=paper(w,h,len(modes),len(stages))
 base=system_frame.DROP
 try:
  for j,mode in enumerate(modes):
   system_frame.DROP=mode
   s=Sensor(960,(514,333,w,h))
   for i,f in enumerate(stages):place(s.rgb(f),i,j,f,mode)
   b.budget()
 finally:system_frame.DROP=base
 sheet.save(b.path('proof/drop-motion.jpg'),quality=96,subsampling=0)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 for item in sys.argv[1:]:
  if item=='read':probe()
  elif item=='drop':drops()
  elif item=='fit':
   import leading,optics
   leading.compare()
   optics.trace()
  else:raise ValueError(item)
