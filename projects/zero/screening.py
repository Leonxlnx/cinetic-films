"""Run the timing copy or the master and the site checks in one queue turn.

The two jobs run in sequence so film and browser never share a GL
context. Either can be rerun on its own.
"""
from pathlib import Path
import sys,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()

def run(name,*args):
    guard.budget(P,10)
    print('Starting',name,*args,flush=True)
    job=subprocess.run([sys.executable,'-B','-X','utf8',str(P/(name+'.py')),*args])
    print('Finished',name,job.returncode,flush=True)
    return job.returncode

if __name__=='__main__':
    if '--master' in sys.argv:
        site=run('webtest','web9','--match','--recover')
        picture=run('campaign','master','--poster-at','2038')
    else:
        picture=run('campaign','preview')
        site=run('webtest','web8','--complete')
    raise SystemExit(picture or site)
