"""Private study of cut structure and onset stability for three CC BY recordings."""
from pathlib import Path
import sys, hashlib, subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import json,requests
import numpy as np
from scipy import signal
import soundfile as sf
import pyloudnorm as pyln
D=P/'study'
tracks={'designed':125,'fresh':128,'pieces':125}
def fetch():
    for title,bpm in tracks.items():
        dest=D/f'{title}.mp3'
        if not dest.exists():
            u=f'https://www.free-stock-music.com/music/kv/mp3/kv-{title}.mp3'
            session=requests.Session()
            page=session.get(f'https://www.free-stock-music.com/kv-{title}.html',timeout=15)
            page.raise_for_status()
            r=session.get(u,headers={'Referer':page.url},timeout=22)
            r.raise_for_status()
            assert len(r.content)>2e6 and b'<html' not in r.content[:500]
            dest.write_bytes(r.content)
        print(dest.stem,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
def audition(title,bpm):
    # Use small mono cues and 10 ms spectra. Final scoring uses the full stereo master.
    guard.budget(P,10)
    r=24000
    src=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(D/f'{title}.mp3'),'-ac','1','-ar',str(r),'-f','f32le','-']),dtype='<f4')
    beats=[0,32,72,125,185,235]
    ex=np.hstack([src[s:s+int(r*4.5)] for s in [int(b*60/bpm*r) for b in beats]+[len(src)-5*r]])
    m=pyln.Meter(r).integrated_loudness(ex)
    ex*=10**((-16-m)/20)
    sf.write(D/f'{title}.wav',np.clip(ex,-1,1),r)
    n=240
    rolls=np.lib.stride_tricks.sliding_window_view(src,4*n)[::n]
    p=[]
    for i in range(0,len(rolls),800):
        X=np.fft.rfft(rolls[i:i+800]*np.hanning(4*n),axis=-1)
        p.append(np.abs(X[:,:360]).astype(np.float32))
    y=np.vstack(p)
    flow=np.maximum(0,np.diff(np.log1p(y),axis=0)).sum(1)
    bands=[y[:,a:b].mean(1) for a,b in [(1,5),(5,30),(30,115),(115,360)]]
    corr=signal.correlate(flow-flow.mean(),flow-flow.mean(),method='fft')
    mid=len(flow)-1
    print(title,'LUFS',round(m,1), 'duration',len(src)/r,'listed bpm',bpm,'nearest quarter, two and four bars')
    bar=240/bpm
    for b in (.25,2,4,8):
        s=int(b*bar*100)
        t=np.argmax(corr[mid+s-7:mid+s+8])+s-7
        print(t/100,round(corr[mid+t]/corr[mid],3))
    def meter(a,b):
        window=slice(round(a*100),round(b*100))
        return ' '.join(f'{20*np.log10(1e-6+band[window].mean()):3.0f}' for band in bands)
    for start in range(0,int(len(src)/r - 3), round(8*bar)):
        print(f'{start:3d}',meter(start,start+8*bar))
if __name__=='__main__':
    fetch()
    if 'inspect' in sys.argv:
        for title,bpm in tracks.items():
            audition(title,bpm)
