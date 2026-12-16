"""Short verification pass. Continue independently through both checks."""
from inputs import *
import subprocess as sp
import argparse
from time import perf_counter as clock
def run(o):
    start=clock()
    work=[('verify.py',['--key',o.key,'--steps','joins',*(['review']if not o.skip_review else [])])]
    if not o.skip_recovery:work.append(('recover.py',['--key',o.key,'--take',o.take]))
    failed=[]
    for script,opts in work:
        budget(ROOT)
        if script=='recover.py' and clock()-start>410.:
            print('Deferring plate recovery after long QC pass.',flush=True)
            return
        dest=V/('master-'+o.key+'-'+Path(script).stem+'-'+o.take+'.txt')
        with dest.open('wb') as log:
            r=sp.run([sys.executable,'-u',str(ROOT/script),*opts],cwd=ROOT,stdout=log,stderr=sp.STDOUT)
        print(script,'exit',r.returncode,round(clock()-start,1),'s',flush=True)
        if r.returncode:
            print(dest.read_text('utf8',errors='replace')[-680:],flush=True)
            failed.append(script)
    if failed:raise RuntimeError('See logs for '+','.join(failed))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a')
    p.add_argument('--take',default='one')
    p.add_argument('--skip-review',action='store_true')
    p.add_argument('--skip-recovery',action='store_true')
    run(p.parse_args())

