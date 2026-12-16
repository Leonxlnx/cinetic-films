"""Sample-aligned phrase edits from the composer-supplied recording."""
from pathlib import Path
import math,sys, json
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
import pyloudnorm as pyln

SR=48000
N=45*SR
beat=60/123.
bar=beat*4
start=.184
phase=.0127
TAKES={
    'A':[(0,2,2.1),(6,6,-.3),(52,4,-.9),(68,4,1.3),(92,4,-.5),(102,2,1.3)],
    'B':[(0,2,2.1),(70,10,-.3),(32,4,.65),(88,4,-.5),(102,2,1.3)],
}
def pulse(count):return round((start+count*beat)*60.)
def mark(bar_index):return round((start+bar_index*bar)*SR)
def db(db):return 10.**(db*.05)
def lufs(data):return float(pyln.Meter(SR).integrated_loudness(data))

def recorded(r,t,n):
    rate=r.samplerate
    seek=round(t*rate)
    r.seek(seek)
    x=r.read(math.ceil(n*rate/SR)+16,'float32',always_2d=True)
    y=signal.resample_poly(x,SR,rate,axis=0,window=('kaiser',8.4))
    if len(y)<n:y=np.pad(y,((0,n-len(y)),(0,0)))
    return y[:n]

def splice(take):
    guard.budget(Z,10)
    r=sf.SoundFile(str(Z/'music'/'horizons-1.mp3'))
    bus=np.zeros((N,2),np.float32)
    count=0
    pre=round(.052*SR)
    post=round(.019*SR)
    nextfade=None
    for i,(source,bars,gain) in enumerate(TAKES[take]):
        p=mark(count);end=mark(count+bars)
        last=(i==len(TAKES[take])-1)
        if last:end=N-post
        n=end-p+pre+post
        raw=recorded(r,beat+phase+source*bar-pre/SR,n)
        linear=np.ones(n,np.float32)
        if i==0:linear[:pre]=np.sin(np.linspace(0,math.pi/2,pre))**2
        else:linear[:pre+post]=np.sin(np.linspace(0,math.pi/2,pre+post))**2
        if not last:linear[-pre-post:]=np.cos(np.linspace(0,math.pi/2,pre+post))**2
        else:
            tail=int(.91*SR)
            linear[-tail:]=np.cos(np.linspace(0,math.pi/2,tail))**1.72
        bus[p-pre:end+post]+=raw*(linear*db(gain))[:,None]
        count+=bars
    assert count==22
    return bus

def audition():
    print([pulse(4*i) for i in range(23)],flush=True)
    for k in TAKES:
        x=splice(k)
        loud=lufs(x)
        x*=db(-17.-loud)
        print(k,loud,np.abs(x).max(),flush=True)
        sf.write(Z/'review'/f'music-{k}.wav',x,SR,subtype='PCM_24')
if __name__=='__main__':audition()
