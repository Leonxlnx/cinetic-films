"""Small offline audit of candidate material. Use the shared queue."""
from project import *
import numpy as np
import soundfile as sf
from scipy import signal
import json

def attacks(file):
 x,r=sf.read(file,always_2d=True,dtype='float32')
 x=x.mean(axis=1)
 def env(z,bin_):
  q=z[:len(z)//bin_*bin_].reshape(-1,bin_)
  return np.sqrt(np.mean(q*q,axis=1))
 step=round(.003*r)
 def novelty(cut,mode):
  f=signal.butter(3,cut,btype=mode,fs=r,output='sos')
  t=signal.sosfilt(f,x)
  v=env(t,step)
  v=signal.convolve(v,[.2,.6,.2],'same')
  back=np.maximum(.0005,np.r_[np.zeros(6),v[:-6]])
  a=np.maximum(0,(v**.67-back**.67))
  delta=np.maximum(0,np.r_[0,np.diff(v)])
  q=.75*a+.25*delta
  return q/max(1e-6,np.percentile(q,99.5))
 hi=novelty(4600,'highpass')
 lo=novelty(135,'lowpass')
 mid=novelty((340,3500),'bandpass')
 score=.39*lo+.35*mid+.26*hi
 where=signal.find_peaks(score,height=.1,distance=14)[0]
 rows=[]
 for t in where:
  xms=t*step/r
  rows.append([round(xms,5),round(xms*60,2),round(score[t],3),round(lo[t],3),round(mid[t],3),round(hi[t],3)])
 return rows
if __name__=='__main__':
 result={}
 for p in [D/'scratch/musicC.wav',*sorted((D/'sounds').glob('bsb*.wav'))]:
  check()
  rows=attacks(p)
  result[p.stem]=rows
  top=sorted(rows,key=lambda row:-row[2])[:10]
  print(p.stem,' '.join(f'{r[0]:.3f}s@{r[1]}f'for r in top))
 (D/'scratch/transients.json').write_text(json.dumps(result,indent=1),'utf-8')
