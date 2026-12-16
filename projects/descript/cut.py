"""The footage, transcript, caption and sound read one physical edit list.

Every cut point is an original picture boundary (800 stereo sample frames).
The fields in a Clip identify a take, not a resynthesized utterance.
"""
from common import *
from dataclasses import dataclass
import soundfile as sf

@dataclass(frozen=True)
class Clip:
    word:str
    a:int
    b:int
    lights:int
    attack:int   # measured pronounced syllable head, in source samples
    @property
    def n(self):return self.b-self.a

TAKES={
    'start':Clip('A one,',0,42,1,3770),
    'next': Clip('a two,',42,82,2,34320),
    'a':    Clip('a',82,86,1,66000),
    'one':  Clip('one',86,106,1,68800),
    'two':  Clip('two',106,120,2,85712),
    'three':Clip('three',120,142,3,98100),
    'four': Clip('four',142,169,4,114220),
}
FULL=tuple(TAKES)
TRIM=FULL[:-1]
UP=('one','two','three')
MID=('three','one','two')
DOWN=('three','two','one')

RAW_PLAY=438
UP_PLAY=1913
DOWN_PLAY=2057
FINAL_HIT=2124
BRAND=2556
END_LOCK=2584

def duration(order):return sum(TAKES[k].n for k in order)
def cuts(order):
    start=0
    for item in order:
        clip=TAKES[item]
        yield item,start,start+clip.n
        start+=clip.n
def locate(order,f):
    f=min(max(f,0),duration(order)-.0001)
    for k,l,r in cuts(order):
        if l<=f<r:return k,f-l+TAKES[k].a
    raise ValueError(f)

def soft(x,n0=80,n1=130):
    y=x.copy()
    if n0:
        t=np.linspace(0,1,min(n0,len(y)),endpoint=False,dtype='f')
        y[:len(t)]*=np.sin(t*np.pi*.5)**2
    if n1:
        t=np.linspace(1,0,min(n1,len(y)),endpoint=True,dtype='f')
        y[-len(t):]*=np.sin(t*np.pi*.5)**2
    return y

@lru_cache(maxsize=1)
def source():
    from scipy import signal
    sample,sr=sf.read(SOURCE/'count.mp3',dtype='float32')
    assert sr==44100 and sample.ndim==2
    mono=signal.resample_poly(sample.mean(axis=1),160,147)
    # A gentle rumble cut and gain rides only. These belong to our source video.
    sos=signal.butter(2,76,'highpass',fs=SR,output='sos')
    v=signal.sosfiltfilt(sos,mono).astype('f')
    dbs=np.interp(np.arange(len(v))/SR,[0,.36,.66,1.05,1.40,1.55,1.95,2.38,2.48,2.74],[ -5,-5,-.4,-.4,3.8,3.8,4,6.6,6.3,6.3 ])
    out=np.zeros(duration(FULL)*SPF,dtype='f')
    out[:len(v)]=soft(v*gain(dbs),96,370)
    return out

@lru_cache(maxsize=32)
def piece(order):
    """Use exactly the same samples wherever the same phrase is played."""
    x=source()
    sections=[]
    for k,a,b in cuts(order):
        ra,rb=TAKES[k].a,TAKES[k].b
        if sections and sections[-1][1]==ra:sections[-1]=(sections[-1][0],rb)
        else:sections.append((ra,rb))
    return np.concatenate([soft(x[a*SPF:b*SPF],2440 if a==120 else 138,245) for a,b in sections])

def records():
    rows=[]
    for onset,order in ((RAW_PLAY,FULL),(UP_PLAY,UP),(DOWN_PLAY,DOWN)):
        for k,a,b in cuts(order):
            clip=TAKES[k]
            rows.append(dict(frame=onset+a,word=k,order=list(order),
                             lights=clip.lights,end_exclusive=onset+b,
                             in_sample=clip.a*SPF,out_sample=clip.b*SPF,
                             mix_in=(onset+a)*SPF,mix_out=(onset+b)*SPF,
                             attack_mix=(onset+a-clip.a)*SPF+clip.attack))
    return rows

if __name__=='__main__':
    print(stamp(),[(k,duration(k)) for k in [FULL,TRIM,UP,DOWN]])
    x=source()
    for k in ('one','two','three','four'):
        c=TAKES[k]
        print(k,c.a,c.b,'rms',round(db(rms(piece((k,)))),1),'start',db(np.abs(x[c.a*SPF:c.a*SPF+3200].reshape(-1,160)).max(axis=1)).astype(int))
    z=np.zeros(SR//4)
    check=[part for take in [FULL,UP,DOWN,('three',),('two',),('one',)] for part in (piece(take),z)]
    sf.write(RESEARCH/'voice-test.wav',np.concatenate(check),SR)
    dump(RESEARCH/'edl.json',records())

