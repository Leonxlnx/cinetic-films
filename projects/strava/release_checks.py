"""Independent decoded and source checks in one bounded render-queue job."""
from master import ROOT,V,call,prove,FRAMES,guard
import argparse,sys
def review(path):
    script=ROOT.parent.parent/'cinetic-studio'/'scripts'/'review.py'
    times=[0.,.37,1.81,5.23,7.27,11.82,12.56,15.,16.36,16.88,18.49,21.82,22.7333,25.9167,
           28.1833,30.,31.65,31.8167,34.55,37.35,38.32,40.91,44.50]
    details=[(88,810,150),(159,848,260),(985,1031,551),(1364,955,537),
             (1909,969,572),(2243,1032,914),(2455,935,544)]
    items=[s for row in details for s in ('--detail',*row)]
    call(sys.executable,'-u',script,path,'--fps',60,'--size','1920x1080','--minimum',40,
         '--max-peak',-1.2,'--strict-cadence','--web','--html','--auto','--at',*times,
         '--cues',ROOT/'cues.json',*items,'--out',V/(path.stem+'-proof'))
STEPS=('seams','pilot_audit','cuecheck','microcheck','titleproof','brandcheck','reach','mapcheck','review')
def run(path,steps):
    info=prove(path,FRAMES,1920)
    print('Release SHA-256',info['sha256'],flush=True)
    failed=[]
    for step in steps:
        guard.budget(ROOT)
        try:
            if step=='review':review(path)
            elif step=='titleproof':call(sys.executable,'-u',ROOT/'titleproof.py','--source',path)
            else:call(sys.executable,'-u',ROOT/(step+'.py'),path)
        except Exception as error:
            failed.append((step,str(error)))
            print(step,'error',error,flush=True)
    if failed:raise RuntimeError(failed)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('--steps',nargs='+',choices=STEPS,default=STEPS)
    p.add_argument('--cover',help='Optional file for the two-frame cover adjustment')
    o=p.parse_args()
    if o.cover:call(sys.executable,'-u',ROOT/'cover_detail.py','--offset',2,'--file',o.cover)
    run(ROOT/o.source,o.steps)
