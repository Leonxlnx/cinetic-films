"""Common local budget and source paths. Import this before numeric libraries."""
from pathlib import Path
import math, json, os, re, sys, time, subprocess, hashlib, urllib.parse
ROOT = Path(__file__).resolve().parent
PROJECTS = ROOT.parent
STUDIO = PROJECTS.parent / 'cinetic-studio'
sys.path.insert(0,str(ROOT))
sys.path.append(str(PROJECTS))
import guard
sys.path.remove(str(PROJECTS))
guard.gentle()
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
D = {name:ROOT/name for name in ('proof','art','wave','web','music','foley','test','assets')}
for folder in D.values():
    folder.mkdir(exist_ok=True,parents=True)
os.chdir(ROOT)

def readjson(f):
    return json.loads(Path(f).read_text(encoding='utf-8-sig'))

def exportjson(f,data):
    Path(f).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def fetch(url,out=None,timeout=22,limit=25):
    """Public original sources only. Cache by explicit project-local path."""
    import requests
    if out is not None:
        out=Path(out)
        assert out.resolve().is_relative_to(ROOT)
        if out.exists():return out.read_bytes()
    chunks=[]
    with requests.get(url,timeout=timeout,stream=True) as resp:
        resp.raise_for_status()
        count=0
        for data in resp.iter_content(65536):
            count+=len(data)
            if count>limit*1048576:raise ValueError(f"{url} larger than {limit} MiB")
            chunks.append(data)
    blob=b''.join(chunks)
    if out:
        out.write_bytes(blob)
    return blob

def size():
    print(f"{sum(f.stat().st_size for f in ROOT.rglob('*') if f.is_file())/1048576:.1f} MiB in {ROOT.name}")
if __name__=='__main__':
    size()
    print(guard.report(ROOT))

