"""Assemble the bass break at whole-bar boundaries and retime by varispeed."""
from project import D,check,qrun,sp
import numpy as np
import soundfile as sf

SOURCE=D/'sounds'/'make-funk.mp3'
SR=48000
T=45*SR
CUTS={
 # Dry intro, underplay, long guitar interlude, riff, final guitar lick.
 'A':(120,[(0,1),(5,9),(9,17),(5,9),(61,67)]),
 # Faster entrance, original lower bass, more space between percussion.
 'B':(108,[(0,1),(7,9),(9,13),(1,9),(61,67)]),
 # Alternate, quieter during the controls, extra guitar lick at 26 and 30.
 'C':(120,[(0,1),(7,13),(1,5),(13,17),(7,9),(61,67)]),
}

def bars(version):
 bpm,spans=CUTS[version]
 return bpm,[i for a,b in spans for i in range(a,b)]

def assemble(version):
 # 99 BPM. Decode from the same time origin for all edits. Rate directly maps bars to samples.
 bpm,spans=CUTS[version]
 original,sr=sf.info(SOURCE).frames,sf.info(SOURCE).samplerate
 target=round(sr*bpm/99)
 raw=qrun(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-i',SOURCE,'-af',
           f'asetrate={target},aresample={SR}:filter_size=64:cutoff=0.98','-ac','2','-f','f32le','-'],
          stdout=sp.PIPE).stdout
 song=np.frombuffer(raw,'<f4').reshape(-1,2)
 frame=lambda n:round(n*SR*240/99*sr/target)
 cur=0
 out=np.zeros((T,2),np.float32)
 print('edit',version,'bpm',bpm,flush=True)
 for a,b in spans:
  i=frame(a)
  j=min(len(song),frame(b))
  blend=min(round(SR*.007),i,cur)
  n=min(len(out)-cur,j-i)
  print(f'{a:2d}–{b:2d} {cur/SR:7.3f} sec → {cur*60/SR:7.2f} frames',flush=True)
  if blend:
   # Crossfade before the transient to leave its attack intact.
   fc=np.linspace(0,1,blend,dtype=np.float32)[:,None]
   out[cur-blend:cur]+=(song[i-blend:i]-out[cur-blend:cur])*fc
  out[cur:cur+n]=song[i:i+n]
  cur+=n
 out[-round(SR*.48):]*=np.linspace(1,0,round(SR*.48),dtype=np.float32)[:,None]
 return out
if __name__=='__main__':
 import sys
 for name in sys.argv[1:] or ('A','B'):
  check()
  a=assemble(name)
  target=np.sqrt(np.mean(a*a))
  sf.write(D/'scratch'/('music'+name+'.wav'),a*.135/target,SR,subtype='PCM_24')
