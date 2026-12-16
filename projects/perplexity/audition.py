import sys, os
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
import guard
guard.gentle()
guard.budget(p,10)
os.chdir(p)
import numpy as np,soundfile as sf
from scipy.signal import resample_poly
def extract(n):
    path='sounds/'+n+'.mp3'
    x=sf.SoundFile(path)
    duration=x.frames/x.samplerate
    print(n,x.samplerate,round(duration,3))
    def sample(t,d):
       x.seek(int(x.samplerate*t))
       w=x.read(int(d*x.samplerate),dtype='float32').mean(1)
       w=resample_poly(w,24000,x.samplerate)
       w*=.14/(np.mean(w*w)**.5+.001)
       w[:240]*=np.linspace(0,1,240)
       w[-4800:]*=np.linspace(1,0,4800)
       return w
    y=np.concatenate([sample(13,5.25),sample(duration*.43,6.25),sample(duration-5.3,5.2)])
    sf.write("ref/"+n+".wav",y,24000)
for k in sys.argv[1:]:extract(k)
