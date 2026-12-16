"""Verify the second-edition handoff. Run this from the shared queue."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
PROJECT=EX.parent
HISTORY=PROJECT/'earlier'
sys.path.insert(0,str(PROJECT/'src'))
import release
import render as r
import importlib.util
import hashlib
import json
import subprocess as sp
def artist_match():
 import exposure
 import duet
 import numpy as np
 assert Path(duet.__file__).resolve()==PROJECT/'src'/'duet.py'
 assert (PROJECT/'src'/'choice.py').read_bytes()==(EX/'choice.py').read_bytes()
 def read_as(name,file):
  spec=importlib.util.spec_from_file_location(name,EX/file)
  m=importlib.util.module_from_spec(spec)
  spec.loader.exec_module(m)
  return m
 study=read_as('study','duet.py')
 try:
  sys.modules['duet']=study
  study_camera=read_as('study_camera','watch.py')
 finally:sys.modules['duet']=duet
 watched=[340,342,350,358,366,372,384,390,398,405,414,422,430,437,444,449,454,457,460,465,470,476,493,495,496]
 for f in watched:
  if f%2==0:r.guard.budget(PROJECT,10)
  assert np.array_equal(study_camera.plate(study,f,960),duet.frame(f,960)),f
 print('Selected comparison matches uncompressed B at',watched,flush=True)
 assert duet.START==341. and duet.END==496.
 # Cover unmodified handles, either side of the edit, at the crop where these are re-compressed.
 for f in [261,266,305,330,341,496,518,569,584,601,649,650]:
  if f%2==0:r.guard.budget(PROJECT,10)
  assert np.array_equal(exposure.frame(f,1920),duet.frame(f,1920)),f
 print('Handles match original raw picture',flush=True)
 return watched
def audio(path):
 cmd=['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_entries','packet=pts,duration,data_hash',
      '-show_data_hash','sha256','-of','csv=p=0',str(path)]
 data=sp.check_output(cmd)
 assert data.count(b'SHA256:')>2100
 return dict(packets=data.count(b'SHA256:'),packet_table_sha256=hashlib.sha256(data).hexdigest())
def compare(name):
 cut=r.CUTS[name]
 pairs=[]
 for lo,hi in cut.chapters:
  p=cut.segment(lo,hi)
  old=r.digest(HISTORY/p.relative_to(PROJECT))
  new=r.digest(p)
  assert (old!=new)==((lo,hi)==(261,651)),lo
  pairs.append(dict(chapter=[lo,hi],original=old,revised=new,unchanged=(new==old)))
 before=HISTORY/cut.file
 newaudio=audio(cut.dest)
 assert audio(before)==newaudio
 def md5(p):
  return [l.rsplit(',',1)[-1].strip() for l in p.read_text(encoding='ascii').splitlines() if l and not l.startswith('#')]
 rel=Path('proof')/(name+'-native.md5')
 previous=md5(HISTORY/rel)
 current=md5(PROJECT/rel)
 assert len(current)==len(previous)==2700
 changed=[f for f,(a,b) in enumerate(zip(previous,current)) if a!=b]
 assert min(changed)>=261 and max(changed)<651
 identical=2700-len(changed)
 print(name,'identical AVC chapters',sum(x['unchanged'] for x in pairs),
       'frames',identical,'audio packets',newaudio,flush=True)
 return dict(name=name,sha256=r.digest(cut.dest),bytes=cut.dest.stat().st_size,
             chapter_checks=pairs,unchanged_audio=newaudio,decoded_identical_frames=identical,
             recompressed_difference_extent=[min(changed),max(changed)])
def run():
 history=json.loads((HISTORY/'archive.json').read_text(encoding='utf-8'))
 for f in ('poster.jpg','cues.json','matches.json','output/score.m4a','public.txt','proof/contacts.mp4','src/triage.py'):
  assert r.digest(PROJECT/f)==history[f],f
 s=artist_match()
 allproofs={'variant':'B', 'sampled_exact_B':s,'direction_change':[342,495],
            'proof_sha256':r.digest(EX/'b.mp4'),'master_poster_frame':2079}
 for name,expected in [('preview','74528f566c69d72c3366ea29af0711052b515c429ebae61017e7e594b83d7c4e'),
                       ('master','939cf11957a6db6bf836a379424bb69a68f0b5089c077aa0daab1854e3a7d31a')]:
  r.guard.budget(PROJECT,10)
  assert r.version(r.CUTS[name],base=True)==expected,name
  release.main(name,2079)
  allproofs[name]=compare(name)
  r.jsonfile(PROJECT/'output'/'comparison.json',allproofs)
 agreed={}
 for f in ('poster.jpg','cues.json','matches.json','output/score.m4a','public.txt','proof/contacts.mp4','src/triage.py'):
  assert r.digest(PROJECT/f)==history[f],f
  agreed[f]=history[f]
 allproofs['unchanged_files']=agreed
 r.jsonfile(PROJECT/'output'/'comparison.json',allproofs)
 print('Signed unchanged score, cue list, decoded matches, poster and unaffected picture chapters',flush=True)
if __name__=='__main__':run()

