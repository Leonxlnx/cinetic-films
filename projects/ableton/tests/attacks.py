from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mix import *

def offsets():
    mx=Mix()
    for src in [2857,2182,1122,166,1111,1830,2534,1471,1486,'Snare 13 (soft)','Snare 13 (hard)','Closed Hat (medium)','Kick (hard)','Side Stick (medium)','Low Tom 22 (hard)']:
        x=mx.sample(src,1.)
        e=np.mean(x*x,axis=1)
        p=np.cumsum(np.pad(e,48),dtype='d')
        peak=np.sqrt(np.maximum(.0,(p[96:]-p[:-96])/96))
        idx=signal.find_peaks(peak,distance=secs(.044),height=.14*peak.max())[0]
        idx=idx[np.argsort(-peak[idx])[:5]]
        t=np.argmax(peak>.15*peak.max())/RATE
        print(src,round(len(x)/RATE,3),'first',round(t,4),'main',np.round(np.argmax(e)/RATE,4),'peaks',np.round(idx/RATE,4))
def band_energy():
    # Compare nearest accented low-frequency bursts against the declared cue sheet.
    x=read_file(A/'music-133.mp3').mean(1)
    lo=signal.sosfilt(signal.butter(4,(36.,112.),fs=RATE,btype='bandpass',output='sos'),x)
    bands=[]
    for b in np.arange(20.,96.,.25):
        n=secs(IN_POINT+(b-20.)*T)
        y=lo[n:n+secs(.074)]
        e=.5*np.log10(1e-8+np.mean(y*y))*20.
        bands.append(e)
    print('Low-band dBFS by sixteenth')
    for b in [20,24,28,32,36,40,44,48,52,56,60,64,68,72,76,80,84,88,92]:
        j=(b-20)*4
        print(b,np.rint(bands[j:j+16]).astype('i'))
def inspect():
    x=read_file(C/'score.wav')
    for b,d in [(0,4),(4,8),(8,12),(12,20),(20,24),(24,28),(28,36),(36,40),(40,47),(47,56),(56,68),(68,72),(72,76),(76,92),(92,100)]:
        k=x[secs(b*T):secs(d*T)]
        mid=k.mean(1);side=.5*(k[:,0]-k[:,1])
        rms=db(np.sqrt((k*k).mean()))
        p=db(np.max(np.abs(k)))
        sm=db(np.sqrt((side*side).mean()))-db(np.sqrt((mid*mid).mean()))
        print(f'{b:2}...{d:3}  rms {rms:5.1f}  peak {p:5.1f}   side-mid {sm:5.1f}')
if __name__=='__main__':
    if 'sources' in sys.argv:offsets()
    if 'music' in sys.argv:band_energy()
    if 'final' in sys.argv:inspect()

