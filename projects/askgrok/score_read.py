"""Probe the artist masters' beat clocks, not a resynthesis."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import json
import numpy as np
from scipy import signal
import soundfile as sf
from functools import lru_cache

R=48000
AUDIO=P/'sources/audio'
AUD=P/'audition'

@lru_cache(maxsize=1)
def stereo(stem):
    y,sr=sf.read(AUDIO/(stem+'.mp3'),dtype='float32')
    if sr!=R:
        import math
        m=math.gcd(sr,R)
        y=signal.resample_poly(y,R//m,sr//m,axis=0)
    return y

def listen(mix,begin=0.,span=10.4,path=AUD/'trial.wav'):
    fragment=mix[round(begin*R):round((begin+span)*R)].copy()
    if fragment.ndim==1:fragment=np.stack([fragment]*2,axis=1)
    fragment*=.15/max(.0001,np.sqrt(np.mean(fragment**2)))
    fragment/=max(1.,np.max(np.abs(fragment))/.86)
    fragment[-1100:]*=np.hanning(2200)[1100:,None]
    fragment[:200]*=np.hanning(400)[:200,None]
    sf.write(path,fragment,R,'PCM_24')

def clock(name,start=0.,end=132.):
    y,s=sf.read(AUDIO/(name+'.mp3'),dtype='float32')
    length=len(y)/s
    a=y[round(start*s):round(end*s)].mean(axis=1)
    print(name,'seconds',round(length,3))
    hop=round(s*.005)
    f,t,h=signal.stft(a,fs=s,nperseg=4*hop,noverlap=3*hop)
    q=np.sqrt(np.abs(h))
    n=np.maximum(q[:,1:]-q[:,:-1],0.).sum(axis=0)
    z=signal.correlate(n-n.mean(),n-n.mean(),mode='full')[len(n)-1:]
    z/=z[0]
    lo=round(60./166*s/hop);hi=round(60./80*s/hop)
    vals=[]
    for k in range(lo,hi):
        if z[k]<=max(z[k-1],z[k+1]):continue
        real=k+.5*(z[k-1]-z[k+1])/(z[k-1]-2*z[k]+z[k+1])
        vals.append((round(z[k],3),round(60*s/(real*hop),2)))
    print('beats',sorted(vals,reverse=True)[:4])
    peaks=signal.find_peaks(n,distance=.22*s/hop)[0]
    print('onsets',','.join(str(round(t[v]+start,3)) for v in peaks[np.argsort(n[peaks])[::-1][:12]]))
    return n,t[:-1]+start
if __name__=='__main__':
    guard.budget(P,10)
    for k in sys.argv[1:]:clock(k)
