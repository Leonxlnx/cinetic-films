"""Quick, equal-level, 4x4 s private music cuts. Runs once in the queue."""
from common import *
from stock import slugs
import numpy as np
import soundfile as sf
from scipy import signal
import pyloudnorm as pyln
def cut(key):
    with sf.SoundFile('sound/'+key+'.mp3') as src:
        rate=src.samplerate
        seconds=len(src)/rate
        pieces=[]
        dur=4.5
        for frac in (.039,.294,.622,.893):
            t=round(seconds*frac)
            src.seek(round(t*rate))
            part=src.read(round(dur*rate),dtype='float32')
            if part.ndim>1:part=part.mean(axis=1)
            part=signal.resample_poly(part,24000,rate)
            v=pyln.Meter(24000).integrated_loudness(part)
            # Approximate transient spacing at 10 ms hop.
            def bpm(m):
                n=len(m)//240
                env=np.log(1+.001+np.sqrt(np.mean(m[:240*n].reshape(-1,240)**2,axis=1))*40.)
                weight=np.maximum(0,np.diff(env))
                w=np.correlate(weight,weight,mode='full')[len(weight)-1:]
                best=31+np.argmax(w[31:71])
                return round(6000./best,2),round(float(w[best]/w[0]),2)
            vi=np.max(abs(part))
            part*=min(.956/max(.01,vi),10**((-18.-v)/20.))
            ramp=np.sin(np.linspace(0,np.pi/2,1120))**2
            part[:len(ramp)]*=ramp
            part[-len(ramp):]*=ramp[::-1]
            pieces.append(part)
            print(f'{key} {t:4}s, mono {v:.2f}LU, autocorrelation {bpm(part)}',flush=True)
        sf.write(f'refs/ear-{key}.wav',np.concatenate(pieces),24000)
if __name__=="__main__":
    gated()
    for key in slugs:
        cut(key)
    import runpy
    runpy.run_module('look',run_name='__main__')
