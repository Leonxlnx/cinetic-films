"""Short mono rehearsal at matched perceived level, never part of export."""
import sys,os,base64,io
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
import guard
guard.gentle()
guard.budget(D,10)
import soundfile as sf
import numpy as np
import pyloudnorm as py
from scipy.signal import resample_poly
def cut(file,start,n):
 with sf.SoundFile(file) as s:
  rate=s.samplerate
  ix=round(start*rate);s.seek(ix if ix>=0 else max(0,len(s)+ix))
  x=s.read(round(n*rate),always_2d=True,dtype='float32').mean(1)
 g=np.gcd(rate,24000);x=resample_poly(x,24000//g,rate//g)
 meter=py.Meter(24000)
 x*=10**((-18-meter.integrated_loudness(x))/20)
 x[:120]*=np.linspace(0,1,120);x[-250:]*=np.linspace(1,0,250)
 return x
for i in sys.argv[1:]:
 f=D/f'option-{i}.mp3'
 x=np.concatenate([cut(f,t,n) for t,n in [(0,3.8),(26,4.0),(68,4.3),(-5,5)]])
 dst=io.BytesIO()
 sf.write(dst,x,24000,format='MP3',compression_level=.58)
 print(i,round(sf.info(f).duration,4),base64.b64encode(dst.getvalue()).decode(),flush=True)
