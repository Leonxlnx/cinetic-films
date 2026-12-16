"""Split the 24 bar edit into rides and music with a shared stereo mask.

Keep the analysis local, at studio rate. The interchannel phase is the original
performer's. A note or a hit can move between layers without a crossover ridge.
"""
from studio import P,D,Q,A,guard
import numpy as np
from scipy import signal,ndimage as ndi,fft
import soundfile as sf
from pathlib import Path
import math,sys,hashlib,time
sys.path[:0]=[str(P),str(Q)]
from arrange import CHOICES,music,source_at
def bands(x,sr=48000,w=2304,hop=384):
    a=x.astype('float32')
    n=len(a)
    pad=hp=hop*33
    d=(hop-n%hop)%hop
    source=np.pad(a,((pad,pad+d),(0,0)),mode='reflect')
    wo=np.sqrt(signal.windows.hann(w,sym=False).astype('float32'))
    norm=(wo*wo).sum()/hop
    frames=np.lib.stride_tricks.sliding_window_view(source,w,axis=0)[::hop]
    # Process contiguous FFT windows in blocks with identical median context.
    step=544
    f=np.arange(w//2+1,dtype='float32')*(sr/w)
    erode=(.021+.021/(1.+(f/1760.)**2)).astype('float32')
    result=np.zeros_like(source)
    for k in range(0,len(frames),step):
        left=max(0,k-29)
        right=min(len(frames),k+step+29)
        g=frames[left:right]
        spec=fft.rfft(g*wo,workers=1)
        m=.5*(np.abs(spec[:,0])+np.abs(spec[:,1]))
        h=ndi.median_filter(m,size=(25,1))
        p=ndi.median_filter(m,size=(1,21))
        # Recover short areas on the same harmonic. The body of a note should stay.
        a=h*h
        b=p*p
        hs=ndi.uniform_filter(a/(a+.923*b+1.e-16),size=(2,2))
        tail=(h/(m+1.e-9)).clip(.0,1.3)
        mask_h=(hs*.858+.142*tail).clip(.0,1.)
        mask_h=ndi.gaussian_filter(mask_h,.53)
        slice0=slice(k-left,min(len(g),k+step-left))
        part=spec[slice0]*(mask_h[slice0])[:,None,:]
        y=fft.irfft(part,n=w,workers=1)
        y*=wo/norm
        for i in range(len(y)):
            j=(k+i)*hop
            result[j:j+w]+=y[i].T
        print('bar',round(k*hop/90000.,2),guard.report(P),flush=True)
    return result[pad:pad+n]
def prep():
    rate=48000
    t=time.perf_counter()
    guard.budget(P,10)
    x=music('A')*np.float32(.616)
    h=bands(x)
    p=x-h
    out=np.concatenate([h,p],axis=1)
    assert np.abs(np.sum(out.reshape(-1,2,2),1)-x).max()<2.e-6
    sf.write(A/'stereo-split.wav',out,48000,'FLOAT')
    for s,y in [('harmonics',h),('beats',p),('reedit',x)]:
        print(s,len(y),np.round((y**2).mean()**.5,4),np.max(abs(y)))
        sf.write(D/('bed-'+s+'.wav'),y,48000,'PCM_24')
    print('elapsed',time.perf_counter()-t)
if __name__=='__main__':prep()
