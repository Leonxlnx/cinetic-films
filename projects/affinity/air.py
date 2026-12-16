"""Finite-window codec diagnostics at project sample rate."""
import bench as b
from mastering import *
from scipy import signal
def inspect(fname,base='private/score.wav'):
 orig=b.decode(base)[:b.AUDIO_FRAMES]
 audio=b.decode(fname)[:len(orig)]
 levels=detect(audio)
 raw=detect(orig)
 ixx=signal.find_peaks(levels,distance=4800,height=level(-2.2))[0]
 ixx=ixx[np.argsort(-levels[ixx])]
 data=[]
 for i in ixx:
  a=max(0,i-960)
  z=min(i+960,len(audio))
  sample=orig[max(0,i-140):i+228]
  s=mono(sample)
  fft=np.abs(np.fft.rfft(s*np.hanning(len(s)),n=8192))
  f0=round(np.argmax(fft)*R/8192,1)
  row=dict(frame=round(float(i)/SPF,3),raw=round(db(raw[a:z].max()),2),
           measured=round(db(levels[i]),2),freq=f0,
           error=round(db(peak(orig[i]-audio[i])),2))
  data.append(row)
 b.write('tests/'+b.path(fname).stem+'-overs.json',data)
 print('Enc',fname,'count',len(data),'over',sum(x['measured']>-1.2 for x in data),flush=True)
 for q in data[:16]:print(*q.values(),flush=True)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 inspect('private/mix-test.m4a')
