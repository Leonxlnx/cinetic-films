"""Beat-aligned reads at 48 kHz from the licensed song, with absolute phase.

Never read source sample frames by scene duration sums. All rounded values are
absolute at both clocks so that the overlap regions agree exactly.
"""
from record_map import *
from dataclasses import dataclass
import fractions
import functools
import scipy.ndimage as ndi

N=45*R
TICKS=96
TEMPO=128.
F=R//60
assert N==PULSE*TICKS and F==800
SONG=AUDIO/(TRACK+'.mp3')
NATIVE=int(sf.info(SONG).samplerate)
RATIO=fractions.Fraction(R,NATIVE)
SEED=round(ZERO*R)
# Most high-frequency drum transients sit 11–12 ms after the .250 nominal
# downbeat. Begin just before them to leave a few ms for the initial ramp.
START_LEAD=round(-.007*R)

def gain(level):
    return np.power(10.,np.asarray(level)/20.)

def mark(quarter):
    return round(PULSE*quarter)
def source_at(bar):
    return SEED+round(UNIT*bar)-START_LEAD

def read_audio(filestart,n):
    """Output-domain offset, padded outside the original tune."""
    a,b=RATIO.numerator,RATIO.denominator
    prefix=(math.floor(filestart/a)-4)*b
    suffix=(math.ceil((filestart+n)/a)+4)*b
    begin=max(0,prefix)
    total=sf.info(SONG).frames
    result=np.zeros((suffix-prefix,2),'float32')
    if suffix>0 and begin<total:
        y,sr=sf.read(SONG,start=begin,frames=min(total,suffix)-begin,dtype='float32')
        assert sr==NATIVE
        i=begin-prefix
        result[i:i+len(y)]=y
    z=signal.resample_poly(result,a,b,axis=0,window=('kaiser',8.4))
    delta=filestart-prefix//b*a
    return np.ascontiguousarray(z[delta:delta+n])

def readonly_test():
    pair=read_audio(1199001,def_len:=8902)
    tail=read_audio(1199001+878,def_len-878)
    assert np.max(np.abs(pair[878:]-tail))<3.e-6
    print('Sample locks at arbitrary source clock.')

def crossing_peaks():
    ref=None
    for bar in (32,44,48,52,68,80,84,92,96,98,112,128,156,160):
        point=SEED+bar*UNIT
        window=read_audio(point-7200,14400)
        mono=window.mean(axis=1)
        low=signal.sosfilt(signal.butter(4,150,fs=R,btype='lowpass',output='sos'),mono)
        high=signal.sosfilt(signal.butter(2,4500,fs=R,btype='highpass',output='sos'),mono)
        def rms(x):return np.sqrt((x.reshape(-1,48)**2).mean(axis=1))
        lo=rms(low)
        hi=rms(high)
        d=np.diff(hi)
        p0=138+np.argmax(d[138:170])+1
        dl=np.diff(lo)
        p1=144+np.argmax(dl[144:190])+1
        if ref is None:ref=mono[7200:10080]
        co=signal.correlate(mono,ref,mode='valid')
        diff=int(np.argmax(co))-7200
        print(bar,'dB0',round(energy(mono[6720:7200]),1),
              'dbAfter',round(energy(mono[7200:7680]),1),
              'hi',p0-150,'low',p1-150,'kick Lag',diff,'corr',round(float(co.max()/np.dot(ref,ref)),2))
if __name__=='__main__':
    guard.budget(P,10)
    readonly_test()
    crossing_peaks()
