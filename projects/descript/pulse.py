"""Hear material at similar levels and find real pulse candidates before editing."""
from pathlib import Path
import sys
ROOT=Path(__file__).parent.resolve()
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import soundfile as sf
from scipy import signal
import numpy as np
import json

S=ROOT/'sources'
R=ROOT/'research'
names='funk-trunk soul-sync new-starts-beat ease-back'.split()
def rms(x):return np.sqrt(np.mean(x*x)+1e-14)
def db(x):return 20*np.log10(1e-8+x)

def pulse(slug):
    guard.budget(ROOT,10)
    pcm,sr=sf.read(S/(slug+'.mp3'),dtype='float32')
    mono=pcm.mean(axis=1)
    rate=12000
    y=signal.resample_poly(mono,rate,sr)
    # Onset strength with logarithmic compression, hop length 5 ms
    x=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y,384)[::60] * np.hanning(384).astype('f'),axis=1))
    e=np.log1p(x*4)
    d=np.diff(e,axis=0).clip(min=0)
    attacks=d[:,2:].mean(axis=1)
    low=d[:,:5].mean(axis=1)
    flux=attacks/rms(attacks)+.45*low/rms(low)
    peaks=signal.find_peaks(flux,distance=14,prominence=.4)[0]
    corr=signal.fftconvolve(flux-flux.mean(),flux[::-1]-flux.mean())[len(flux)-1:]
    corr=corr[:2200]/corr[0]
    tempos=np.arange(74,154,.01)
    score=np.zeros_like(tempos)
    for k in (1,2,4,8,12):score+=np.interp(k*(12000/tempos),np.arange(len(corr)),corr)
    p=signal.find_peaks(score,distance=240)[0]
    fit=p[np.argsort(score[p])[::-1][:6]]
    preferred=round(float(tempos[fit[0]]),2)
    print(slug,'d',round(len(y)/rate,3),'bpm',[(round(float(tempos[j]),2),round(float(score[j]),2)) for j in fit])
    print('first strong',','.join(str(round(.012+v*.005,3)) for v in peaks[:32][flux[peaks[:32]]>np.percentile(flux,94)]))
    flat=y[:len(y)//rate*rate].reshape(-1,rate)
    levels=db(np.sqrt(np.mean(flat*flat,axis=1)))
    print('sec 0 mean',round(float(np.median(levels)),1),'deepest 1s',np.argsort(levels[5:-8])[:7]+5,'out',levels[-12:].round().astype(int),flush=True)
    data={'slug':slug,'seconds':len(y)/rate,'bpm':preferred,'peaks':[[round(.012+v*.005,3),float(flux[v]),float(low[v])] for v in peaks],'levels':levels.tolist()}
    (R/(slug+'.json')).write_text(json.dumps(data))
    # Three excerpts include a late phrase and ending at matched monitoring level
    z=np.concatenate((y[int(rate*7):int(rate*11)],y[int(rate*45):int(rate*50)],y[-6*rate:]))
    return .115*z/rms(z)

if __name__=='__main__':
    all=[]
    for name in (sys.argv[1:] or names):
        clip=pulse(name)
        all +=[clip,np.zeros(3000)]
    sf.write(R/'test.wav',np.concatenate(all).clip(-1,1),12000,subtype='PCM_16')

