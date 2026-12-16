"""Wefto, a fictional responsive illustration studio.

All time arguments in the animation modules are zero-based 60 Hz frame positions.
All visual measures are given in 1080p output pixels.
"""
from pathlib import Path
import sys,os,subprocess as sp,math,datetime as dt
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
guard.budget(D,10)
for p in ('font','cache','scratch','proof','sounds','ref','media'):
 (D/p).mkdir(exist_ok=True)
W,H,FPS,COUNT=1920,1080,60,2700

def check():
 return guard.budget(D,10)

def qrun(cmd,**kw):
 return sp.run(list(map(str,cmd)),check=True,creationflags=getattr(sp,'CREATE_NO_WINDOW',0),**kw)

def utc():
 return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
