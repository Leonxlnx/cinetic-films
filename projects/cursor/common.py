"""Cursor | shared workstation setup. Import first."""
from pathlib import Path
import sys,os,datetime as dt, json,subprocess
P=Path(__file__).parent.resolve()
ROOT=P.parents[1]
sys.path.insert(0,str(P))
sys.path.insert(1,str(P.parent))
import guard
guard.gentle()
guard.budget(P,10)
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
os.chdir(P)
def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def pulse():
    guard.budget(P,10)
    return now()
NO_WINDOW=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
def read(p): return Path(p).read_text(encoding="utf-8-sig")
def load(p): return json.loads(read(p))
def save(p,v):
    p=Path(p)
    tmp=p.with_suffix(".writing.json")
    tmp.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding="utf-8")
    tmp.replace(p)
def gated():
    import psutil
    for p in psutil.Process().parents():
        if any(Path(x).name.lower()=='queue_run.py' for x in p.cmdline()):return
    raise RuntimeError('Use the shared queue for this job.')
if __name__=="__main__":print(now(),guard.report(P))
