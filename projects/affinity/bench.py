"""Workspace-local film clock, paths and bounded process utilities."""
from pathlib import Path
import datetime as dt, json, os, sys, subprocess, hashlib
P=Path(__file__).resolve().parent
PROJECTS=P.parent
ROOT=PROJECTS.parent
SKILL=ROOT/'cinetic-studio'/'scripts'
sys.path.insert(0,str(PROJECTS))
import guard
guard.gentle()
guard.budget(P,10)
sys.path.insert(0,str(SKILL))
for name in 'assets proof tests cache music sounds'.split(): (P/name).mkdir(exist_ok=True)
WIDTH,HEIGHT,FPS,RATE,N=1920,1080,60,48000,2700
AUDIO_FRAMES=RATE*N//FPS
SPF=RATE//FPS
CREATION_FLAGS=getattr(subprocess,'CREATE_NO_WINDOW',0)
def budget():
 return guard.budget(P,10)
def utc():
 return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def path(q):
 p=(P/q).resolve()
 assert p.is_relative_to(P)
 return p
def sha(p):
 with path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,data):
 path(p).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
def read(p):
 return json.loads(path(p).read_bytes())
def pipe(args):
 return subprocess.check_output(list(map(str,args)),creationflags=CREATION_FLAGS)
def decode(p,rate=48000,channels=2,ss=0,limit=None):
 import numpy as np
 times=['-ss',str(ss)] if ss else []
 if limit:times+=['-t',str(limit)]
 opts=['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','1','-filter_threads','1',*times,
       '-i',path(p),'-vn','-sn','-ac',channels,'-ar',rate,'-f','f32le','-']
 return np.frombuffer(pipe(opts),'<f4').reshape(-1,channels)
def cv():
 import cv2
 cv2.setNumThreads(1)
 cv2.ocl.setUseOpenCL(False)
 return cv2
