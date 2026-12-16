"""Read the bar and accent structure of the two proposed sync cues."""
from device import *
import soundfile as sf
from scipy import signal,ndimage
def scan(name):
    with sf.SoundFile(SRC/(name+'.mp3')) as f:
        rate=f.samplerate
        x=f.read(dtype='float32').mean(1)
    print(name,len(x)/rate,rate)
    raw=signal.resample_poly(x,1,4)
    del x
    rate=rate/4
    offset=round(rate/100)
    size=512
    st=np.lib.stride_tricks.sliding_window_view(raw,size)[::offset]
    mag=abs(np.fft.rfft(st*np.hanning(size).astype('f4'),axis=1))
    delta=np.maximum(0,np.diff(np.log1p(mag),axis=0,prepend=0.))
    rise=delta.mean(1)
    t=(np.arange(len(rise))*offset+size/2)/rate
    kernel=signal.correlate(rise-rise.mean(),rise-rise.mean(),method='fft')
    mid=len(rise)-1
    norm=kernel[mid:]/kernel[mid]
    loc=signal.find_peaks(norm[:210],distance=8)[0]
    loc=[i for i in loc if i>=24]
    print('lags',sorted([(round(float(norm[k]),3),round(60*rate/(offset*k),2),int(k)) for k in loc],reverse=True)[:8])
    bass=mag[:,1:6].sum(1)
    mids=mag[:,6:54].sum(1)
    high=mag[:,54:].sum(1)
    use=np.c_[t,bass,mids,high,rise]
    np.save(TEX/(name+'.npy'),use.astype('f4'))
    for i in range(0,int(t[-1]),8):
        seg=use[(t>=i)&(t<i+8)]
        lev=np.sqrt(np.mean(seg[:,1:]**2,axis=0))
        peaks=signal.find_peaks(seg[:,-1],distance=17)[0]
        accents=seg[peaks[np.argsort(-seg[peaks,-1])[:6]],0]
        print(i,tuple(round(float(x),1) for x in lev[:3]),' '.join('%.2f'%x for x in np.sort(accents)))
    print('last 4s bass',np.round([s[1] for s in use[-400::25]],1))
if __name__=='__main__':
    for name in ['Wallpaper','Machina']:
        budget(ROOT)
        scan(name)
