"""Shared environment and paths for this film. No external service or hardware acceleration."""
from pathlib import Path
import sys
ROOT=Path(__file__).parent.resolve()
REPO=ROOT.parents[1]
sys.path[:0]=[str(ROOT.parent),str(REPO/'cinetic-studio'/'scripts')]
import guard
guard.gentle()
guard.budget(ROOT,10)
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[key]='1'
import math,json,hashlib
import numpy as np
from functools import lru_cache
from datetime import datetime,timezone

FPS=60
SR=48000
SPF=SR//FPS
LENGTH=2700
SOURCE=ROOT/'sources'
BUILD=ROOT/'build'
RESEARCH=ROOT/'research'
PROOF=ROOT/'proof'
FONTS=ROOT/'fonts'
for place in (PROOF,BUILD):place.mkdir(exist_ok=True)
def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for x in iter(lambda:f.read(1024*1024),b''):h.update(x)
    return h.hexdigest()
def dump(path,data):
    if not isinstance(path,Path):path=ROOT/path
    tmp=path.with_suffix('.partial'+path.suffix)
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(path)
def bound(v):return max(0.,min(1.,v))
def mix(a,b,x):return a+(b-a)*x
def u(f,start,end):return bound((f-start)/(end-start))
def smooth(x):return x*x*(3-2*x)
def ease(f,a,b):return smooth(u(f,a,b))
def cubic(f,a,b):
    v=u(f,a,b)
    return 4*v**3 if v<.5 else 1-4*(1-v)**3
def out(f,a,b,k=3):return 1-(1-u(f,a,b))**k
def enter(f,a,b,k=3):return u(f,a,b)**k
def gate(f,a,b,c,d):return ease(f,a,b)*(1-ease(f,c,d))
def degrees(x):return math.degrees(x)
def db(v):return 20*np.log10(1e-12+np.asarray(v))
def gain(v):return 10.**(v/20)
def rms(x):return float(np.sqrt(np.mean(np.square(x))+1e-16))

