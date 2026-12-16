"""Short engineering report on individual field takes and the music transition."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
import numpy as np
import soundfile as sf
from scipy import signal
def meter(x,rate,quant=.2,threshold=.025):
    n=round(rate*quant)
    x=x[:len(x)//n*n].reshape(-1,n)
    rms=np.sqrt(np.mean(x*x,axis=1))
    peak=np.max(abs(x),axis=1)
    return 20*np.log10(1e-8+rms),20*np.log10(1e-8+peak)
def lines(y,minv=-55,maxv=-5,scale=10.):
    return ''.join(' .:-=+*#%@'[max(0,min(9,round((x-minv)/(maxv-minv)*9)))] for x in y)
def field(name):
    x,rate=sf.read(str(ROOT/'audio'/name),dtype='float32',always_2d=True)
    x=x.mean(axis=1)
    n=rate//20
    rms,pk=meter(x,rate,.1)
    d=np.diff(x,prepend=0.)
    onsets=signal.find_peaks(abs(d),distance=.4*rate)[0]
    onsets=onsets[np.argsort(-abs(d[onsets]))[:6]]
    print(name,len(x)/rate,rate,'peak',round(float(pk.max()),1),'transients',np.round(np.sort(onsets)/rate,3),flush=True)
    for k in range(min(3,len(rms)//80+1)):
        print(f'{k*8:2}',lines(rms[k*80:k*80+80],pk.max()-38,pk.max()-7),flush=True)
def score():
    x,rate=sf.read(str(ROOT/'audio'/'music-620.mp3'),dtype='float32',always_2d=True)
    x=x.mean(axis=1)
    lo=signal.sosfilt(signal.butter(4,110,fs=rate,output='sos'),x)
    step=60./132.
    print('Music half beats')
    for b in (0,16,32,48,64,80,96,112,384,400,416,432,448):
        n=round(b*step*rate+.002663*rate)
        print(f'{b:3d}',*[lines(meter(y[n:n+round(17*step*rate)],rate,step*.25)[0][:64],-29,-6) for y in [x,lo]],flush=True)
    for b in range(440,462):
        n=round((.002663+b*step)*rate)
        print(str(b),round(20*np.log10(1e-8+float(np.max(np.abs(x[n:n+round(step*rate)])))),2),round(20*np.log10(1e-8+float(np.mean(x[n:n+round(step*rate)]**2)**.5)),2),flush=True)
if __name__=='__main__':
    budget(ROOT)
    for f in ('freewheel.mp3','wheel.wav','pedal.mp3','road.wav','breath.mp3','wind.wav'):field(f)
    score()

