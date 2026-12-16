"""Measure phrase length and accents before editing the score."""
from audition import capture
from base import *
from scipy import signal
import soundfile as sf
import numpy as np
BPM=105
BEAT=60./BPM
BAR=4*BEAT
SRC=AUDIO/'i2.mp3'
def db(x):return 10*np.log10(1.e-10+(x*x).mean(axis=-1))
def analyse():
    sr=12000
    y=capture(SRC,.0,500.,sr).mean(axis=-1)
    duration=len(y)/sr
    y=y[:len(y)//24*24]
    powers=[]
    attacks=[]
    for b in [(32,110),(128,2200),(2800,5700)]:
        env=signal.sosfilt(signal.butter(4,b,'bandpass',fs=sr,output='sos'),y)
        x=np.sqrt(1.e-9+(env.reshape(-1,24)**2).mean(axis=-1))
        x/=np.percentile(x,99.86)
        powers.append(x)
        delta=np.maximum(0,(x-np.roll(x,4)))
        attacks.append(delta/np.percentile(delta,99.86))
    powers=np.stack(powers)
    attacks=np.stack(attacks)
    active=attacks.mean(axis=0)
    stamp=(np.arange(len(active))+.5)*.002
    print('Length',duration,'bars',duration/BAR)
    def phase(bpm):
        band=round(30000/bpm)
        s=np.bincount(np.round((stamp*bpm/60.%1)*band).astype('i4'),weights=active,minlength=band)
        n=8
        k=sum(np.roll(s,-q)for q in range(n))/n
        best=np.argmax(k)
        return k[best],best*.002
    candidates=[(phase(z),z)for z in np.arange(104.95,105.051,.002)]
    print('Best',max(candidates),'Exact BPM',phase(BPM))
    rows=[]
    for bar in range(round(duration/BAR)):
        inside=(stamp>=bar*BAR)&(stamp<(bar+1)*BAR)
        data=attacks[:,inside]
        sp=stamp[inside]
        aw=active[inside]
        peaks=signal.find_peaks(aw,distance=30,prominence=.22)[0]
        peaks=peaks[np.argsort(-aw[peaks])[:6]]
        p=powers[:,inside]
        values=[round((u*u).mean()**.5*100)for u in p]
        kicks=data[0].copy()
        k=signal.find_peaks(kicks,distance=49,prominence=.29)[0]
        k=k[np.argsort(-kicks[k])[:4]]
        k=sorted([round((sp[x]/BEAT-bar*4)*1000)*.001 for x in k])
        first=round((sp[data[0].argmax()]/BEAT-bar*4)*1000)
        head=round(data[0,:20].max(),2)
        rows.append(dict(start=round(bar*BAR,5),rms=values,kick=k,start_kick=head,peaks=[[round(sp[x],3),round(aw[x],2)]for x in peaks]))
    save(SEE/'bars.json',rows)
    with (SEE/'pulse.txt').open('w',encoding='utf8')as o:
        for i,r in enumerate(rows):
            print('%3d %7.3f %2d %2d %2d  %4.1f '%(i,r['start'],*r['rms'],r['start_kick']),','.join('%.2f'%k for k in r['kick']),'   ',' / '.join('%.3f %.1f'%tuple(z)for z in r['peaks'][:3]),file=o)
    mono=y.copy()
    # Group two-bar sections at their visual or sonic transitions, by source index.
    for i,base in enumerate([20,24,28,32,40,52,68,80,88,96,108,116,124,132,134]):
        frag=mono[int(base*BAR*sr):int((base+3.99)*BAR*sr)].copy()
        if len(frag)<1024:continue
        frag[:128]*=np.linspace(.0,1.,128)
        frag[-450:]*=np.linspace(1.,.0,450)
        sf.write(SEE/f'bar{base}.wav',frag,sr)
if __name__=='__main__':
    from math import ceil
    analyse()
