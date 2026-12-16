"""Scored motion study, preview, and independent cut. Run in one shared ticket.

The first run also records the immutable source inputs. If only a preview
source changes later, use --without-proof to keep the original score proof.
"""
from render import *
import verify
from importlib.metadata import version
import json
import csv
from collections import Counter
import argparse
import re
from base64 import b64encode
def sources():
 guard.budget(R,10)
 # Validate both the editorial extraction and the embedded data artifact.
 with (R/'Kilauea-2025.csv').open('r',encoding='utf-8-sig',newline='') as stream:
  rows=list(csv.reader(stream))
 measures={int(k):[a,b,int(h)] for k,a,b,h in rows[1:]}
 assert list(measures)==list(range(4,40))
 assert measures[5]==['2025-01-22','2025-01-23',41]
 assert measures[16]==['2025-03-31','2025-04-02',326]
 assert measures[35]==['2025-10-17','2025-10-18',479] and max(m[-1] for m in measures.values())==479
 html=(R/'How-High.html').read_text('utf-8-sig')
 assert b64encode((R/'Kilauea-2025.csv').read_bytes()).decode('ascii') in html
 assert b64encode((R/'ref/Figtree.ttf').read_bytes()).decode('ascii') in html
 assert (R/'ref/Figtree-OFL.txt').read_text('utf-8-sig') in html
 assert html.count('<tr id="ep')==36 and '<script src' not in html and 'fetch(' not in html
 for name in ['edit','public-share-edit']:
  plan=json.loads((R/(name+'.json')).read_text('utf-8-sig'))
  assert plan[0]['frame']==0 and plan[-1]['readable']==LOCK
  assert [b['frame'] for b in plan]==sorted(set(b['frame'] for b in plan))
  assert len(plan)==22
 for name in ['public','public-share']:
  s=(R/(name+'.txt')).read_text('utf-8-sig')
  assert 'Creative Commons Attribution 4.0 International (CC BY 4.0)' in s
  assert 'USGS video by M. Zoeller.' in s
  if name=='public-share':assert 'claude' not in s.lower() and 'anthropic' not in s.lower()
 variants=sorted(set(PICFILES+AUDIOFILES+['ref/Figtree-OFL.txt','reading.html','reading.js','reader.py',
                                         'reader-test.js','How-High.html','public.txt','public-share.txt','credits.md',
                                         'edit.json','public-share-edit.json','details.json','verify.py','advance.py','onsets.py','rehearse.py']))
 versions={k:version(k) for k in ('numpy','scipy','skia-python','opencv-python-headless','uharfbuzz','fonttools','pyloudnorm','soundfile')}
 details={'python':sys.version.split()[0],'ffmpeg':sp.check_output(['ffmpeg','-version']).decode().splitlines()[0],
          'libraries':versions,'picture_inputs':digest(PICFILES),'audio_inputs':digest(AUDIOFILES),
          'sha256':{k:fingerprint(k) for k in variants if k not in SHORTCUTS},
          'proxy_count':len(SHORTCUTS),'proxy_combined_sha256':digest(SHORTCUTS)}
 write_json(DATA/'build-check.json',details)
 print('Input checks passed. Picture',details['picture_inputs'][:12],'sound',details['audio_inputs'][:12],flush=True)

def preview(withproof=True,rebuild=False):
 sources()
 if withproof:
  short(TEST,'proof.mp4','How High? · Structural lettering study',rebuild)
  verify.sample_report(R/'proof.mp4',TEST)
  print('Structural proof complete.',flush=True)
 short(CUT,'preview.mp4','How High? · Independent application study preview',rebuild)
 verify.sample_report(R/'preview.mp4',CUT)
 short(CLOSE,'review/public-close.mp4','How High? · Closing study',rebuild)
 verify.sample_report(R/'review/public-close.mp4',CLOSE)
 print('Preview and end study complete.',flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--without-proof',action='store_true')
 p.add_argument('--force',action='store_true')
 p.add_argument('--sources',action='store_true')
 p.add_argument('--master',action='store_true')
 args=p.parse_args()
 if args.sources:sources()
 elif args.master:
  sources()
  from rehearse import pins,marks
  pins()
  marks()
  master(args.force)
 else:preview(not args.without_proof,args.force)


