"""Short level-matched sound checks. Local source material stays here."""
from fetch import *
import numpy as np
from scipy import signal
import soundfile as sf
def extract(part):
    file,start,length=part.split(':')
    with sf.SoundFile(D/file) as f:
        sr=f.samplerate
        f.seek(int(float(start)*sr))
        samples=f.read(int(float(length)*sr),dtype='float32',always_2d=True)
    x=signal.resample_poly(samples.mean(axis=1),24000,sr)
    x*=.115/max(.0001,np.sqrt(np.mean(x*x)))
    x[:240]*=np.linspace(0,1,240)
    x[-480:]*=np.linspace(1,0,480)
    return np.r_[np.clip(x,-1,1),np.zeros(4700)]
if __name__=='__main__':
    sf.write(D/'proof/hear.wav',np.concatenate(list(map(extract,sys.argv[1:]))),24000)
