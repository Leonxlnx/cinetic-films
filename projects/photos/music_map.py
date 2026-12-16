from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import soundfile as sf
import numpy as np
from scipy import signal
import json

def survey():
    f=ROOT/'audio'/'liqwyd-so-good.mp3'
    x,sr=sf.read(f,dtype='float32')
    y=x.mean(1)
    n=len(x)
    print(sr,n/sr)
    beat=60/110
    tick=25/sr
    rms=lambda a: np.sqrt(np.mean(a.reshape(-1,25)**2,axis=-1))
    w=y[:n//25*25]
    high=rms((signal.sosfilt(signal.butter(4,4600,btype='highpass',fs=sr,output='sos'),w)))
    low=rms((signal.sosfilt(signal.butter(4,135,btype='lowpass',fs=sr,output='sos'),w)))
    dry=rms(w)
    def pulse(k):
        a,b=np.ones(10)*.1,np.ones(100)*.01
        slow=signal.lfilter(b,1,k)
        d=np.zeros_like(k)
        d[:-15]=np.maximum(signal.lfilter(a,1,k)[10:-5]-slow[:-15],0)
        return d
    transient=pulse(high)**1.2
    bass=pulse(low)
    candidates=np.arange(0,beat,tick)
    def phase(s,beat=beat):
        pts=candidates[:,None]+beat*np.arange(20,227)
        u=s[(pts/tick).astype(int)].mean(1)
        return candidates[u.argmax()]
    print('phase',phase(transient),phase(bass))
    def meter(a):return float(20*np.log10(1e-10+np.sqrt(np.mean(a**2))))
    p=phase(transient)
    d=[]
    for i in range(73,245):
        t=p+i*beat
        a,b=round(t/tick)-88,round((t+beat)/tick)-88
        if a>=len(high):break
        row=dict(i=i,t=round(t,4),rms=round(meter(dry[a:b]),1),bass=round(meter(low[a:b]),1),high=round(meter(high[a:b]),1),peak=round(a*tick+transient[a:b].argmax()*tick,4),kick=round(a*tick+bass[a:b].argmax()*tick,4))
        d.append(row)
        if i%4==0 or 89<t<94 or 62<t<68 or 123<t<130:print(*row.values())
    (ROOT/'build'/'music-map.json').write_text(json.dumps(d,indent=2))
if __name__=='__main__':survey()
