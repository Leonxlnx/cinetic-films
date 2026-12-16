"""Music edit. One performance, six four-bar phrases, in 48 kHz stereo."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent))
import guard
guard.gentle()
import numpy as np
import subprocess as sp
FS=48000
BPM=134
ORIGIN=.050
step=60/BPM
def beat(n):
    return ORIGIN+n*step
def frame(n):
    return round(beat(n)*60)
def decode(p):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(p),'-vn','-ar',str(FS),'-ac','2','-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),'<f4').reshape(-1,2).copy()
def wav(p,x,rate=FS,channels=2):
    sp.run(['ffmpeg','-y','-loglevel','error','-ar',str(FS),'-ac',str(x.shape[1]),'-f','f32le','-i','pipe:0','-ar',str(rate),'-ac',str(channels),'-c:a','pcm_s16le',str(p)],input=x.astype('<f4').tobytes(),check=True)
def source_edit(mode='D'):
    score=decode(ROOT/'music'/'garage-baker.mp3')
    out=np.zeros((45*FS,2),np.float32)
    routes={
      'A':[(0,0,1.31),(16,64,1),(32,96,1),(48,160,1.03),(64,208,1),(96,256,2.38)],
      'B':[(0,32,1.17),(16,80,1),(48,160,1.03),(64,208,1),(80,240,1.09),(96,256,2.38)],
      'C':[(0,0,1.28),(16,64,1),(32,96,1),(48,160,1.03),(64,208,1),(80,240,1.09),(96,256,2.38)],
      'D':[(0,0,1.28),(16,64,1),(32,96,1),(48,160,1.03),(64,208,1),(88,248,1.01),(96,256,2.25)],
    }
    cuts=routes[mode]
    for i,(dst,src,level) in enumerate(cuts):
        start=max(0,round(FS*(beat(dst)-.048)))
        end=round(FS*(beat(cuts[i+1][0])-.016)) if i<len(cuts)-1 else len(out)
        s0=start+round(FS*step*(src-dst))
        sl=score[s0:s0+end-start].copy()*level
        if i==0:sl[:192]*=np.linspace(0,1,192)[:,None]
        else:
            t=np.arange(1536)/1536
            sl[:len(t)]*=np.sin(t[:,None]*np.pi/2)**2
        if i<len(cuts)-1:
            t=np.arange(1536)/1536
            sl[-len(t):]*=np.cos(t[:,None]*np.pi/2)**2
        else:
            length=round(.51*FS)
            sl[-length:]*=np.cos(np.linspace(0,1,length)[:,None]*np.pi/2)**2
        out[start:end]+=sl
    return out
def draft(mode='A',start=0,length=45):
    x=source_edit(mode)
    x*=.94/max(.94,abs(x).max())
    wav(ROOT/'cuts'/('score-'+mode+'.wav'),x)
    for i in np.arange(start,start+length,8):
        wav(ROOT/'refs'/('score-'+mode+'-'+str(i)+'.wav'),x[i*FS:(i+8)*FS],22050,1)
if __name__=='__main__':
    for m in sys.argv[1:]:
        draft(m)
    print([frame(i) for i in range(0,97,4)])

