"""Measured 142 bpm edit, with separate handles for testing sections on the same downbeat."""
from common import *
import numpy as np,soundfile as sf
from scipy import signal
from math import *
SR=48000
CYCLE=1.6900
BEAT=CYCLE/4.
LEAD=.105
SOURCE_HEAD=.0375
LENGTH=45
def frame(beat):return round((LEAD+beat*BEAT)*60)
def sample(t):return int(round(t*SR))
def bar(n):return LEAD+n*CYCLE
# destination bar, source bar
ROUTES={
 'dry':((0,12),(4,29),(7,166),(10,130),(13,94),(16,124),(20,128),(24,168)),
 'scratch':((0,44),(4,12),(7,134),(12,166),(14,103),(16,124),(20,164),(24,91)),
 'jump':((0,12),(4,29),(7,166),(10,130),(13,94),(16,124),(20,128),(24,168)),
}
def sine(x):return np.sin(np.clip(x,0.,1.)*np.pi/2.)
def backtrack(src,head,count):
    k=int(round(head*src.samplerate))
    if k<0:raise ValueError(head)
    src.seek(k)
    take=src.read(int(ceil(count/SR*src.samplerate))+96,dtype='float32')
    if take.ndim<2:take=np.repeat(take[:,None],2,axis=1)
    if src.samplerate!=SR:take=signal.resample_poly(take,SR,src.samplerate,axis=0)
    if len(take)<count:
        take=np.pad(take,((0,count-len(take)),(0,0)))
    return take[:count]
def gain(x):return 10**(x/20.)
def assemble(key='dry'):
    out=np.zeros((SR*45,2),np.float32)
    rows=ROUTES[key]
    with sf.SoundFile('sound/all-out-1.mp3') as src:
        for i,(start,raw) in enumerate(rows):
            next=rows[i+1][0] if i+1<len(rows) else 25
            low=sample(bar(start)-.035) if i else 0
            high=sample(bar(next)-.005)
            head=SOURCE_HEAD+raw*CYCLE+low/SR-bar(start)
            take=backtrack(src,head,high-low)
            length=sample(.030)
            if i:
                take[:length]*=sine(np.linspace(0.,1.,length))[:,None]
            else:take[:sample(.082)]*=sine(np.linspace(0.,1.,sample(.082)))[:,None]
            take[-length:]*=sine(np.linspace(1.,0.,length))[:,None]
            out[low:high]+=take
        # A short closing musical hit extends into a new room of its own.
        start=sample(bar(25)-.035)
        final=backtrack(src,128*CYCLE+SOURCE_HEAD-.035,sample(.345))
        final[:sample(.030)]*=sine(np.linspace(0.,1.,sample(.030)))[:,None]
        final[-sample(.16):]*=sine(np.linspace(1.,0.,sample(.16)))[:,None]**2
        out[start:start+len(final)]+=final
        rng=np.random.default_rng(133)
        n=len(out)-start
        ts=np.arange(n)/SR
        for chan in range(2):
            ir=rng.normal(size=n)
            ir=signal.sosfilt(signal.butter(2,[290,7500],fs=SR,output='sos',btype='bandpass'),ir)
            ir*=np.clip((ts-.023)*23,0,1)*np.exp(-2.*ts)
            ir*=.6/np.linalg.norm(ir)
            out[start:,chan]+=signal.fftconvolve(final[:,chan],ir)[:n]
    return out
def mini(x,name):
    v=signal.resample_poly(x.mean(axis=1),1,2)
    v=v*.93/max(np.max(abs(v)),.1)
    sf.write(f'refs/{name}.wav',v,24000)
def audition():
    gated()
    for key in ('dry','scratch'):
        m=assemble(key)
        for i in range(3):mini(m[i*SR*15:(i+1)*SR*15],'track-'+key+str(i))
    print(pulse())
if __name__=="__main__":
    if 'sound' in sys.argv:audition()
    else:print([(f,frame(f)) for f in range(101) if f%2==0])
