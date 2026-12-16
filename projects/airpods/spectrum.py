"""Log-frequency, stereo music field used both as light and as actual geometry.
Automatic per-band calibration is locked to the uninterrupted musical phrase.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
from scipy import fft,ndimage
import numpy as np
B=60./117.

def spectrum(x,sample_rate=48000,frames_per_second=60,channels=48):
    hop=sample_rate//frames_per_second
    count=len(x)//hop
    bands=np.geomspace(36.,11400.,channels)
    result=np.zeros((count,channels,2),'f4')
    for mask,n in ((bands<350.,4096), (bands>=350.,1536)):
        freq=np.fft.rfftfreq(n,1./sample_rate)
        d=(np.log2(np.maximum(freq[:,None],1.))-np.log2(bands[None,mask]))
        w=np.exp(-.5*(d/.136)**2)
        w=(w/np.maximum(w.sum(0),.0001)).astype('f4')
        sig=np.pad(x,((n//2,n//2),(0,0)))
        blackman=np.blackman(n).astype('f4')
        stride=np.lib.stride_tricks.sliding_window_view(sig,n,axis=0)[::hop]
        for j in range(0,count,80):
            budget(HERE)
            k=min(count,j+80)
            spec=np.abs(fft.rfft(stride[j:k]*blackman,axis=-1,workers=1))**2
            result[j:k,mask,:]=np.transpose(spec@w,(0,2,1))
    db=10.*np.log10(1.e-12+result)
    ref=db[round(B*32.*frames_per_second):round(B*75.*frames_per_second)]
    low,high=np.percentile(ref,[11.,97.],axis=0)
    z=(db-low+.7)/(high-low+1.4)
    z=ndimage.gaussian_filter(np.clip(z,.0,1.12),(2.15,.85,0.),mode='nearest')
    return np.ascontiguousarray(z,dtype='f4')

if __name__=='__main__':
    import soundfile as sf
    x,sr=sf.read(HERE/'monitor.wav',dtype='float32')
    field=spectrum(x,sr)
    # This diagnostic includes every sound effect. The production arrays
    # are derived solely from the uninterrupted music stem inside mix.py.
    np.save(HERE/'monitor-bands.npy',field)
    print(field.shape)
    # Summarize the extinguishing street, attack of the image, and tail.
    for a,b in [(0,2.),(7.,9.),(9.8,10.2),(10.2,10.37),(10.37,10.74),(10.74,11.38),(11.38,11.72),(11.72,12.12),(12.12,12.32),(12.32,12.88),(13.,15.),(15.75,16.33),(16.4,16.66),(17.,21.),(34.,38.),(40.2,41.1),(41.1,42.),(42.,43.),(43.,44.1)]:
        q=x[round(a*sr):round(b*sr)]
        print(f'{a:.2f}–{b:.2f}  RMS {10.*np.log10((q*q).mean()+1.e-12):.1f} dBFS  PK {20.*np.log10(abs(q).max()+1.e-12):.1f}')
