"""Produce and inspect the actual static paper result from the ad."""
import bench as b
from proofpress import *
from PIL import Image,ImageChops
import subprocess
def poppler(*args):
 p=subprocess.run(list(map(str,args)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=b.CREATION_FLAGS)
 if p.stderr:print(p.stderr.decode('utf8','replace')[:1000],flush=True)
 if p.returncode:raise RuntimeError('Poppler could not read the exported sheet.')
 assert not p.stderr
 return p.stdout
def verify():
 pdf=b.path('Meander.pdf')
 info=poppler('pdfinfo','-box',pdf).decode('utf8','replace')
 details={}
 for line in info.splitlines():
  a,_,v=line.partition(':')
  if a in ('Pages','TrimBox','MediaBox','CropBox','BleedBox','Page size','Title','Subject','JavaScript','Encrypted','File size','PDF version'):
   details[a]=v.strip()
 print(info[-570:],flush=True)
 assert details['Pages']=='1' and details['JavaScript']=='no'
 assert details['Encrypted']=='no'
 x,y,w,h=map(float,details['TrimBox'].split())
 assert abs((w-x)/72*25.4-288)<.009 and abs((h-y)/72*25.4-162)<.009
 # Render through an independent PDF parser at twice the design coordinates.
 bitmap=poppler('pdftoppm','-singlefile','-r',f(RES*25.4/.15-.0001),'-freetype','yes',pdf)
 sheet=Image.open(io.BytesIO(bitmap)).convert('RGB')
 print('Poppler dots',sheet.size,flush=True)
 expected=(PAPER_W*RES,PAPER_H*RES)
 assert sheet.size==expected
 trimmed=sheet.crop((MARGIN*RES,MARGIN*RES,(MARGIN+W)*RES,(MARGIN+H)*RES)).resize((W,H),Image.Resampling.LANCZOS)
 sheet.resize((PAPER_W,PAPER_H),Image.Resampling.LANCZOS).save(b.path('proof/paper.jpg'),quality=95,subsampling=0)
 trimmed.save(b.path('proof/paper-trim.jpg'),quality=94,subsampling=0)
 source,c=canvas(W,H)
 journal.spread(c,BANK,grade=3)
 snap=source.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
 assert snap.shape==(H,W,4)
 arr=np.array(trimmed).astype(np.int16)
 compare=np.abs(arr-snap[:,:,:3].astype(np.int16))
 text=(np.arange(W)[None,:]+13<BANK.mesh(np.arange(H))[:,None])&(np.arange(W)[None,:]<940)
 img=np.arange(W)[None,:]-2>BANK.mesh(np.arange(H))[:,None]
 printed=text&(snap[:,:,0]<130)
 paper=text&(snap[:,:,0]>237)
 metrics=dict(dots=sheet.size,mean=float(compare.mean()),text=float(compare[text].mean()),
         photo=float(compare[img].mean()),ink_runs=int(printed.sum()),ink_error=float(compare[printed].mean()),
         paper_error=float(compare[paper].mean()),ink_covered=float(np.mean(arr[:,:,0][printed]<187)))
 print('Alignment',metrics,flush=True)
 b.write('tests/proof-reading.json',dict(probe=details,poppler=metrics,
    document=b.sha(pdf),capture=b.sha('proof/paper-trim.jpg')))
 assert metrics['ink_covered']>.906 and metrics['mean']<12,(metrics['ink_covered'],metrics['mean'])
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 if 'verify' not in sys.argv:
  info=render()
  print('Written',info,flush=True)
  b.write('tests/proof-layout.json',info)
 verify()
