"""Perform the local retake checks, then one native encode and its audit.

Run inside projects/queue_run.py after review of the timing cut.
"""
from build import *
import geometer,comfort

def preflight():
 report={}
 for first,stop in [(1185,1203),(1964,2012),(2348,2357)]:
  guard.budget(ROOT,10)
  samples=0
  hits=[]
  for t in range(first*8,stop*8):
   strokes,collisions=geometer.check(t/8)
   samples+=1
   if collisions:hits.append([t/8,collisions])
  report[str(first)]={'samples':samples,'end':stop,'hits':hits}
  print('Composition',first,stop,'collisions',len(hits),hits[:1],flush=True)
 box=comfort.gaps(2350)
 report['2350']=box
 print('Seam clearance',box['nearest_seam'],flush=True)
 log(WORK/'retakes.json',report)

if __name__=='__main__':
 import bind_pages
 parser=argparse.ArgumentParser()
 mode=parser.add_mutually_exclusive_group()
 mode.add_argument('--reuse-pages',action='store_true',help='Use the verified two-GOP source if its fingerprint matches.')
 mode.add_argument('--preview-only',action='store_true',help='Refresh the proxy from the verified native cut.')
 opts=parser.parse_args()
 if not opts.preview_only:
  preflight()
  bind_pages.master(opts.reuse_pages)
 bind_pages.preview()

