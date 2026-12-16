"""Normal-speed music auditions, rhythmic measurements and the licensed edit."""
from common import *
import numpy as np
import soundfile as sf
from scipy import signal
from math import *
import json

SRC=M/'fmt0-CC.mp3'
SR=48000
BAR=1.875
BARSAMPLES=90000
TICK=.46875
FRAME=800
N=SR*45

def clip(start,seconds,sr=SR,mono=False):
    with sf.SoundFile(SRC) as f:
        f.seek(max(0,round(start*f.samplerate)))
        t=f.read(round(seconds*f.samplerate),always_2d=True,dtype='float32')
        if mono:t=t.mean(1)
        return signal.resample_poly(t,sr,f.samplerate,axis=0)

def audition():
    for k,index in enumerate([[0,13,28,30,38],[46,64,78,84,108]]):
        out=[]
        for start in index:
            x=clip(start*BAR,BAR*2,16000,True); x=x*.128/(np.sqrt(np.mean(x*x))+1e-10)
            x[:120]*=np.linspace(.0,1.,120)
            x[-564:]*=np.linspace(1.,.0,564)
            print(k,start,start*BAR,sum(len(a) for a in out)/16000)
            out.extend([x,np.zeros(4720)])
        sf.write(P/f'music-{k}.wav',np.concatenate(out),16000)
def measure():
    info=np.load(P/'fmt0-beat.npz')
    t,v,peaks=info['t'],info['v'],info['peaks']
    for start in [0,8,12,16,24,28,30,38,46,54,64,74,78,80,84,92,102,108,109,110]:
        x=start*BAR
        z=peaks[(t[peaks]>=x-.042)&(t[peaks]<x+BAR-.042)]
        marks=' '.join(f'{(t[j]-x)*1e3:.0f}' for j in sorted(z,key=lambda j:-info['novelty'][j])[:5])
        print(f'{start:>3d} {x:7.3f} {marks}')
    z=peaks[np.abs(t[peaks]-np.round(t[peaks]/TICK)*TICK)<.082]
    d=(t[z]-np.round(t[z]/TICK)*TICK)*1e3
    print('offsets',np.percentile(d,[5,25,50,75,95]),len(d))
    x=clip(205.9,2.,48000,True)
    y=signal.sosfilt(signal.butter(2,4200,'high',output='sos',fs=48000),x)
    u=signal.sosfilt(signal.butter(2,170,'low',output='sos',fs=48000),x)
    for k in [x,y,u]:
        a=abs(k).reshape(-1,240).max(1)
        peak=signal.find_peaks(a,distance=11,prominence=a.max()*.08)[0]
        print('tail',[(round(205.9+.005*h,3),round(float(a[h]),3)) for h in peak[:8]])

OPTIONS={
    'paper':[(0,27),(8,46),(10,78),(21,108)],
    'pulse':[(0,0),(3,34),(9,76),(13,84),(21,108)]
}
OFFSET=.0238
def assemble(name='paper',t0=0.,t1=45.,sr=SR):
    """Source bar cuts with a 22 ms edit leading the downbeat. The final hit
    uses the recording's own decay rather than a loop or abrupt fade."""
    events=OPTIONS[name]
    duration=round((t1-t0)*sr)
    out=np.zeros((duration,2),np.float32)
    pre=.026
    fadeLength=.0216
    for i,(timeline,recording) in enumerate(events):
        begin=timeline*BAR
        end=events[i+1][0]*BAR if i+1<len(events) else 45.
        l=max(t0,begin-pre)
        r=min(t1,end+.05)
        if l>=r:continue
        x=clip(recording*BAR+OFFSET+l-begin,r-l+.003,sr)
        k0=round((l-t0)*sr)
        k1=min(duration,round((r-t0)*sr),k0+len(x))
        window=out[k0:k1]
        t=t0+np.arange(k0,k1)/sr
        g=np.clip((t-(begin-pre))/fadeLength,0.,1.)
        g=(.5-.5*np.cos(pi*g)).astype('f4')[:,None]
        if i==0:g[:]=1.
        window*=1.-g
        window+=x[:len(window)]*g
    return out
def compare():
    import pyloudnorm as pyln
    meter=pyln.Meter(24000)
    # Short isolated joins and the opening. The final mix is a separate task.
    for choice,events in OPTIONS.items():
        parts=[]
        for i,(t,r) in enumerate(events):
            start=max(0.,t*BAR-1.42)
            end=min(45.,t*BAR+2.18 if i else 5.29)
            x=assemble(choice,start,end,24000)
            x*=10**((-16.7-meter.integrated_loudness(x))/20)
            x[:60]*=np.linspace(.0,1.,60)[:,None]
            x[-524:]*=np.linspace(1.,.0,524)[:,None]
            print(choice,t,r,start,end)
            parts.extend([signal.resample_poly(x.mean(1),2,3),np.zeros(4072)])
        sf.write(P/f'compare-{choice}.wav',np.concatenate(parts),16000)

if __name__=='__main__':
    if 'compare' in sys.argv:compare()
    else:audition();measure()
