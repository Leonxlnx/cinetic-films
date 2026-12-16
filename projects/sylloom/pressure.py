"""Motion sources taken from the actual premaster.
The live bar has three independent drive curves. Both its sounding and its
silent appearance read the same curves. None are generated metronome pulses.
"""
from meter import *
from timing import *
from scipy.ndimage import gaussian_filter1d

RANGES=[(32,170),(240,1680),(1700,6900),(7100,14200)]

def read(c,a,b):
    with sf.SoundFile(C/c) as f:
        assert f.samplerate==R
        f.seek(a*SPF)
        x=f.read((b-a)*SPF,dtype='float32')
        return x.mean(1)

def measure():
    guard.budget(P,10)
    path=C/'pressure.npz'
    a,b=f(72)-12,f(76)+11
    x=read('music.wav',a,b)
    # The uncut recording at the very same source sample. Use the ratio to
    # measure color lost to the high pass independently of playing dynamics.
    first=source_index(62)+a*SPF-sm(72)
    y=source('designed')[first:first+len(x)].mean(1)
    losses=[]
    for lo,hi in RANGES:
        q=energy(band(x,[lo,hi]),SPF)
        ref=energy(band(y,[lo,hi]),SPF)
        amt=gaussian_filter1d(q,3)/np.maximum(.00001,gaussian_filter1d(ref,3))
        base=np.median(amt[:10])
        level=np.clip(amt/base,0,1)
        level=np.minimum.accumulate(np.r_[1.,np.ones(11),level[12:]])
        level[-11:]=0
        losses.append(gaussian_filter1d(level,1.7))
    print('Low to high residual. Before vs after the actual source edit.')
    for j in np.arange(72,76.1,.25):
        print(f(j),*(round(z[f(j)-a],2)for z in losses))
    begin=f(80)-15
    end=f(84)+14
    x=read('program.wav',begin,end)
    live=[]
    for lo,hi in RANGES:
        level=energy(band(x,[lo,hi]),SPF)
        level=gaussian_filter1d(level,1.5)
        level/=max(.001,np.max(level))
        live.append(level)
    print('Live bar available for the instrument')
    for j in np.arange(80,84.1,.25):
        print(f(j),*(round(float(z[f(j)-begin]),2)for z in live))
    np.savez(path,
        residual=np.array(losses,np.float32),residual_start=a,
        live=np.array(live,np.float32),live_start=begin)

@lru_cache(maxsize=1)
def projection():
    p=C/'pressure.npz'
    if not p.exists():raise RuntimeError('Run pressure.py after preparing the sound master')
    with np.load(p) as data:
        return {key:data[key] for key in data.files}

def at_frame(name,t):
    table=projection()
    values=table[name]
    x=float(np.clip(t-int(table[name+'_start']),0,values.shape[1]-1))
    i=int(x);j=min(i+1,values.shape[1]-1)
    return tuple(float(q)for q in values[:,i]+(values[:,j]-values[:,i])*(x-i))
def loss(t):return at_frame('residual',t)
def play(t):return at_frame('live',t)
if __name__=='__main__':measure()
