"""Resolve the score first, align pitch-preserving cuts to the actual recording."""
from machine import *
import numpy as np, math
from scipy import signal
from scipy.io import wavfile
import soundfile as sf
from functools import lru_cache
import pyloudnorm as pyln

SR=48000
LEN=45*SR
SHOT={
 'A':[(0.,8.466),(14.105,25.389),(47.936,59.201),(109.851,115.475),(121.103,132.119)],
 'B':[(0.,2.824),(14.105,25.389),(70.486,81.732),(92.974,104.228),(121.103,132.119)],
 'C':[(0.,8.466),(47.936,59.201),(73.297,78.923),(92.974,104.228),(121.103,132.119)],
 'D':[(0.,8.466),(14.105,25.389),(47.936,59.201),(104.228,115.471),(126.755,132.119)],
}
@lru_cache(maxsize=3)
def read(name="sounds/stellar.mp3"):
    y,rate=sf.read(name,dtype="float32",always_2d=True)
    if rate!=SR:
        y=signal.resample_poly(y,SR,rate,axis=0).astype('f')
    return y
def i(t):return int(round(t*SR))
def soft(l):
    a=np.linspace(0,1,l,dtype='f')
    return a*a*(3-2*a)
def measure_tone(y,center,d=.4):
    x=y[max(0,i(center-d)):i(center)].mean(-1)
    if not len(x):return '-'
    freqs,s=signal.periodogram(x,SR,window='hann',nfft=2**16)
    picks=signal.find_peaks(s)[0]
    ps=picks[freqs[picks]>=31]
    ps=ps[np.argsort(-s[ps])[:3]]
    notes='C C# D D# E F F# G G# A A# B'.split()
    return ','.join('%s%d'%(notes[n%12],n//12-1) for n in np.round(12*np.log2(freqs[ps]/440)+69).astype(int))
def onset(y,t):
    b=y[i(t-.1):i(t+.13)].mean(-1)
    bands=[signal.sosfilt(signal.butter(2,[f,g],btype='bandpass',fs=SR,output='sos'),b) for f,g in [(80,220),(220,3300),(3400,18500)]]
    e=np.sqrt(np.mean(np.stack(bands,1).reshape(-1,48,3)**2,axis=1))
    e=np.maximum(0,e-np.roll(e,6,axis=0))
    p=e[57:171]
    mx=(p.max(axis=0)*1000).astype(int)
    return ' '.join('%6.3f/%3d'%(t+(i-43)*.001,m) for i,m in zip(p.argmax(axis=0),mx))
def compare():
    y=read()
    ts=sorted(set(t for spans in SHOT.values() for span in spans for t in span if 0<t<131))
    print("SOURCE  before -> after   peak time low/mid/high")
    for t in ts:
        print(f'{t:07.3f} {measure_tone(y,t):13s} -> {measure_tone(y,t+.4):13s} {onset(y,t)}')
def assemble(version):
    y=read()
    raw=np.zeros((LEN,2),dtype='f')
    # Each join uses the room tone before the marked transient.
    dest=0
    src=SHOT[version]
    for j,(start,end) in enumerate(src):
        a,b=i(start),i(end)
        b=min(b,len(y),a+LEN-dest)
        print(version,round(dest/SR,4),start,end,(b-a+dest)/SR)
        before=i(.074) if j else 0
        after=i(.002) if j else 0
        if before:
            t=soft(before+after)[:,None]
            raw[dest-before:dest+after]*=np.sqrt(1.-t)
            raw[dest-before:dest+after]+=y[a-before:a+after]*np.sqrt(t)
        if b>a+after:raw[dest+after:dest+b-a]=y[a+after:b]
        dest+=b-a
        if dest>=LEN:break
        trail=i(.12)
        raw[dest:min(LEN,dest+trail)]=y[b:b+min(LEN-dest,trail)]
    raw[:128]*=soft(128)[:,None]
    raw[-i(.98):]*=soft(i(.98))[::-1,None]
    return raw
def listen(y,path,sr=24000):
    x=signal.resample_poly(y.mean(-1),sr,SR)
    sf.write(path,x,sr)
def lu(y,target=-15.3):
    return y*10.**((target-pyln.Meter(SR).integrated_loudness(y))*.05)
if __name__=="__main__":
    compare()
    for v in sys.argv[1:] or ['A','B','C']:
        heartbeat()
        y=lu(assemble(v))
        listen(y,'ref/arrangement-'+v+'.wav')
        print('peak',abs(y).max())
