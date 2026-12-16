"""Grouped Wave 3 native mechanical passages and scored cut inspection."""
from master import ROOT,guard,call
from pathlib import Path
import sys,argparse
def proof(proxy):
    path=ROOT/'review'/f'strava-{proxy}.mp4'
    call(sys.executable,'-u',ROOT/'pilot_audit.py',path)
    call(sys.executable,'-u',ROOT/'inspect_cut.py','--out',path,'--width',960)
def dynamics(key,samples):
    call(sys.executable,'-u',ROOT/'passages.py','dynamics','--key',key,'--width',1920,'--samples',samples)
    call(sys.executable,'-u',ROOT/'mechanical_check.py','--key',key,'--samples',samples)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='v3f')
    p.add_argument('--proxy',default='v3e')
    p.add_argument('--samples',type=int,default=6)
    p.add_argument('--stage',choices=['proof','dynamics','both'],default='both')
    o=p.parse_args()
    fails=[]
    for stage,f in [('dynamics',lambda:dynamics(o.key,o.samples)),('proof',lambda:proof(o.proxy))]:
        if o.stage not in ('both',stage):continue
        try:f()
        except Exception as e:
            fails.append((stage,str(e)))
            print(stage,repr(e),flush=True)
    if fails:raise RuntimeError(fails)

