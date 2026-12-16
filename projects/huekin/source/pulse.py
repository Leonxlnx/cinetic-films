"""Inspect the master bass, transient grid and ending without rendering media."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
import guard
guard.gentle();guard.budget(D,10)
import soundfile as sf
import numpy as np
x,sr=sf.read(D/'option-1.mp3',dtype='float32')
s=200
y=x.mean(-1)
e=np.maximum(np.abs(y),np.abs(y-np.roll(y,1))*3)
idx=np.arange(0,len(e),sr/s).astype(int)
r=np.maximum.reduceat(e,idx)
r=np.maximum(0,r-np.roll(r,2)-.005)
r[:3]=0
bpm=np.arange(80,161,.05)
def candidates(x):
 ph=np.fft.rfft(x,60*s*20)
 p=np.abs(ph[np.round(bpm*20).astype(int)])
 i=np.argsort(p)[-18:][::-1]
 return [(round(float(bpm[j]),2),round(float(p[j]),1)) for j in i]
print('rate',sr,len(x),len(x)/sr,'bpm',candidates(r))
for pos in [0,20,50,80,110,134]:
 a=r[s*pos:s*(pos+10)]
 I=np.argsort(a)[-19:]
 print(pos,'peaks',np.sort(I)/s+pos)
if len(sys.argv)>1:
 pulse=60/float(sys.argv[1])
 for j in range(0,int(len(x)/sr/pulse),4):
  seg=y[round(j*pulse*sr):round((j+4)*pulse*sr)]
  e=seg[:len(seg)//16*16].reshape(16,-1);q=np.sqrt(np.mean(e**2,axis=1))
  b=np.fft.rfft(seg[::8][:8192]*np.hanning(min(8192,len(seg[::8]))))
  freq=np.argmax(np.abs(b)[40:300])+40
  print('%3d %6.2f %+5.1f dB %3.0f Hz '%(j,j*pulse,20*np.log10(np.mean(q)+1.e-6),freq*sr/8/8192)+''.join(' .:-=+*#%@'[int(min(9,i*27))] for i in q))
