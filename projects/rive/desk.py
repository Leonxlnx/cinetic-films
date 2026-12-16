"""Limits, path roots, evidence receipts. Run from repository root with .venv."""
from pathlib import Path
import sys, os, time, json, math, hashlib, subprocess
from datetime import datetime, timezone
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
guard.budget(D,10)
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','OPENCV_FOR_THREADS_NUM','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
P,A,M,R,N=(D/x for x in ('proof','assets','audio','research','notes'))
ROOT=D.parents[1]
def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
def save(p,obj):
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def receipt(text):
    with (D/'WORK.md').open('a',encoding='utf-8') as f:f.write('\n- '+now()+' '+text+'\n')
def sha(p):
    return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def get(url,path,overwrite=False):
    """Fetch one public asset and retain accurate final source in private records."""
    import requests
    path = path.resolve()
    if not path.is_relative_to(D): raise ValueError(path)
    if path.exists() and not overwrite:return path
    res=requests.get(url,timeout=(8,30),headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36'})
    res.raise_for_status()
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(res.content)
    with (N/'receipts.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps(dict(date=now(),source=url,final=res.url,local=path.relative_to(D).as_posix(),type=res.headers.get('Content-Type'),size=path.stat().st_size,sha256=sha(path)))+'\n')
    return path
def html(url,name,overwrite=False):
    from bs4 import BeautifulSoup
    return BeautifulSoup(get(url,R/name,overwrite).read_text(encoding='utf-8',errors='ignore'),'html.parser')
def ff(args,**kw):
    return subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1','-filter_threads','1','-y',*map(str,args)],check=True,**kw)
def probe(file):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(file)]))
def cv():
    import cv2
    cv2.setNumThreads(1)
    return cv2
