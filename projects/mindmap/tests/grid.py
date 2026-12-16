from pathlib import Path
import numpy as np
from scipy import signal
import subprocess as sp
def take(name,t,d,sr=12000):
    return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-threads','1','-filter_threads','1','-ss',str(t),'-t',str(d),'-i','cache/'+name+'.mp3','-ac','1','-ar',str(sr),'-f','f32le','-']),np.float32)
def info(name):
    x=take(name,0,85)
    f,t,X=signal.stft(x,12000,nperseg=600,noverlap=556)
    Y=np.abs(X)
    onset=np.maximum(0,np.diff(Y**.65,axis=-1)).sum(axis=0)
    onset=np.clip(onset,0,np.percentile(onset,99.4))
    onset-=np.mean(onset)
    r=signal.correlate(onset,onset)[len(onset)-1:]
    peaks,_=signal.find_peaks(r);pp=sorted([p for p in peaks if .26 < t[p] < 2],key=lambda p:-r[p])[:9]
    print(name,len(x)/12000,[(round(t[p],4),round(60/t[p],2),round(r[p]/r[0],3)) for p in pp])
    s=t[pp[0]]
    i=np.arange(161)
    tempos=np.linspace(s-.004,s+.004,len(i))
    q=np.exp(1j*2*np.pi*t[1:,None]/tempos[None,:]).astype('complex64').T@onset
    best=np.argmax(np.abs(q))
    s=tempos[best]
    print('pulse',60/s,'start', np.angle(q[best])/(2*np.pi)*s)
    f,t,X=signal.stft(x,12000,nperseg=4800,noverlap=3600)
    for i in np.arange(0,81,8):
        sel=(f>70)&(f<520)
        y=np.mean(np.abs(X[sel][:,(t>=i)&(t<i+8)])**1.05,axis=-1)
        p=np.bincount(np.int32(np.rint(12*np.log2(f[sel]/440.)+69))%12,weights=y)
        print(i, ' '.join(['C C# D Eb E F F# G Ab A Bb B'.split()[m]+str(round(p[m]/p.max()*100)) for m in np.argsort(-p)[:5]]))
if __name__=='__main__':
    for n in ('ModernJazzSamba','Origami'):info(n)

