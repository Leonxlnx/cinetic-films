from common import *
import subprocess as sp
from scipy.io.wavfile import write
from scipy import signal
def decode():
 f=private/'too-fly.mp3'
 return np.frombuffer(sp.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(f),'-ac','2','-ar','48000','-f','f32le','-']),np.float32).reshape(-1,2)
def excerpt(name,y):
 y=signal.resample_poly(y.mean(1),1,3)
 write(str(proof/(name+'.wav')),16000,np.int16(np.clip(y,-1,1)*32766))
if __name__=='__main__':
 guard.budget(proj)
 y=decode()
 print(y.shape)
 for i,b in enumerate([0,5,11,15,20,27,34,40,47,54,60,65]):
  excerpt(f'phrase{i}',y[b*128000:b*128000+5*128000])
 print('bar  sec   low   bass   gtr  lead  crisp     response before/after')
 levels=[]
 gran=800
 p=y.mean(axis=1).reshape(-1,800)
 spect=np.abs(np.fft.rfft(p*np.hanning(800),axis=1))
 for f in range(70):
  m=spect[f*160:(f+1)*160]
  band=[round(np.sqrt(np.average(m[:,a:b]**2))*10,1) for a,b in [(0,2),(2,5),(5,14),(14,32),(32,96),(96,270)]]
  levels.append(band)
  d=m[1:,1:]-m[:-1,1:]
  flux=np.maximum(d,0.).mean(1)
  t=int(np.argmax(flux))
  print(f'{f:2}',f'{f*8/3:6.2f}',*(f'{x:6.1f}' for x in band), f'+{t:03d}')
 np.save(private/'bars.npy',np.array(levels))

