"""Bundle small sequential proof steps in one short queue admission.

    .../batch.py native.py model.py ... :: proof.py study 410 430 ...
"""
from pathlib import Path
import sys, subprocess, time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
if __name__=='__main__':
    args=list(sys.argv[1:])
    started=time.perf_counter()
    while args:
        guard.budget(P,10)
        j=args.index('::') if '::' in args else len(args)
        q,args=args[:j],args[j+1:]
        path=(P/q[0]).resolve()
        if path.parent!=P or path.suffix!='.py' or path.name=='batch.py':raise ValueError(path)
        print('[%.1fs]'%(time.perf_counter()-started),*q,flush=True)
        subprocess.run([sys.executable,str(path),*q[1:]],cwd=P,check=True)
    print('[%.1fs]'%(time.perf_counter()-started),'Done',flush=True)
