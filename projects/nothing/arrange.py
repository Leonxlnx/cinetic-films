from common import *
import numpy as np
from scipy import signal
import soundfile as sf
import json
def scan(name='fmt0'):
    """Rhythm and spectral handoff measurements on the licensed recording."""
    path=M/f'{name}-CC.mp3'
    x,sr=sf.read(path,dtype='float32')
    dur=len(x)/sr
    x=x.mean(axis=1)
    sr2=10000
    y=signal.resample_poly(x,sr2,sr)
    step=50
    frames=np.lib.stride_tricks.sliding_window_view(y,600)[::step]
    spectrum=[];amplitudes=[];curves=[]
    for i in range(0,len(frames),1024):
        z=frames[i:i+1024]
        hz=np.abs(np.fft.rfft(z*np.hanning(z.shape[1]).astype('f4'),axis=1))
        spectrum.append(hz)
        amplitudes.append((z*z).mean(axis=1))
        curves.append(np.stack([np.sqrt((hz[:,a:b]**2).sum(axis=1)) for a,b in [(0,8),(8,25),(25,65),(65,160),(160,300)]],axis=1))
    s=np.concatenate(spectrum)
    v=np.concatenate(curves)
    a=np.concatenate(amplitudes)
    t=np.arange(len(s))*step/sr2+.03
    novelty=np.sqrt((np.maximum(0,np.diff(np.sqrt(s),axis=0))**2).sum(axis=1))
    cor=signal.correlate(novelty-novelty.mean(),novelty-novelty.mean(),mode='full')[len(novelty)-1:]
    peaks=signal.find_peaks(cor)[0];peaks=peaks[(peaks>56)&(peaks<235)]
    print(name,dur,'BPM',[(round(12000/k,2),round(cor[k]/cor[0],3)) for k in sorted(peaks,key=lambda p:-cor[p])[:9]])
    f=np.linspace(91,158,1341)
    beats=np.array([abs(np.sum((novelty-novelty.mean())*np.exp(2j*np.pi*t[1:]*g/60))) for g in f])
    best=f[beats.argmax()]
    print('Dominant',best,'BPM',60/best)
    z=signal.find_peaks(novelty,distance=14,prominence=np.percentile(novelty,85)*.64)[0]
    print('first 24',[(round(t[k],3),round(novelty[k],1)) for k in z[:24]])
    print('last 18',[(round(t[k],3),round(novelty[k],1)) for k in z[-18:]])
    print('largest 16',[(round(t[k],3),round(novelty[k],1)) for k in sorted(z,key=lambda k:-novelty[k])[:16]])
    z2=np.pad(v,[(0,800-len(v)%800),(0,0)])
    for i,z3 in enumerate(z2.reshape(-1,800,5).mean(axis=1)):
        print(f'{4*i:3d}', ' '.join(f'{n:>4.1f}' for n in z3))
    np.savez_compressed(P/f'{name}-beat.npz',f=f,beats=beats,t=t,a=a,v=v,peaks=z,novelty=novelty)
if __name__=='__main__':scan()
