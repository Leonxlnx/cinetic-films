"""Nibsail / Windward. Phrase cuts aligned to the recorded 168 BPM guitar figure."""
from pathlib import Path
import math,sys,subprocess as sp
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
import soundfile as sf
from scipy import signal
import pyloudnorm as pyln
F=60
SR=48000
T=45
TEMPO=168
def B(i):return round(i*F*60/TEMPO)
def sample(x):return round(x*SR)
def sampbeat(i):return round(i*SR*60/TEMPO)
def seconds(i):return i*60/TEMPO
def decode(path,sr=SR):
 b=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',str(path),'-vn','-map','0:a:0','-ac','2','-ar',str(sr),'-f','f32le','pipe:1'])
 return np.frombuffer(b,dtype='<f4').reshape(-1,2).copy()
def db(x):return 10**(x*.05)
def peak(x):return 20*np.log10(max(1e-8,np.max(np.abs(x))))
def lufs(x):
 # This fast light meter is for comparing source edits only. Verify the encoded master with FFmpeg.
 return pyln.Meter(24000).integrated_loudness(x[::2,:].copy())
cuts={
 'lift':[(0,0),(48,144),(64,312),(88,368)],
 'long':[(0,0),(40,152),(56,304),(88,368)],
 'turn':[(0,0),(32,64),(48,144),(64,280),(72,320),(88,368)]
}
def resolve(a,b,x):return a+(b-a)*x
def bed(take='turn',src=None):
 if src is None:src=decode(D/'src/last.mp3')
 y=np.zeros((SR*T,2),np.float32)
 resets=cuts[take]
 for i,(start,bar) in enumerate(resets):
  left=sampbeat(start);base=sampbeat(bar)
  right=min((sampbeat(resets[i+1][0]) if i+1<len(resets) else len(y)),len(y))
  right=min(right,left+len(src)-base)
  n=min(sample(.045),left,base)
  jl=left-n;js=base-n
  x=src[js:js+right-jl]
  if n:
   # The amp and room are already in the recording. Keep the two guitar attacks separate.
   q=np.sin(np.linspace(0,np.pi/2,n,dtype=np.float32))[:,None]**2
   y[jl:left]=y[jl:left]*(1-q)+x[:n]*q
  y[left:right]=x[n:]
 # The opening solo has room for a brush stroke. Keep the entrance of the kit clear.
 for a,b,g1,g2 in [(0,4.0,2.4,2.4),(4.0,4.54,2.4,0.0)]:
  st,en=sample(a),sample(b)
  y[st:en]*=np.linspace(db(g1),db(g2),en-st,dtype='f')[:,None]
 y[:192]*=np.linspace(0,1,192,dtype='f')[:,None]
 return y
def audition():
 guard.budget(D,10)
 src=decode(D/'src/last.mp3')
 for name in cuts:
  y=bed(name,src)
  g=-16.0-lufs(y)
  print(name,'peak',round(peak(y)+g,1),'gain',round(g,2),flush=True)
  sf.write(D/'review'/('arrangement-'+name+'.wav'),y*db(g),SR,subtype='PCM_16')
if __name__=='__main__':audition()

