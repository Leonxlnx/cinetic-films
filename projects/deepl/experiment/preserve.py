"""Read the approved cut's receipts without altering any of them."""
from leaf import ROOT,HERE
import build,json
def approved():
 handoff=json.loads((ROOT/'work/delivery.json').read_text('utf-8'))['files']
 originals=json.loads((ROOT/'work/inputs.json').read_text('utf-8'))['assets']
 files=handoff|originals
 changed=[]
 for path,metadata in files.items():
  expected=metadata['sha256']
  actual=build.digest(ROOT/path)
  if actual!=expected:changed.append(path)
 return {'approved_files':len(handoff),'listed_inputs':len(originals),
         'unique_count':len(files),'discrepancies':changed,'approved_master':handoff['final.mp4']}

def sync(name):
 import transport,subprocess
 import numpy as np
 pairs=[]
 file=HERE/(name+'.mp4')
 meta=json.loads((HERE/(name+'.json')).read_text('utf-8'))
 assert build.digest(file)==meta['sha256']
 q=['ffmpeg','-hide_banner','-v','error','-threads','1','-i',str(file),
    '-vn','-map','0:a:0','-c:a','pcm_f32le','-f','f32le','-']
 pcm=np.frombuffer(subprocess.check_output(q,**build.HIDDEN),np.float32).reshape(-1,2)
 with transport.sf.SoundFile(build.PREMIX) as src:
  for f in (704,800,880,974,1045,1094):
   sz=transport.HALF
   stride=transport.RADIUS
   src.seek(f*800-sz)
   reference=src.read(2*sz,dtype='float64',always_2d=True)
   local=(f-meta['start'])*800
   observed=pcm[local-sz-stride:local+sz+stride].astype(np.float64)
   vals=transport.compare(reference,observed)
   pairs.append({'frame':f,**vals})
 report=approved()
 report.update(proof=meta['sha256'],comparison=pairs,
     proof_first_frame=meta['start'],proof_last_frame=meta['stop']-1)
 build.log(HERE/(name+'-receipt.json'),report)
 print('Approved files unchanged',report['unique_count'],report['discrepancies'],flush=True)
 print('Score offsets in samples',[p['samples_late'] for p in pairs],flush=True)
 assert not report['discrepancies'] and max(abs(p['samples_late']) for p in pairs)<2
if __name__=='__main__':
 import sys
 if len(sys.argv)>1:sync(sys.argv[1])
 else:print(approved())

