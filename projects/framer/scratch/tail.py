"""Compare the source recording's actual last room tail on two clean bar edits."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from score import *
def last(m,state):
    y=decode(D/'resonance.mp3',FIRST+m.start,m.length+.01)[:m.n]
    t=m.times
    if state=='A':
        z=y

    elif state=='B':
        # The last snare from the recording occupies the last snare in our current cut.
        rel=t-40.218
        fade=sined((rel+.137)/.326)
        cut=decode(D/'resonance.mp3',FIRST+72.+m.start,m.length+.01)[:m.n]
        z=y*(1.-fade[:,None])+cut*fade[:,None]
    elif state=='C':
        # The same tail, held for an extra 1.2s. Centred as the corner lets go.
        rel=t-39.983
        fade=sined((rel+.116)/.246)
        cut=decode(D/'resonance.mp3',FIRST+73.2+m.start,m.length+.01)[:m.n]
        z=y*(1.-fade[:,None])+cut*fade[:,None]
    elif state=='D':
        # The peel begins on the final stroke.
        rel=t-37.675
        fade=sined((rel+.116)/.246)
        cut=decode(D/'resonance.mp3',FIRST+74.4+m.start,m.length+.01)[:m.n]
        z=y*(1.-fade[:,None])+cut*fade[:,None]
    gain=np.interp(t,[34.9,35.81,37.147,37.69,38.4,39.44,40.11,40.731,41.53,42.083,42.37,42.79,43.2],
                     [-2.,-1.6,-1.34,-2.14,-1.96,-2.15,-3.,-2.37,-2.4,-3.3,-4.76,-12.,-37.] if state=='A' else
                     [-2.,-1.6,-1.34,-2.14,-1.96,-2.15,-2.5,-1.48,-1.2,-1.15,-1.2,-1.21,-1.3])
    return z*db(gain)[:,None]
def demo(state):
    m=Mix(4.975,38.225)
    add=m.place
    m.place=lambda t,*args,**kwargs:add(t,*args,**kwargs) if t>=37.55 else None
    m.gather()
    y=(last(m,state)+m.fx)*db(-.526)
    y*=envelope(len(y),.03,.185)
    peak=ndimage.maximum_filter1d(np.max(np.abs(y),axis=1),size=at(.017),mode='nearest')
    amp=np.minimum(1.,.751/(peak+1.e-6))
    smooth=ndimage.uniform_filter1d(amp,size=at(.009))
    y*=smooth[:,None]
    sf.write(S/('tail-'+state+'.wav'),y,RATE,subtype='PCM_24')
if __name__=='__main__':demo(sys.argv[1])
