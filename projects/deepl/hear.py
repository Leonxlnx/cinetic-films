"""Score listening aid. Estimates where attacks repeat, without retiming source."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import guard
guard.gentle()
import json,subprocess as sp
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d
S=12000
def read(k,rate=S):
 p=R/'sound'/(k+'.mp3')
 return np.frombuffer(sp.check_output(['ffmpeg','-hide_banner','-nostats','-loglevel','error','-threads','1','-i',str(p),'-vn','-ar',str(rate),'-ac','1','-f','f32le','-']),dtype='<f')
def envelope(a):
 # FFT flux in 10 ms increments, compact tape.
 m=np.lib.stride_tricks.sliding_window_view(np.pad(a,(240,240)),480)[::120]
 w=np.hanning(m.shape[1]).astype('f')
 env=[]
 for n in range(0,len(m),1400):
  q=np.abs(np.fft.rfft(m[n:n+1400]*w)).astype('f')
  env.append(np.stack([np.sqrt(q[:,i:j]).mean(axis=1) for i,j in [(1,6),(6,25),(25,100),(100,220)]],axis=1))
 bands=np.concatenate(env,axis=0)
 flux=np.maximum(np.diff(bands,axis=0,prepend=bands[:1]),0)
 energy=(bands/bands.max(axis=0)).mean(axis=1)
 wide=(flux/np.maximum(np.quantile(flux,.95,axis=0),.0001)).mean(axis=1)
 peaks=signal.find_peaks(wide,height=np.quantile(wide,.7),prominence=.4,distance=6)[0]
 return dict(bands=bands,flux=flux,energy=energy,wide=wide,peaks=peaks)
def identify(k):
 a=read(k);d=envelope(a); L=len(d['wide']);print(k,f'duration {len(a)/S:.3f}')
 np.savez(R/'work'/('env-'+k+'.npz'),**d)
 peaks=d['peaks'];w=d['wide'];e=d['energy']
 c=signal.correlate(w-w.mean(),w-w.mean())[len(w)-1:]
 c/=c[0];b=signal.find_peaks(c[:188],distance=5)[0]
 print('periods (ms)',[(int(i*10),round(float(c[i]),2)) for i in sorted(b,key=lambda i:-c[i])[:8]])
 print('opening(ms)',[(int(i*10),round(float(w[i]),1)) for i in peaks if i<695 and w[i]>1])
 print('energy floor to peak', ''.join(' .:-=+*#%@'[min(9,int(x*15))] for x in (e[i:i+200].mean() for i in range(0,L,200))))
 print('closing(sec)',[(round(float(i)/100,3),round(float(w[i]),1)) for i in peaks if i>L-800 and w[i]>1])
 print('strongest (sec)',sorted(round(float(i)/100,2) for i in sorted(peaks,key=lambda i:-w[i])[:13]))
def marks(k,bpm=None,zero=0,bars=0):
 t=np.load(R/'work'/('env-'+k+'.npz'))
 peaks=t['peaks'];w=t['wide'];e=t['energy'];q=t['flux']
 if bpm is None:return
 delta=60/bpm
 if bars==0:bars=int((len(e)/100-zero)/delta/4)+1
 print('n bar start | grouped attack strengths, 16ths | mean | strongest')
 for b in range(bars):
  f=int(round((zero+b*delta*4)*100))
  s=f/100;L=delta*400
  Q=[]
  for t0 in np.arange(16)*L/16+f:
   a=w[max(0,int(round(t0-5))):int(round(t0+6))]
   Q.append(np.max(a,initial=0))
  marks=' '.join(''.join(' .:-=+*#%@'[min(9,round(float(z)*1.9))] for z in Q[i:i+4]) for i in (0,4,8,12))
  fav=[float(i)/100 for i in peaks if f-5<=i<f+L-5 and w[i]>2.2]
  print(f'{b:2} {s:5.2f} | {marks} | {e[max(f,0):round(f+L)].mean()*100:3.0f} |', ' '.join(map(str,fav)))
if __name__=='__main__':
 if len(sys.argv)>2:marks(sys.argv[1],*map(float,sys.argv[2:4]),*map(int,sys.argv[4:]))
 else:
  for k in ['skyscraper-samba','solecism','wonderful']:
   guard.budget(R,10); identify(k)


