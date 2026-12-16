"""Independent check of the print file against its appearance in the movie."""
import bench as b
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import os,json,sys
from pathlib import Path
import coda,lookback

SCALE=640
HEIGHT=360
FRAME=2509
def luminance(cv,p):
 return cv.cvtColor(np.asarray(p),cv.COLOR_RGB2GRAY)
def window(cv,p,start,stop):
 x0,y0=start;x1,y1=stop
 return p[y0:y1,x0:x1,:]
def inspect(d):
 import assurance
 cv=b.cv()
 # First verify that the independently rendered proof corresponds to
 # this exact, audited single-page PDF. The comparison sheet is a local
 # rendering from Poppler, including both embedded type and image data.
 report=b.read('tests/page-audit.json')
 key=b.sha('Meander.pdf')
 assert key==report['sha256']
 capture=b.path('proof/paper-trim.jpg')
 info=b.read('tests/proof-reading.json')
 if (not capture.exists() or info.get('document')!=key or info.get('capture')!=b.sha(capture)):
  import sheet
  sheet.verify()
 proof=Image.open(capture).convert('RGB')
 assert proof.size==(1920,1080)
 # The final registered page lives on one still plane. Read the actual
 # movie by random access and compare that seek to the sequential pass.
 seen=b.read(d.prefix+'-seek.json')
 tag=assurance.seek(d,FRAME)
 if str(FRAME)in seen:assert tag==seen[str(FRAME)]
 frame=lookback.exact(d,FRAME)
 x,y,z=coda.duplicate(FRAME)
 assert not any(coda.leaves.travel(FRAME))
 k=d.width/1920
 region=(x*k,y*k,(x+1920*z)*k,(y+1080*z)*k)
 size=(SCALE,HEIGHT)
 still=frame.resize(size,Image.Resampling.LANCZOS,box=region)
 paper=proof.resize(size,Image.Resampling.LANCZOS)
 A,B=[np.asarray(q)for q in (paper,still)]
 # Read the page in its actual display space. A perfect score is neither
 # expected nor desired after font hinting, resampling, and YUV 4:2:0.
 out={}
 for name,l,t,r,z in (
   ('page',0,0,SCALE,HEIGHT),('title',10,20,263,112),
   ('article',17,119,189,310),('photo',419,23,620,331),('curve',158,81,355,283)):
  U=A[t:z,l:r,:]
  V=B[t:z,l:r,:]
  G=cv.GaussianBlur(luminance(cv,U),(5,5),.72)
  H=cv.GaussianBlur(luminance(cv,V),(5,5),.72)
  score=cv.matchTemplate(H,G[4:-4,4:-4],cv.TM_CCOEFF_NORMED)
  _,best,_,(x,y)=cv.minMaxLoc(score)
  difference=cv.absdiff(cv.GaussianBlur(U,(5,5),.9),cv.GaussianBlur(V,(5,5),.9))
  out[name]=dict(luma_correlation=round(float(score[4,4]),6),best=round(float(best),6),
                 best_offset=[x-4,y-4],mean_channel_error=round(float(difference.mean()),4))
 img=Image.new('RGB',(2*SCALE+8,416),(21,26,23))
 draw=ImageDraw.Draw(img)
 font=ImageFont.truetype(str(b.path('assets/inter.ttf')),18)
 for j,(im,label)in enumerate(((paper,'Meander at trim size'),(still,'Registered spread at frame 2509'))):
  x=j*(SCALE+8)
  draw.text((x+8,14),label,font=font,fill='white')
  img.paste(im,(x,49))
 img.save(b.path('proof')/d.name/'paper.png')
 b.write(d.prefix+'-print.json',dict(frame=FRAME,pdf=key,image=b.sha(capture),picture=tag,
    source_rect=list(region),comparison=list(size),stats=out))
 print('Decoded print',[(k,v['luma_correlation'],v['best_offset'])for k,v in out.items()],flush=True)
 return out
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 from film import DELIVERIES
 inspect(DELIVERIES[sys.argv[1]])
