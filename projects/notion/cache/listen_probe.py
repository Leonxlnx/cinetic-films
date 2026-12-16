"""Check recorded attacks against authored positions without level bias."""
from pathlib import Path
import math,sys,subprocess as sp
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import json,numpy as np,soundfile as sf
from functools import lru_cache

@lru_cache(maxsize=3)
def load(name):
    x,h=sf.read(D/'audio'/name,dtype='float32',always_2d=True)
    return x.mean(axis=1),h
def measure(c):
    x,h=load(c['file'])
    a,b=c['source_trim_s']
    hit=c['source_sync_s'];rate=c['rate']
    win=round(h*.004)
    q=x[round(a*h):round(b*h)]
    q=q[:len(q)//win*win].reshape(-1,win)
    e=np.mean(q**2,axis=1)
    t=a+(np.arange(len(e))+.5)*win/h
    onset=np.maximum(0,e[1:]**.28-e[:-1]**.28)
    delay=round((t[e.argmax()]-hit)*60/rate,2)
    amax=round((t[1+onset.argmax()]-hit)*60/rate,2)
    return (delay,amax,round(float(t[e.argmax()]),4))
if __name__=='__main__':
    seen=set()
    for c in json.loads((D/'cues.json').read_text('utf8')):
        sig=(c['file'],c['source_sync_s'])
        if sig in seen:continue
        seen.add(sig)
        d,o,v=measure(c)
        print('%s %.3f => %5.2ff / %5.2ff peak %.3f    %s'%(sig[0][3:-4],sig[1],d,o,v,c['action']))

