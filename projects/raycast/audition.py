"""Choose level-matched music audition offsets without copying trial takes.

These are short private listening cues for the same scored exchange. Alternate
songs are auditioned in isolation and are not used in the film or its files.
"""
from project import *
import numpy as np
import soundfile as sf

SOURCE={
    'robot':('sounds/fsm-team-escp-funky-robot-dance.mp3',25.9),
    'mighty':('sounds/fsm-team-mighty-funky.mp3',18.9),
    'wefto':('scratch/musicC.wav',23)
}
def onset(source,nominal):
    # Seek the strongest accent near the first nose tap. Use only a 1.5 s
    # window of each trial. High clicks and voiced lows have equal votes.
    from numpy.lib.stride_tricks import sliding_window_view
    with sf.SoundFile(D/source)as inp:
        start=round((nominal-.75)*inp.samplerate)
        inp.seek(start)
        x=inp.read(round(1.5*inp.samplerate),always_2d=True,dtype='float32').mean(1)
        n=512
        frames=sliding_window_view(x,n)[::96]
        p=np.abs(np.fft.rfft(frames*np.hanning(n),axis=1))
        f=np.fft.rfftfreq(n,1/inp.samplerate)
        score=0
        for lo,hi in ((70,320),(320,2400),(2400,9200)):
            w=p[:,(f>=lo)&(f<hi)]
            flux=np.maximum(0,(w[2:]-w[:-2])).mean(1)
            score+=flux/(np.percentile(flux,98)+.0001)
        t=(start+96*(np.arange(len(score))+1)+n/2)/inp.samplerate
        score*=np.exp(-.6*((t-nominal)/.6)**2)
        return float(t[np.argmax(score)])
def excerpt(name):
    source,nominal=SOURCE[name]
    when=onset(source,nominal)
    start=when-.9 if name!='wefto' else 1326/60
    return dict(name=name,file=source,start=round(start,5),seconds=5.8,
                first_hit=round(when,5),expected_frame=round(1326+60*(when-start),2))
def print_offsets():
    for k in SOURCE:print(excerpt(k))
if __name__=='__main__':print_offsets()
