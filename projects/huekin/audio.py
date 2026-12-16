"""Sample-accurate music edit and recorded sound palette, 48 kHz stereo."""
from pathlib import Path
import math,sys,subprocess,re,json,os
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle();guard.budget(ROOT,10)
import numpy as np
from scipy import signal
import soundfile as sf
DIR=ROOT/'audio'
DIR.mkdir(exist_ok=True)
SRC=ROOT/'source'
RATE=48000
T=45
N=RATE*T
B=6/13
FRAME=800
def dB(x):return 10**(x*.05)
def dbv(x):return 20*np.log10(1.e-10+np.abs(x))
def clock(t):return int(round(t*RATE))
def row(x):return np.arange(x,dtype='float64')/RATE
def duration(x):return len(x)/RATE
def peak(x):return float(np.max(np.abs(x)))
def RMS(x):return float(np.sqrt(np.mean(np.square(x))))
def stereo(x):return np.repeat(x[:,None],2,axis=1) if x.ndim==1 else x
def mono(x):return x.mean(axis=1) if x.ndim>1 else x
def resample(x,fs,to=RATE):
 if fs==to:return x
 n=math.gcd(fs,to)
 return signal.resample_poly(x,to//n,fs//n,axis=0,window=('kaiser',8.4)).astype('float32')
@lru_cache(maxsize=10)
def source(name):
 base=SRC/(name+'.mp3')
 data,fs=sf.read(base,dtype='float32')
 return data,fs
def from_time(name,start,stop,speed=1.,fold=True):
 x,fs=source(name)
 q=x[round(start*fs):round(stop*fs)]
 if fold:q=mono(q)
 return resample(q,round(fs*speed))
def music_set():
 return {
 'A':[(0,0),(4,12),(8,16),(24,48),(40,192),(48,208),(64,224),(68,268)],
 'B':[(0,0),(4,12),(8,16),(24,80),(36,92),(40,192),(56,208),(72,272)],
 'C':[(0,0),(4,12),(8,16),(24,48),(40,192),(56,208),(72,272)],
 'D':[(0,0),(8,16),(24,80),(40,192),(56,208),(72,224),(76,276)],
 'E':[(0,0),(8,16),(24,80),(40,192),(56,208),(72,272)]}
def phrases(edition='A',head=.0,window=.049):
 # Work at the original rate to preserve fractional pulse placement. Crossfades
 # finish before each attack to keep the pickups and the new attack intact.
 x,fs=source('option-1')
 edit=music_set()[edition]
 total=round(T*fs)
 y=np.zeros((total,2),np.float32)
 prev=None
 for index,(at,bar) in enumerate(edit):
  start=round((at*B)*fs)
  cutoff=round(edit[index+1][0]*B*fs) if index+1<len(edit) else total
  before=0 if index==0 else round((window+.005)*fs)
  crop=round((bar*B+head)*fs)-before
  actual_len=cutoff-start+before
  audio=x[max(0,crop):crop+actual_len]
  if crop<0:audio=np.pad(audio,((-crop,0),(0,0)))
  if before:
   t=np.clip(np.arange(before)/(window*fs),0,1)
   ease=(.5-.5*np.cos(t*math.pi))[:,None]
   y[start-before:start]*=1-ease
   y[start-before:start]+=audio[:before]*ease
  y[start:cutoff]=audio[before:]
 out=resample(y,fs)
 assert len(out)==N
 fade=np.clip((T-row(N))/1.68,0,1)
 out*=(.5-.5*np.cos(np.pi*fade))[:,None]
 return out
def print_grid():
 data,fs=source('option-1')
 mix=mono(data)
 band=signal.sosfilt(signal.butter(4,120,btype='lowpass',fs=fs,output='sos'),mix)
 sharp=signal.sosfilt(signal.butter(2,3400,btype='highpass',fs=fs,output='sos'),mix)
 entries=[]
 def percussive(x,a,b):
  a=max(0,a)
  q=x[a:b]
  n=int(.002*fs)
  p=q[:len(q)//n*n].reshape(-1,n)
  r=np.sqrt((p*p).mean(axis=-1));j=np.argmax(r)
  return [round(float(dbv(r[j])),2),round((a+j*n)*1000/fs,2)]
 def strongest(x):
  drop=np.sqrt(np.mean(x*x))
  return round(float(dbv(drop)),2)
 for i in range(0,296):
  anchor=i*B
  k=round(anchor*fs)
  end=round((i+1)*B*fs)
  power=strongest(mix[k:end])
  lo=percussive(band,k-int(fs*.019),k+int(fs*.088))
  hi=percussive(sharp,k-int(fs*.019),k+int(fs*.088))
  row={'i':i,'t':round(anchor,5),'rms':power,'low':lo,'hi':hi}
  entries.append(row)
 (DIR/'pulses.json').write_text(json.dumps(entries,indent=2))
 for j in range(0,296,4):
  block=entries[j:j+4]
  if j%16==0 or j>272 or j<18:
   print(j,round(B*j,2),[q['rms'] for q in block],[round(q['low'][1]-q['t']*1000,1) for q in block],[round(q['hi'][1]-q['t']*1000,1) for q in block])
def grains():
 for key in ('paper','switch','paint','water'):
  x,fs=source(key)
  x=mono(x)
  hop=int(fs*.002)
  v=x[:len(x)//hop*hop].reshape(-1,hop)
  rms=dbv(np.sqrt(np.mean(v**2,axis=1)))
  events=signal.find_peaks(rms,height=float(np.max(rms)-29),distance=round(.25*fs/hop))[0]
  best=sorted(sorted(events,key=lambda j:-rms[j])[:32])
  print(key,'level',round(dbv(peak(x)),1),round(dbv(RMS(x)),1))
  print(' '.join(f'{j*hop/fs:.3f} {rms[j]:.0f}' for j in best))
if __name__=='__main__':
 if 'map' in sys.argv:print_grid();grains()
 for name in sys.argv[1:]:
  if name in music_set():
   out=phrases(name)
   print(name,dbv(peak(out)),dbv(RMS(out)))
   sf.write(DIR/('option-'+name+'.wav'),out*.8,RATE,subtype='PCM_16')
