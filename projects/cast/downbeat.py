"""Resolve the score's native sample phase and examine potential musical edit points."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()

from audition import AUDIO, REF, read
import numpy as np
from scipy import fft,signal
import json

SR = 48000
FRAME = 800
BEAT = 60/178
BAR = BEAT*4
BEAT_SAMPLES = BEAT*SR


def landmarks(x):
    """Spectral flux in three bands plus waveform slope, ahead of the first metre."""
    guard.budget(ROOT,10)
    windows = np.lib.stride_tricks.sliding_window_view(x,768)[::48]
    win = np.hanning(768).astype(np.float32)
    bins = []
    carry = np.zeros((1,385),np.float32)
    for k in range(0,len(windows),512):
        seq = windows[k:k+512]
        st = np.log1p(np.abs(fft.rfft(seq*win,workers=1))**2)
        d = np.maximum(0,np.diff(st,prepend=carry,axis=0))
        slope = (np.diff(seq[:,300:470],axis=1)**2).mean(axis=1)**.5
        bins.append(np.array([d[:,0:4].mean(1),d[:,4:40].mean(1),d[:,40:215].mean(1),slope]))
        carry = st[-1:]
    return np.concatenate(bins,axis=1)


def inspect():
    src=read(AUDIO/"master-key.mp3",SR)
    fast = "--fast" in sys.argv
    if fast:
        # The full source phase was already measured at +0.038 s. Keep only the
        # millisecond amplitude change when recovering a local bar table.
        ms = src[:len(src)//48*48].reshape((-1,48))
        power = np.mean(ms*ms,1)**.5
        flux = np.maximum(0,power-np.roll(power,3))
        slope = (np.mean(np.diff(ms,axis=1)**2,axis=1))**.5
        attack = np.array([flux[7:],flux[7:],np.maximum(0,slope-np.roll(slope,3))[7:],slope[7:]])
    else:
        attack=landmarks(src)
    first=[]
    for threshold in (.0001,.001,.005,.01,.025,.05,.1,.2):
        sample=int(np.nonzero(np.abs(src)>threshold)[0][0])
        first.append([threshold,sample,round(sample/SR,6)])
    print("first",first)
    t = np.arange(attack.shape[-1])/1000+.008
    q=attack/(np.percentile(attack,98,axis=1)[:,None]+.0001)
    phases=np.linspace(-.08,.12,201)
    y=(q[:-1]*np.array([.6,.6,1])[:,None]).sum(0)
    y+=np.maximum(0,q[-1] - np.roll(q[-1],5))*.65
    y=np.clip(y,0,10)
    best=[]
    for block in (1,2,4,8):
        positions=np.arange(block-1,600,block)*BEAT
        f=np.arange(len(y))/1000+.008
        v=np.interp((positions[None,:]+phases[:,None]).ravel(),f,y).reshape(len(phases),len(positions))
        best.append(round(phases[v.sum(1).argmax()],6))
    print("strongest mean accents (offset s)",best)
    phi=.038 if fast else best[0]
    table=[]
    for i in range(154):
        sec=i*BAR+phi
        imin=max(0,int((sec-.06)*1000)-8)
        imax=int((sec+.075)*1000)-8
        j=np.argmax(y[imin:imax])+imin
        a=int(sec*SR)
        b=int((sec+BAR)*SR)
        samples=src[max(0,a):b]
        if len(samples)<8192:
            continue
        spec=np.abs(fft.rfft(samples*np.hanning(len(samples)).astype(np.float32),n=65536))**2
        peaks=signal.find_peaks(spec,distance=11)[0]
        peaks=peaks[(peaks>=50)&(peaks<750)]
        p=peaks[np.argsort(-spec[peaks])][:3]
        hz=np.round(p*SR/65536,2)
        rms=20*np.log10(1e-8+np.mean(samples*samples)**.5)
        strength=[]
        for k in range(8):
            i0=int((sec+BEAT*.5*k)*1000)-20
            if i0<0:
                i0=0
            strength.append(float(np.max(y[i0:i0+28],initial=0)))
        table.append([i,round(sec,5),round(float((t[j]-sec)*1000),1),round(float(y[j]),2),round(float(rms),1),hz.tolist(),np.round(strength,1).tolist()])
    (REF/'downbeat.json').write_text(json.dumps(dict(bpm=178,phase=best,used=phi,fast=fast,first=first,bar=table),indent=1,default=float),"utf8")
    print("saved",len(table),"bar fingerprints",flush=True)


if __name__=="__main__":
    inspect()
