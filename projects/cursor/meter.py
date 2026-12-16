"""Map four bars, phrases, dominant transients and edit points in the selected recording."""
from common import *
import numpy as np,soundfile as sf
from scipy.signal import resample_poly,find_peaks,correlate
from scipy.ndimage import uniform_filter1d,maximum_filter1d
def mono(key):
    with sf.SoundFile(f'sound/{key}.mp3') as r:
        out=[]
        for x in r.blocks(blocksize=r.samplerate*10,dtype='float32'):
            out.append(resample_poly(x.mean(axis=1),12000,r.samplerate))
    return np.concatenate(out)
def feature(x):
    N=768
    bands=np.array([[1,5],[5,18],[18,82],[82,229],[229,373]])
    win=np.hanning(N).astype('f')
    stroke=np.lib.stride_tricks.sliding_window_view(np.pad(x,N//2),N)[::60]
    values=[]
    for i in range(0,len(stroke),512):
        S=np.abs(np.fft.rfft(stroke[i:i+512]*win,axis=-1)).astype('f')*(4/N)
        L=np.log1p(360*S)
        lines=[(S[:,a:b]**2).sum(axis=1) for a,b in bands]
        lines.extend([L[:,a:b].mean(axis=1) for a,b in bands])
        values.append(np.stack(lines,axis=1))
    v=np.concatenate(values,axis=0)
    return 10*np.log10(1e-10+v[:,:5]),np.maximum(0,v[1:,5:]-v[:-1,5:])
def run(key):
    x=mono(key)
    db,on=feature(x)
    f=on.mean(axis=1)
    g=on[:,0]*.7+on[:,1]*.3
    np.savez_compressed(f'refs/{key}-pulse.npz',db=db,on=on)
    corr=correlate(f-f.mean(),f-f.mean(),mode='full',method='fft')[len(f)-1:]
    peaks=find_peaks(corr[:2200],distance=11)[0]
    strong=sorted([int(p) for p in peaks if p>52],key=lambda t:-corr[t])[:16]
    print(key,len(x)/12000.,'peaks',[(p,round(12000/p,2),round(float(corr[p]/corr[0]),2)) for p in strong])
    def attacks(a,b,v=f):
        k=find_peaks(v[a:b],distance=31)[0]+a
        return [round(float(t/200),3) for t in sorted(sorted(k,key=lambda j:-v[j])[:9])]
    for k in range(0,len(f),2000):
        m=k+2000
        print(f'{k/200:6.1f}',np.rint(10*np.log10((10**(.1*db[k:m])).mean(axis=0))).astype(int).tolist(),
              attacks(k,m,g),attacks(k,m))
    print(pulse(),'max_dB',20*np.log10(abs(x).max()))
if __name__=="__main__":
    gated()
    run('all-out-1')
