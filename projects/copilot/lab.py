"""One serial comparison ticket. Every step leaves its own evidence on disk."""
from device import *
from guard import report
import gc,traceback,importlib,argparse
PLAN={
    'lead':('handover','panels',[]),
    'bind':('binding','panels',[]),
    'menu':('menu_check','proofs',[]),
    'print':('print_match','inspect',[]),
    'panels':('double','panels',[]),
    'sound':('monitoring','profile',['draft-a']),
    'motion':('double','both',[]),
    'lead-motion':('handover','moving',[]),
    'bind-motion':('binding','moving',[]),
    'trace':('tracking','track',[]),
}
def run(names,seconds):
    start=time.monotonic()
    records=[]
    failed=[]
    for name in names:
        if time.monotonic()-start>seconds:
            print('Hold the remaining tests for another ticket',names[names.index(name):],flush=True)
            break
        budget(ROOT)
        t=time.monotonic()
        print(name,report(ROOT),flush=True)
        mod,method,args=PLAN[name]
        try:
            getattr(importlib.import_module(mod),method)(*args)
        except Exception as exc:
            traceback.print_exc()
            failed.append(name)
        gc.collect()
        elapsed=round(time.monotonic()-t,3)
        records.append(dict(step=name,elapsed=elapsed,passed=name not in failed))
        print(records[-1],flush=True)
    tag='-'.join(names)
    (ROOT/'research'/('lab-'+tag+'.json')).write_text(json.dumps(records,indent=2),'utf8')
    if failed:raise RuntimeError('Check '+str(failed))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--steps',nargs='+',choices=list(PLAN),default=list(PLAN))
    p.add_argument('--seconds',type=int,default=173)
    opts=p.parse_args()
    run(opts.steps,opts.seconds)
